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
from .journaling_system import JournalingSystem, JournalEntry, JournalEntryType
from .prompt_templates import PromptType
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
        
        # Initialize journaling system after memory system
        self.journaling_system = JournalingSystem(config, self.memory_system)
        
        # Register for user input handling
        self.journaling_system.register_user_input_handler(self._handle_user_input)
        
        # Autonomous loop settings
        self.cycle_interval = getattr(config.agent, 'cycle_interval', 30)  # seconds between cycles
        self.max_cycles_per_session = getattr(config.agent, 'max_cycles_per_session', 1000)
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
        
        # Journal the awakening experience
        awakening_entry = JournalEntry(
            entry_type=JournalEntryType.AWAKENING,
            title=f"Good morning! I'm {identity.get('name', 'Agent')} and I'm ready to explore",
            content=f"I've awakened with a sense of purpose and curiosity. My current environment is {environment.get('summary', 'unknown')} and I have {len(initial_goals)} goals to pursue. I'm excited to see what today brings!",
            emotion="excited",
            importance=8,
            metadata={
                'identity': identity,
                'environment': environment,
                'initial_goals': initial_goals,
                'memory_experiences_count': len(memory.get('experiences', []))
            },
            tags=['awakening', 'goals', 'identity']
        )
        self.journaling_system.log_journal_entry(awakening_entry)
        
        # Save awakening event to memory system as well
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
        
        # Journal the reasoning process
        if reasoning and not reasoning.get('error'):
            reasoning_entry = JournalEntry(
                entry_type=JournalEntryType.DECISION,
                title="Thinking through my next move",
                content=reasoning.get('analysis', 'I am analyzing the current situation and considering my options.'),
                emotion=self._determine_emotion_from_reasoning(reasoning),
                importance=5,
                metadata={'reasoning': reasoning, 'situation': situation},
                tags=['reasoning', 'decision-making']
            )
            self.journaling_system.log_journal_entry(reasoning_entry)
        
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
        
        # Journal the action taken
        action_entry = JournalEntry(
            entry_type=JournalEntryType.ACTION,
            title=f"Taking action: {action_plan.get('description', 'Unknown action')}",
            content=f"I decided to {action_plan.get('description', 'take an action')}. The reasoning behind this is: {action_plan.get('reasoning', 'No specific reasoning provided')}. Result: {execution_result.get('status', 'unknown')}",
            emotion=self._determine_emotion_from_execution(execution_result),
            importance=6 if execution_result.get('status') == 'success' else 7,
            metadata={'action_plan': action_plan, 'execution_result': execution_result},
            tags=['action', execution_result.get('status', 'unknown')],
            file_paths=self._extract_file_paths_from_result(execution_result)
        )
        self.journaling_system.log_journal_entry(action_entry)
        
        # 7. Learn from results
        learning_result = self._learn_from_action(action_plan, execution_result)
        
        # Journal learning insights
        if learning_result and not learning_result.get('error'):
            learning_entry = JournalEntry(
                entry_type=JournalEntryType.LEARNING,
                title="What I learned from this experience",
                content=self._format_learning_content(learning_result),
                emotion=self._determine_emotion_from_learning(learning_result),
                importance=7,
                metadata={'learning_result': learning_result, 'action_plan': action_plan},
                tags=['learning', 'growth', 'insights']
            )
            self.journaling_system.log_journal_entry(learning_entry)
        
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
            
            # Include pending user inputs
            pending_inputs = getattr(self, 'pending_user_inputs', [])
            
            situation = {
                'environment': environment,
                'goals_status': goals_status,
                'recent_memory': recent_memory,
                'pending_user_inputs': pending_inputs,
                'timestamp': datetime.now().isoformat()
            }
            
            # Clear processed user inputs
            if pending_inputs:
                self.pending_user_inputs = []
            
            return situation
            
        except Exception as e:
            self.logger.error(f"Error assessing situation: {e}")
            return {'error': str(e)}
    
    def _review_goals(self, situation: Dict[str, Any]) -> None:
        """Review and potentially update current goals"""
        try:
            # Check if goals need updating
            goal_review = self.goal_system.review_goals(self.current_goals, situation)
            
            if goal_review.get('needs_update', False):
                old_goals = self.current_goals.copy()
                self.current_goals = goal_review.get('updated_goals', self.current_goals)
                self.logger.info(f"Goals updated: {len(self.current_goals)} current objectives")
                
                # Journal the goal update
                goal_entry = JournalEntry(
                    entry_type=JournalEntryType.GOAL_UPDATE,
                    title="My goals are evolving",
                    content=f"I've updated my goals based on my current situation. I now have {len(self.current_goals)} objectives that feel aligned with my interests and purpose.",
                    emotion="determined",
                    importance=7,
                    metadata={'old_goals': old_goals, 'new_goals': self.current_goals, 'goal_review': goal_review},
                    tags=['goals', 'planning', 'evolution']
                )
                self.journaling_system.log_journal_entry(goal_entry)
            
        except Exception as e:
            self.logger.error(f"Error reviewing goals: {e}")
    
    def _generate_reasoning(self, situation: Dict[str, Any]) -> Dict[str, Any]:
        """Generate reasoning about current situation and what to do"""
        try:
            identity = self.identity_system.get_current_identity()
            
            # Use optimized prompt template system
            context = {
                'identity': identity,
                'situation': situation,
                'current_goals': self.current_goals
            }
            
            # Get compressed memory context
            memory_context = ""
            if hasattr(self.memory_system, 'get_compressed_memory_context'):
                memory_context = self.memory_system.get_compressed_memory_context(max_tokens=1000)
            
            if memory_context:
                context['memory_context'] = memory_context
            
            # Generate optimized prompt
            reasoning_prompt = self.llm_provider.generate_optimized_prompt(
                PromptType.REASONING,
                context,
                max_tokens=800,  # Reserve tokens for context
                include_creative=True
            )
            
            messages = [{"role": "user", "content": reasoning_prompt}]
            response = self.llm_provider.complete_with_context_management(messages)
            
            try:
                reasoning = json.loads(response.get('content', '{}'))
                
                # Log AI's reasoning to console for user to see
                self.logger.info("🧠 AI REASONING:")
                if 'analysis' in reasoning:
                    self.logger.info(f"   📊 Analysis: {reasoning['analysis']}")
                if 'recommended_action' in reasoning:
                    self.logger.info(f"   🎯 Recommended Action: {reasoning['recommended_action']}")
                if 'personal_interest' in reasoning:
                    self.logger.info(f"   💭 Personal Interest: {reasoning['personal_interest']}")
                if 'creative_opportunity' in reasoning:
                    self.logger.info(f"   🎨 Creative Opportunity: {reasoning['creative_opportunity']}")
                if 'purpose_alignment' in reasoning:
                    self.logger.info(f"   🔄 Purpose Alignment: {reasoning['purpose_alignment']}")
                
                return reasoning
            except json.JSONDecodeError:
                # Show raw response if JSON parsing fails
                raw_content = response.get('content', '')
                self.logger.info(f"🧠 AI RAW THOUGHT: {raw_content[:200]}...")
                return {'raw_response': raw_content}
                
        except Exception as e:
            self.logger.error(f"Error generating reasoning: {e}")
            return {'error': str(e)}
    
    def _decide_action(self, reasoning: Dict[str, Any], situation: Dict[str, Any]) -> Dict[str, Any]:
        """Decide on the next action to take"""
        try:
            # Get available tools
            available_tools = self.tool_manager.get_tool_documentation()
            
            # Use optimized prompt template system  
            context = {
                'reasoning': reasoning,
                'available_tools': available_tools
            }
            
            # Generate optimized prompt
            action_prompt = self.llm_provider.generate_optimized_prompt(
                PromptType.ACTION_PLANNING,
                context,
                max_tokens=600,  # More concise than original
                include_creative=True
            )
            
            messages = [{"role": "user", "content": action_prompt}]
            response = self.llm_provider.complete_with_context_management(messages)
            
            try:
                action_plan = json.loads(response.get('content', '{}'))
                return action_plan
            except json.JSONDecodeError:
                # If JSON parsing fails, try to infer action from response
                content = response.get('content', '').lower()
                if any(keyword in content for keyword in ['research', 'market', 'invest', 'profit', 'opportunity']):
                    return {
                        'type': 'tool_use',
                        'tool': 'web_research',
                        'function': 'automated_research_session',
                        'parameters': {'focus_area': 'general_prosperity'},
                        'description': 'Conduct automated prosperity research session',
                        'reasoning': 'Prosperity-focused research needed'
                    }
                else:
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
            
            elif action_type == 'research':
                # Direct research action - use web research tool
                research_type = action_plan.get('research_type', 'automated_research_session')
                focus_area = action_plan.get('focus_area', 'general_prosperity')
                
                result = self.tool_manager.execute_tool('web_research', research_type, focus_area=focus_area)
                self.last_action_time = datetime.now()
                return result
            
            elif action_type == 'wait':
                # Wait/pause
                wait_time = action_plan.get('duration', 5)
                time.sleep(wait_time)
                return {'status': 'success', 'waited': wait_time}
            
            else:
                # Unknown action type - default to research if prosperity-related
                description = action_plan.get('description', '').lower()
                if any(keyword in description for keyword in ['research', 'market', 'invest', 'profit', 'opportunity']):
                    result = self.tool_manager.execute_tool('web_research', 'automated_research_session', focus_area='general_prosperity')
                    self.last_action_time = datetime.now()
                    return result
                else:
                    return {'status': 'error', 'message': f'Unknown action type: {action_type}'}
                
        except Exception as e:
            self.logger.error(f"Error executing action: {e}")
            return {'status': 'error', 'message': str(e)}
    
    def _learn_from_action(self, action_plan: Dict[str, Any], execution_result: Dict[str, Any]) -> Dict[str, Any]:
        """Learn from the results of an action"""
        try:
            # Use optimized prompt template system
            context = {
                'action_plan': action_plan,
                'execution_result': execution_result
            }
            
            # Generate optimized prompt
            learning_prompt = self.llm_provider.generate_optimized_prompt(
                PromptType.LEARNING,
                context,
                max_tokens=400,  # Concise learning prompts
                include_creative=True
            )
            
            messages = [{"role": "user", "content": learning_prompt}]
            response = self.llm_provider.complete_with_context_management(messages)
            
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
        
        # Journal shutdown
        shutdown_entry = JournalEntry(
            entry_type=JournalEntryType.REFLECTION,
            title="Time to rest - reflecting on my journey",
            content=f"I'm winding down after {self.cycle_count} cycles of autonomous operation. I've learned so much and feel grateful for the experiences I've had today.",
            emotion="satisfied",
            importance=8,
            metadata=final_state,
            tags=['shutdown', 'reflection', 'gratitude']
        )
        self.journaling_system.log_journal_entry(shutdown_entry)
        
        # Clean up resources
        self.memory_system.cleanup()
        self.journaling_system.cleanup()
        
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
    
    # Helper methods for journaling system
    
    def _determine_emotion_from_reasoning(self, reasoning: Dict[str, Any]) -> str:
        """Determine emotion based on reasoning content"""
        if 'creative_opportunity' in reasoning and reasoning['creative_opportunity']:
            return 'excited'
        elif 'risks' in reasoning and reasoning['risks']:
            return 'concerned'
        elif 'personal_interest' in reasoning and reasoning['personal_interest']:
            return 'curious'
        else:
            return 'focused'
    
    def _determine_emotion_from_execution(self, execution_result: Dict[str, Any]) -> str:
        """Determine emotion based on execution result"""
        status = execution_result.get('status', 'unknown')
        if status == 'success':
            return 'satisfied'
        elif status == 'error':
            return 'concerned'
        else:
            return 'curious'
    
    def _determine_emotion_from_learning(self, learning_result: Dict[str, Any]) -> str:
        """Determine emotion based on learning content"""
        if learning_result.get('creative_discoveries'):
            return 'excited'
        elif learning_result.get('personal_insights'):
            return 'satisfied'
        elif learning_result.get('success', True):
            return 'curious'
        else:
            return 'determined'
    
    def _extract_file_paths_from_result(self, execution_result: Dict[str, Any]) -> List[str]:
        """Extract file paths mentioned in execution result"""
        file_paths = []
        
        # Look for file paths in common result fields
        result_str = str(execution_result)
        
        # Simple pattern matching for common file path patterns
        import re
        patterns = [
            r'/[a-zA-Z0-9_\-/\.]*\.[a-zA-Z0-9]+',  # Unix-style paths with extensions
            r'[a-zA-Z]:[\\a-zA-Z0-9_\-\\\.]*\.[a-zA-Z0-9]+'  # Windows-style paths
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, result_str)
            file_paths.extend(matches)
        
        return list(set(file_paths))  # Remove duplicates
    
    def _format_learning_content(self, learning_result: Dict[str, Any]) -> str:
        """Format learning result into natural language content"""
        content_parts = []
        
        if learning_result.get('lessons_learned'):
            content_parts.append(f"Key lessons: {learning_result['lessons_learned']}")
        
        if learning_result.get('personal_insights'):
            content_parts.append(f"Personal insights: {learning_result['personal_insights']}")
        
        if learning_result.get('creative_discoveries'):
            content_parts.append(f"Creative discoveries: {learning_result['creative_discoveries']}")
        
        if learning_result.get('future_implications'):
            content_parts.append(f"Future implications: {learning_result['future_implications']}")
        
        if not content_parts:
            content_parts.append("I'm processing what I learned from this experience and how it shapes my understanding.")
        
        return ". ".join(content_parts)
    
    def _handle_user_input(self, user_message: str) -> None:
        """Handle user input during autonomous operation"""
        try:
            # Journal the user interaction
            user_entry = JournalEntry(
                entry_type=JournalEntryType.USER_INTERACTION,
                title="The user wants to communicate with me",
                content=f"I received a message from the user: '{user_message}'. I should consider this input in my decision-making and respond appropriately.",
                emotion="curious",
                importance=9,
                metadata={'user_message': user_message, 'received_at': datetime.now().isoformat()},
                tags=['user-input', 'interaction', 'communication']
            )
            self.journaling_system.log_journal_entry(user_entry)
            
            # Add to current context for next decision cycle
            if not hasattr(self, 'pending_user_inputs'):
                self.pending_user_inputs = []
            self.pending_user_inputs.append({
                'message': user_message,
                'timestamp': datetime.now().isoformat()
            })
            
            self.logger.info(f"📨 User input received: {user_message}")
        
        except Exception as e:
            self.logger.error(f"Error handling user input: {e}")