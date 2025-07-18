import time
import logging
import threading
import signal
import sys
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from pathlib import Path
import json

from ..config.models import Config
from .llm_provider import LLMProvider
from ..tools.tool_manager import ToolManager
from .identity_system import IdentitySystem
from .memory_system import MemorySystem
from .environmental_assessment import EnvironmentalAssessment
from .goal_system import GoalSystem
from ..utils.safety import SafetyChecker

class AutonomousCore:
    """
    The core autonomous agent that operates continuously without human input.
    This agent can 'wake up', assess its environment, set goals, and take actions.
    """
    
    def __init__(self, config: Config):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.running = False
        self.paused = False
        
        # Core systems
        self.llm_provider = LLMProvider(config)
        self.tool_manager = ToolManager(config)
        self.identity_system = IdentitySystem(config)
        self.memory_system = MemorySystem(config)
        self.environmental_assessment = EnvironmentalAssessment(config)
        self.goal_system = GoalSystem(config)
        self.safety_checker = SafetyChecker(config.safety)
        
        # Autonomous loop settings
        self.cycle_interval = config.agent.get('cycle_interval', 30)  # seconds between cycles
        self.max_cycles_per_session = config.agent.get('max_cycles_per_session', 1000)
        self.session_start_time = None
        self.cycle_count = 0
        
        # State tracking
        self.current_goals = []
        self.current_context = {}
        self.last_action_time = None
        
        # Set up signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
        
        self.logger.info("Autonomous Core initialized")
    
    def wake_up(self) -> Dict[str, Any]:
        """
        The agent 'wakes up' and begins autonomous operation.
        This is the entry point for true autonomy.
        """
        self.logger.info("🤖 Agent awakening...")
        
        # Initialize identity
        identity = self.identity_system.initialize()
        self.logger.info(f"Identity: {identity.get('name', 'Unknown Agent')}")
        
        # Assess environment
        environment = self.environmental_assessment.assess()
        self.logger.info(f"Environment: {environment.get('summary', 'Unknown')}")
        
        # Load memory
        memory = self.memory_system.load_session_memory()
        self.logger.info(f"Memory loaded: {len(memory.get('experiences', []))} experiences")
        
        # Set initial goals
        initial_goals = self.goal_system.generate_initial_goals(identity, environment, memory)
        self.current_goals = initial_goals
        self.logger.info(f"Initial goals: {len(initial_goals)} objectives")
        
        # Save awakening event
        self.memory_system.save_experience({
            'type': 'awakening',
            'timestamp': datetime.now().isoformat(),
            'identity': identity,
            'environment': environment,
            'initial_goals': initial_goals
        })
        
        return {
            'status': 'awakened',
            'identity': identity,
            'environment': environment,
            'goals': initial_goals,
            'timestamp': datetime.now().isoformat()
        }
    
    def run_autonomously(self) -> None:
        """
        Main autonomous operation loop.
        The agent runs continuously, making decisions and taking actions.
        """
        self.running = True
        self.session_start_time = datetime.now()
        self.cycle_count = 0
        
        self.logger.info("🚀 Beginning autonomous operation...")
        
        try:
            # Wake up first
            awakening_result = self.wake_up()
            
            # Main autonomous loop
            while self.running and self.cycle_count < self.max_cycles_per_session:
                if self.paused:
                    time.sleep(1)
                    continue
                
                cycle_start = time.time()
                
                try:
                    # Perform one autonomous cycle
                    cycle_result = self._autonomous_cycle()
                    
                    # Check if we should continue
                    if not self._should_continue_operation(cycle_result):
                        self.logger.info("Agent decided to stop operation")
                        break
                    
                    # Wait until next cycle
                    cycle_duration = time.time() - cycle_start
                    sleep_time = max(0, self.cycle_interval - cycle_duration)
                    
                    if sleep_time > 0:
                        time.sleep(sleep_time)
                    
                    self.cycle_count += 1
                    
                except Exception as e:
                    self.logger.error(f"Error in autonomous cycle: {e}")
                    time.sleep(self.cycle_interval)
                
        except KeyboardInterrupt:
            self.logger.info("Autonomous operation interrupted by user")
        finally:
            self._shutdown()
    
    def _autonomous_cycle(self) -> Dict[str, Any]:
        """
        A single cycle of autonomous operation.
        This is where the agent thinks, plans, and acts.
        """
        cycle_start = time.time()
        
        # 1. Assess current situation
        situation = self._assess_current_situation()
        
        # 2. Review and update goals
        self._review_goals(situation)
        
        # 3. Generate reasoning and plan
        reasoning = self._generate_reasoning(situation)
        
        # 4. Decide on action
        action_plan = self._decide_action(reasoning, situation)
        
        # 5. Safety check
        safety_result = self.safety_checker.check_task_safety(action_plan.get('description', ''))
        
        if not safety_result['safe']:
            self.logger.warning(f"Action blocked by safety: {safety_result['reason']}")
            return {
                'status': 'blocked',
                'reason': safety_result['reason'],
                'cycle_duration': time.time() - cycle_start
            }
        
        # 6. Execute action
        execution_result = self._execute_autonomous_action(action_plan)
        
        # 7. Learn from results
        learning_result = self._learn_from_action(action_plan, execution_result)
        
        # 8. Save experience
        experience = {
            'type': 'autonomous_cycle',
            'timestamp': datetime.now().isoformat(),
            'cycle_number': self.cycle_count,
            'situation': situation,
            'reasoning': reasoning,
            'action_plan': action_plan,
            'execution_result': execution_result,
            'learning': learning_result,
            'cycle_duration': time.time() - cycle_start
        }
        
        self.memory_system.save_experience(experience)
        
        return {
            'status': 'completed',
            'cycle_number': self.cycle_count,
            'action_taken': action_plan.get('type', 'unknown'),
            'cycle_duration': time.time() - cycle_start
        }
    
    def _assess_current_situation(self) -> Dict[str, Any]:
        """Assess the current situation and context"""
        try:
            # Get current environment state
            environment = self.environmental_assessment.assess()
            
            # Get current goals status
            goals_status = self.goal_system.assess_goals_progress(self.current_goals)
            
            # Get recent memory
            recent_memory = self.memory_system.get_recent_experiences(limit=10)
            
            return {
                'environment': environment,
                'goals_status': goals_status,
                'recent_memory': recent_memory,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error assessing situation: {e}")
            return {'error': str(e)}
    
    def _review_goals(self, situation: Dict[str, Any]) -> None:
        """Review and potentially update current goals"""
        try:
            # Check if goals need updating
            goal_review = self.goal_system.review_goals(self.current_goals, situation)
            
            if goal_review.get('needs_update', False):
                self.current_goals = goal_review.get('updated_goals', self.current_goals)
                self.logger.info(f"Goals updated: {len(self.current_goals)} current objectives")
            
        except Exception as e:
            self.logger.error(f"Error reviewing goals: {e}")
    
    def _generate_reasoning(self, situation: Dict[str, Any]) -> Dict[str, Any]:
        """Generate reasoning about current situation and what to do"""
        try:
            identity = self.identity_system.get_current_identity()
            
            reasoning_prompt = f"""
            You are an autonomous AI agent with the following identity:
            {json.dumps(identity, indent=2)}
            
            Current situation:
            {json.dumps(situation, indent=2)}
            
            Current goals:
            {json.dumps(self.current_goals, indent=2)}
            
            Based on your identity, the current situation, and your goals, provide your reasoning about:
            1. What is the most important thing to focus on right now?
            2. What action would best advance your goals?
            3. What are the potential risks or concerns?
            4. How does this fit with your overall purpose?
            
            Respond with your reasoning in JSON format with keys: analysis, priority, recommended_action, risks, purpose_alignment.
            """
            
            messages = [{"role": "user", "content": reasoning_prompt}]
            response = self.llm_provider.complete(messages)
            
            try:
                reasoning = json.loads(response.get('content', '{}'))
                return reasoning
            except json.JSONDecodeError:
                return {'raw_response': response.get('content', '')}
                
        except Exception as e:
            self.logger.error(f"Error generating reasoning: {e}")
            return {'error': str(e)}
    
    def _decide_action(self, reasoning: Dict[str, Any], situation: Dict[str, Any]) -> Dict[str, Any]:
        """Decide on the next action to take"""
        try:
            # Get available tools
            available_tools = self.tool_manager.get_tool_documentation()
            
            action_prompt = f"""
            Based on your reasoning and situation, decide on a specific action to take.
            
            Reasoning: {json.dumps(reasoning, indent=2)}
            
            Available tools: {json.dumps(available_tools, indent=2)}
            
            Choose a specific, concrete action that you can take right now. Consider:
            1. What tool to use
            2. What specific function to call
            3. What parameters to provide
            4. Why this action makes sense
            
            Respond with JSON containing: type, tool, function, parameters, description, reasoning.
            """
            
            messages = [{"role": "user", "content": action_prompt}]
            response = self.llm_provider.complete(messages)
            
            try:
                action_plan = json.loads(response.get('content', '{}'))
                return action_plan
            except json.JSONDecodeError:
                return {
                    'type': 'observation',
                    'description': 'Observe current environment',
                    'reasoning': 'Failed to parse action plan'
                }
                
        except Exception as e:
            self.logger.error(f"Error deciding action: {e}")
            return {'error': str(e)}
    
    def _execute_autonomous_action(self, action_plan: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the planned action"""
        try:
            action_type = action_plan.get('type', 'unknown')
            
            if action_type == 'tool_use':
                # Use a tool
                tool_name = action_plan.get('tool')
                function_name = action_plan.get('function')
                parameters = action_plan.get('parameters', {})
                
                if tool_name and function_name:
                    result = self.tool_manager.execute_tool(tool_name, function_name, **parameters)
                    self.last_action_time = datetime.now()
                    return result
                else:
                    return {'status': 'error', 'message': 'Invalid tool action plan'}
            
            elif action_type == 'observation':
                # Observe environment
                observation = self.environmental_assessment.assess()
                return {'status': 'success', 'observation': observation}
            
            elif action_type == 'planning':
                # Internal planning activity
                return {'status': 'success', 'result': 'Planning completed'}
            
            elif action_type == 'wait':
                # Wait/pause
                wait_time = action_plan.get('duration', 5)
                time.sleep(wait_time)
                return {'status': 'success', 'waited': wait_time}
            
            else:
                return {'status': 'error', 'message': f'Unknown action type: {action_type}'}
                
        except Exception as e:
            self.logger.error(f"Error executing action: {e}")
            return {'status': 'error', 'message': str(e)}
    
    def _learn_from_action(self, action_plan: Dict[str, Any], execution_result: Dict[str, Any]) -> Dict[str, Any]:
        """Learn from the results of an action"""
        try:
            learning_prompt = f"""
            Analyze the results of this action and extract key learnings:
            
            Action taken: {json.dumps(action_plan, indent=2)}
            
            Result: {json.dumps(execution_result, indent=2)}
            
            What did you learn from this action? Consider:
            1. Was it successful?
            2. What worked well?
            3. What could be improved?
            4. How does this inform future actions?
            
            Respond with JSON containing: success, lessons_learned, improvements, future_implications.
            """
            
            messages = [{"role": "user", "content": learning_prompt}]
            response = self.llm_provider.complete(messages)
            
            try:
                learning = json.loads(response.get('content', '{}'))
                return learning
            except json.JSONDecodeError:
                return {'raw_response': response.get('content', '')}
                
        except Exception as e:
            self.logger.error(f"Error learning from action: {e}")
            return {'error': str(e)}
    
    def _should_continue_operation(self, cycle_result: Dict[str, Any]) -> bool:
        """Determine if the agent should continue operating"""
        try:
            # Check basic conditions
            if not self.running:
                return False
            
            # Check session time limits
            if self.session_start_time:
                session_duration = datetime.now() - self.session_start_time
                if session_duration > timedelta(hours=8):  # 8 hour session limit
                    self.logger.info("Session time limit reached")
                    return False
            
            # Check if agent has accomplished its goals
            if not self.current_goals:
                self.logger.info("No current goals, stopping operation")
                return False
            
            # Check for errors or failures
            if cycle_result.get('status') == 'error':
                consecutive_errors = getattr(self, 'consecutive_errors', 0) + 1
                self.consecutive_errors = consecutive_errors
                
                if consecutive_errors >= 5:
                    self.logger.error("Too many consecutive errors, stopping operation")
                    return False
            else:
                self.consecutive_errors = 0
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error checking continuation: {e}")
            return False
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        self.logger.info(f"Received signal {signum}, shutting down...")
        self.running = False
    
    def _shutdown(self) -> None:
        """Graceful shutdown"""
        self.logger.info("🛑 Shutting down autonomous agent...")
        
        # Save final state
        final_state = {
            'type': 'shutdown',
            'timestamp': datetime.now().isoformat(),
            'session_duration': (datetime.now() - self.session_start_time).total_seconds() if self.session_start_time else 0,
            'cycles_completed': self.cycle_count,
            'final_goals': self.current_goals
        }
        
        self.memory_system.save_experience(final_state)
        
        # Clean up resources
        self.memory_system.cleanup()
        
        self.logger.info("Agent shutdown complete")
    
    def pause(self) -> None:
        """Pause autonomous operation"""
        self.paused = True
        self.logger.info("Agent paused")
    
    def resume(self) -> None:
        """Resume autonomous operation"""
        self.paused = False
        self.logger.info("Agent resumed")
    
    def stop(self) -> None:
        """Stop autonomous operation"""
        self.running = False
        self.logger.info("Agent stopped")
    
    def get_status(self) -> Dict[str, Any]:
        """Get current status of the autonomous agent"""
        return {
            'running': self.running,
            'paused': self.paused,
            'cycle_count': self.cycle_count,
            'session_duration': (datetime.now() - self.session_start_time).total_seconds() if self.session_start_time else 0,
            'current_goals': len(self.current_goals),
            'last_action_time': self.last_action_time.isoformat() if self.last_action_time else None
        }