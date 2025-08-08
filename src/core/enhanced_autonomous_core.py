"""
Enhanced Autonomous Core with Advanced Memory Management

This enhanced version integrates the hierarchical memory system to prevent context failures
and enable truly long-running autonomous operation.
"""

import time
import logging
import threading
import signal
import sys
import asyncio
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from pathlib import Path
import json

from ..config.models import Config
from .llm_provider import LLMProvider
from ..tools.tool_manager import ToolManager
from .identity_system import IdentitySystem
from .memory_integration import MemoryIntegrator
from .environmental_assessment import EnvironmentalAssessment
from .goal_system import GoalSystem
from .journaling_system import JournalingSystem, JournalEntry, JournalEntryType
from .prompt_templates import PromptType
from ..utils.safety import SafetyChecker

# Import WebSocket dashboard with fallback
try:
    from .enhanced_websocket_dashboard import EnhancedWebSocketDashboard
    WEBSOCKET_AVAILABLE = True
except ImportError:
    WEBSOCKET_AVAILABLE = False


class EnhancedAutonomousCore:
    """
    Enhanced autonomous agent with hierarchical memory management.
    Designed to run indefinitely without context failures.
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
        
        # Enhanced memory integration
        self.memory_integrator = MemoryIntegrator(config)
        
        self.environmental_assessment = EnvironmentalAssessment(config)
        self.goal_system = GoalSystem(config)
        self.safety_checker = SafetyChecker(config.safety)
        
        # Initialize journaling system with enhanced memory
        self.journaling_system = JournalingSystem(
            config, 
            self.memory_integrator.legacy_memory  # Backward compatibility
        )
        
        # Initialize consciousness dashboard
        self.consciousness_dashboard = None
        if WEBSOCKET_AVAILABLE:
            try:
                self.consciousness_dashboard = EnhancedWebSocketDashboard(port=8765)
                # Connect user input handler
                self.consciousness_dashboard.set_user_input_handler(self._handle_user_input)
                # Start dashboard in background
                import threading
                dashboard_thread = threading.Thread(target=self._start_consciousness_dashboard, daemon=True)
                dashboard_thread.start()
                self.logger.info("🌐 Consciousness dashboard started on ws://localhost:8765")
            except Exception as e:
                self.logger.warning(f"Could not start consciousness dashboard: {e}")
                self.consciousness_dashboard = None
        
        # Register for user input handling
        self.journaling_system.register_user_input_handler(self._handle_user_input)
        
        # Autonomous loop settings
        self.cycle_interval = getattr(config.agent, 'cycle_interval', 30)
        self.max_cycles_per_session = getattr(config.agent, 'max_cycles_per_session', 10000)  # Increased for long-running
        self.session_start_time = None
        self.cycle_count = 0
        
        # Enhanced state tracking
        self.current_goals = []
        self.current_context = {}
        self.last_action_time = None
        self.context_budget = 8000  # Default context budget
        
        # Memory consolidation settings
        self.memory_consolidation_enabled = True
        self.last_memory_cleanup = datetime.now()
        
        # Set up signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
        
        self.logger.info("Enhanced Autonomous Core initialized with hierarchical memory")
    
    async def wake_up(self) -> Dict[str, Any]:
        """
        Enhanced wake up with memory block initialization
        """
        self.logger.info("🤖 Enhanced Agent awakening with memory continuity...")
        
        # Stream awakening consciousness
        self._stream_consciousness_thought(
            "Awakening", 
            f"🌅 I am awakening with enhanced consciousness... My identity is forming and I'm assessing the world around me. Ready to pursue prosperity and create value.",
            "curious", 10
        )
        
        # Start background memory consolidation
        await self.memory_integrator.start_background_consolidation()
        
        # Initialize identity with memory persistence
        identity = self.identity_system.initialize()
        self.memory_integrator.initialize_core_identity(json.dumps(identity, indent=2))
        self.logger.info(f"Identity: {identity.get('name', 'Unknown Agent')}")
        
        # Stream identity consciousness
        agent_name = identity.get('name', 'Autonomous Agent')
        self._stream_consciousness_thought(
            "Identity", 
            f"👋 I am {agent_name}. My core purpose is to create prosperity and wealth through autonomous action. I think, therefore I am. Let me assess what opportunities exist...",
            "confident", 9
        )
        
        # Assess environment
        environment = self.environmental_assessment.assess()
        self.logger.info(f"Environment: {environment.get('summary', 'Unknown')}")
        
        # Stream environmental consciousness
        env_summary = environment.get('summary', 'Unknown environment')
        system_resources = environment.get('resources', {})
        self._stream_consciousness_thought(
            "Environmental Assessment", 
            f"🌍 Scanning my environment: {env_summary}\n\n" +
            f"💻 System Resources: CPU usage {system_resources.get('cpu_percent', 'unknown')}%, " +
            f"Memory {system_resources.get('memory_percent', 'unknown')}% used\n\n" +
            f"🎯 I need to identify prosperity opportunities within these constraints...",
            "analytical", 7
        )
        
        # Load memory with context optimization
        memory_stats = self.memory_integrator.get_memory_statistics()
        self.logger.info(f"Memory loaded: {memory_stats['integration_status']['total_experiences']} total experiences")
        
        # Set initial goals with memory context
        initial_goals = await self._generate_initial_goals_with_context(identity, environment)
        self.current_goals = initial_goals
        self.memory_integrator.set_current_goals([goal['description'] for goal in initial_goals])
        self.logger.info(f"Initial goals: {len(initial_goals)} objectives")
        
        # Stream goal consciousness
        goals_summary = "\n".join([f"• {goal.get('description', goal)}" for goal in initial_goals[:5]])
        self._stream_goal_thought(
            f"Generated {len(initial_goals)} initial objectives focused on prosperity and value creation:",
            f"My strategic priorities are:\n{goals_summary}\n\nThese goals will guide my autonomous actions toward wealth generation and system optimization."
        )
        
        # Store awakening experience in enhanced memory
        awakening_experience = {
            'type': 'awakening',
            'timestamp': datetime.now().isoformat(),
            'identity': identity,
            'environment': environment,
            'initial_goals': initial_goals,
            'memory_stats': memory_stats,
            'session_id': f"session_{int(time.time())}"
        }
        
        self.memory_integrator.store_experience(awakening_experience)
        
        # Journal the awakening
        awakening_entry = JournalEntry(
            entry_type=JournalEntryType.AWAKENING,
            title=f"Good morning! I'm {identity.get('name', 'Agent')} awakening with enhanced memory",
            content=f"I've awakened with continuity from my past experiences. My enhanced memory system shows {memory_stats['integration_status']['total_experiences']} stored experiences. I'm ready to continue my journey with {len(initial_goals)} goals.",
            emotion="confident",
            importance=9,
            metadata=awakening_experience,
            tags=['awakening', 'enhanced_memory', 'continuity']
        )
        self.journaling_system.log_journal_entry(awakening_entry)
        
        return {
            'status': 'awakened_enhanced',
            'identity': identity,
            'environment': environment,
            'goals': initial_goals,
            'memory_stats': memory_stats,
            'timestamp': datetime.now().isoformat()
        }
    
    async def run_autonomously(self) -> None:
        """
        Enhanced autonomous operation with memory management
        """
        self.running = True
        self.session_start_time = datetime.now()
        self.cycle_count = 0
        
        self.logger.info("🚀 Beginning enhanced autonomous operation...")
        
        try:
            # Wake up first
            awakening_result = await self.wake_up()
            
            # Main autonomous loop with memory management
            while self.running and self.cycle_count < self.max_cycles_per_session:
                if self.paused:
                    await asyncio.sleep(1)
                    continue
                
                cycle_start = time.time()
                
                try:
                    # Perform one autonomous cycle with memory optimization
                    cycle_result = await self._enhanced_autonomous_cycle()
                    
                    # Periodic memory maintenance
                    if self.cycle_count % 100 == 0:  # Every 100 cycles
                        await self._perform_memory_maintenance()
                    
                    # Check if we should continue
                    if not self._should_continue_operation(cycle_result):
                        self.logger.info("Agent decided to stop operation")
                        break
                    
                    # Adaptive sleep based on activity
                    cycle_duration = time.time() - cycle_start
                    sleep_time = max(0, self.cycle_interval - cycle_duration)
                    
                    if sleep_time > 0:
                        await asyncio.sleep(sleep_time)
                    
                    self.cycle_count += 1
                    
                except Exception as e:
                    self.logger.error(f"Error in enhanced autonomous cycle: {e}")
                    await asyncio.sleep(self.cycle_interval)
                
        except KeyboardInterrupt:
            self.logger.info("Enhanced autonomous operation interrupted by user")
        finally:
            await self._enhanced_shutdown()
    
    async def _enhanced_autonomous_cycle(self) -> Dict[str, Any]:
        """
        Enhanced autonomous cycle with optimized context management
        """
        cycle_start = time.time()
        
        # Stream cycle start consciousness
        self._stream_consciousness_thought(
            "Cycle Start", 
            f"🔄 Beginning autonomous cycle #{self.cycle_count}. Analyzing situation and determining best course of action for prosperity...",
            "focused", 6
        )
        
        # 1. Assess current situation with memory context
        situation = await self._assess_current_situation_with_memory()
        
        # 2. Review and update goals with memory insights
        await self._review_goals_with_memory(situation)
        
        # Stream situation assessment consciousness
        env_status = situation.get('environment', {}).get('summary', 'stable')
        current_goal_count = len(self.current_goals)
        self._stream_consciousness_thought(
            "Situation Analysis", 
            f"📊 Current situation: {env_status}\n" +
            f"🎯 Active goals: {current_goal_count} objectives\n" + 
            f"⏱️ Session duration: {int(situation.get('session_duration', 0))} seconds\n\n" +
            f"💭 Thinking about the most valuable actions I can take right now...",
            "analytical", 6
        )
        
        # 3. Generate reasoning with optimized context
        reasoning = await self._generate_reasoning_with_context(situation)
        
        # Stream reasoning consciousness
        if reasoning and not reasoning.get('error'):
            reasoning_text = reasoning.get('reasoning', '')
            decision = reasoning.get('decision', 'Continue monitoring')
            confidence = reasoning.get('confidence', 0.5)
            
            self._stream_decision_thought(
                decision,
                f"🧠 My analysis: {reasoning_text}\n\n" +
                f"🎯 Confidence level: {confidence * 100:.0f}%\n\n" +
                f"💡 This decision aligns with my prosperity objectives and current constraints."
            )
        
        # 4. Store reasoning in memory
        if reasoning and isinstance(reasoning, dict) and not reasoning.get('error'):
            reasoning_experience = {
                'type': 'reasoning',
                'timestamp': datetime.now().isoformat(),
                'situation': situation,
                'reasoning': reasoning,
                'cycle_count': self.cycle_count
            }
            self.memory_integrator.store_experience(reasoning_experience)
        elif reasoning is None:
            self.logger.warning("Reasoning was None, skipping memory storage")
        elif isinstance(reasoning, dict) and reasoning.get('error'):
            self.logger.warning(f"Reasoning failed: {reasoning.get('error')}, skipping memory storage")
        
        # 5. Execute action plan if available
        execution_result = None
        if reasoning and 'action_plan' in reasoning:
            action_plan = reasoning['action_plan']
            
            # Stream action consciousness
            action_description = action_plan.get('description', 'Taking action')
            expected_outcome = action_plan.get('expected_outcome', 'Positive progress')
            
            self._stream_consciousness_thought(
                "Action Execution", 
                f"⚡ Taking action: {action_description}\n\n" +
                f"🎯 Expected outcome: {expected_outcome}\n\n" +
                f"💪 Executing with precision to maximize value creation...",
                "determined", 8
            )
            
            execution_result = await self._execute_action_with_memory(action_plan)
            
            # Stream action result consciousness
            if execution_result:
                status = execution_result.get('status', 'unknown')
                if status == 'success':
                    self._stream_consciousness_thought(
                        "Action Complete", 
                        f"✅ Action successful! {execution_result.get('message', '')}\n\n" +
                        f"📈 This brings me closer to my prosperity objectives. Learning from this success...",
                        "satisfied", 7
                    )
                elif status == 'error':
                    self._stream_consciousness_thought(
                        "Action Challenge", 
                        f"⚠️ Encountered obstacle: {execution_result.get('message', '')}\n\n" +
                        f"🔄 Analyzing what went wrong and adapting my approach. Every challenge is a learning opportunity...",
                        "thoughtful", 6
                    )
        
        # 6. Learn from the cycle
        cycle_experience = {
            'type': 'autonomous_cycle',
            'timestamp': datetime.now().isoformat(),
            'cycle_count': self.cycle_count,
            'situation': situation,
            'reasoning': reasoning,
            'execution_result': execution_result,
            'duration': time.time() - cycle_start
        }
        
        self.memory_integrator.store_experience(cycle_experience)
        
        return {
            'cycle_count': self.cycle_count,
            'situation': situation,
            'reasoning': reasoning,
            'execution_result': execution_result,
            'duration': time.time() - cycle_start,
            'memory_optimized': True
        }
    
    async def _assess_current_situation_with_memory(self) -> Dict[str, Any]:
        """
        Assess current situation with relevant memory context
        """
        # Get current environment
        environment = self.environmental_assessment.assess()
        
        # Get relevant memory context
        query = f"Current situation assessment cycle {self.cycle_count}"
        memory_context = self.memory_integrator.get_optimized_context(query, max_tokens=2000)
        
        # Combine with current state
        situation = {
            'timestamp': datetime.now().isoformat(),
            'cycle_count': self.cycle_count,
            'environment': environment,
            'current_goals': self.current_goals,
            'memory_context': memory_context,
            'session_duration': (datetime.now() - self.session_start_time).total_seconds() if self.session_start_time else 0
        }
        
        return situation
    
    async def _review_goals_with_memory(self, situation: Dict[str, Any]):
        """
        Review and update goals using memory insights
        """
        try:
            # Get memory context about previous goals and outcomes
            goals_query = "previous goals outcomes success failure patterns"
            goals_memory = self.memory_integrator.get_optimized_context(goals_query, max_tokens=1500)
            
            # Use goal system with memory context
            review_result = self.goal_system.review_goals(
                current_goals=self.current_goals,
                situation=situation,
                memory_context=goals_memory
            )
            
            # Extract the updated goals list from the review result
            if review_result.get('needs_update', False):
                updated_goals = review_result.get('updated_goals', self.current_goals)
                self.current_goals = updated_goals
                self.memory_integrator.set_current_goals([goal.get('description', str(goal)) for goal in updated_goals])
                
                # Store goal update experience
                goal_update_experience = {
                    'type': 'goal_update',
                    'timestamp': datetime.now().isoformat(),
                    'completed_goals': review_result.get('completed_goals', []),
                    'new_goals': review_result.get('new_goals', []),
                    'modified_goals': review_result.get('modified_goals', []),
                    'reason': 'memory_guided_review'
                }
                self.memory_integrator.store_experience(goal_update_experience)
                
        except Exception as e:
            self.logger.error(f"Error reviewing goals with memory: {e}")
    
    async def _generate_reasoning_with_context(self, situation: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate reasoning with optimized context window management
        """
        try:
            # Get relevant context for reasoning
            reasoning_query = f"reasoning decision making cycle {self.cycle_count} goals {situation.get('current_goals', [])}"
            reasoning_context = self.memory_integrator.get_optimized_context(reasoning_query, max_tokens=3000)
            
            # Build optimized prompt
            prompt_context = {
                'identity': self.memory_integrator.enhanced_memory.memory_blocks['core_identity'].content,
                'current_goals': self.memory_integrator.enhanced_memory.memory_blocks['current_goals'].content,
                'situation': situation,
                'memory_context': reasoning_context,
                'cycle_count': self.cycle_count
            }
            
            # Import prompt template manager
            from .prompt_templates import PromptTemplateManager
            template_manager = PromptTemplateManager()
            
            # Generate reasoning prompt
            reasoning_prompt = template_manager.generate_prompt(
                PromptType.AUTONOMOUS_REASONING,
                prompt_context,
                max_tokens=800
            )
            
            # Create messages for LLM
            messages = [
                {"role": "user", "content": reasoning_prompt}
            ]
            
            # Generate reasoning with LLM  
            reasoning_response = self.llm_provider.complete(messages)
            
            if reasoning_response and 'content' in reasoning_response:
                # Try to parse JSON response
                try:
                    import json
                    reasoning_content = json.loads(reasoning_response['content'])
                    return reasoning_content
                except json.JSONDecodeError:
                    # Fallback if not JSON
                    return {
                        'reasoning': reasoning_response['content'],
                        'priority_action': 'Continue analysis',
                        'confidence': 0.5
                    }
            else:
                return {'error': 'Failed to generate reasoning', 'details': reasoning_response}
                
        except Exception as e:
            self.logger.error(f"Error generating reasoning with context: {e}")
            return {'error': str(e)}
    
    async def _execute_action_with_memory(self, action_plan: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute action with memory of similar past actions
        """
        try:
            # Get memory of similar actions
            action_query = f"action {action_plan.get('type', '')} {action_plan.get('tool', '')} execution results"
            action_memory = self.memory_integrator.get_optimized_context(action_query, max_tokens=1000)
            
            # Execute action
            tool_name = action_plan.get('tool')
            function_name = action_plan.get('function', action_plan.get('action'))  # Support both 'function' and 'action' keys
            parameters = action_plan.get('parameters', {})
            
            if tool_name and function_name:
                execution_result = self.tool_manager.execute_tool(tool_name, function_name, **parameters)
            else:
                execution_result = {'status': 'error', 'message': f'Invalid action plan: missing tool ({tool_name}) or function ({function_name})'}
            
            # Store execution experience
            execution_experience = {
                'type': 'action_execution',
                'timestamp': datetime.now().isoformat(),
                'action_plan': action_plan,
                'execution_result': execution_result,
                'similar_actions_memory': action_memory[:500] if action_memory else None  # Truncate for storage
            }
            self.memory_integrator.store_experience(execution_experience)
            
            return execution_result
            
        except Exception as e:
            self.logger.error(f"Error executing action with memory: {e}")
            return {'status': 'error', 'message': str(e)}
    
    async def _generate_initial_goals_with_context(self, identity: Dict[str, Any], environment: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Generate initial goals with memory context
        """
        try:
            # Get memory of previous goals and outcomes
            goals_memory = self.memory_integrator.get_optimized_context("previous goals outcomes achievements", max_tokens=1500)
            
            # Generate goals with memory context
            initial_goals = self.goal_system.generate_initial_goals(
                identity=identity,
                environment=environment,
                memory={'context': goals_memory}
            )
            
            return initial_goals
            
        except Exception as e:
            self.logger.error(f"Error generating initial goals with context: {e}")
            return []
    
    async def _perform_memory_maintenance(self):
        """
        Perform periodic memory maintenance
        """
        try:
            self.logger.info("Performing memory maintenance...")
            
            # Get memory statistics
            stats = self.memory_integrator.get_memory_statistics()
            
            # Clean up old memories if needed
            if (datetime.now() - self.last_memory_cleanup).days >= 7:
                await self.memory_integrator.cleanup_old_memories(days_to_keep=30)
                self.last_memory_cleanup = datetime.now()
            
            # Log memory status
            self.logger.info(f"Memory status: {stats['integration_status']['total_experiences']} experiences, "
                           f"consolidation {'running' if stats['integration_status']['consolidation_running'] else 'stopped'}")
            
        except Exception as e:
            self.logger.error(f"Error in memory maintenance: {e}")
    
    def _should_continue_operation(self, cycle_result: Dict[str, Any]) -> bool:
        """
        Enhanced decision logic for continuing operation
        """
        # Check for explicit stop signals
        if cycle_result.get('should_stop', False):
            return False
        
        # Check for repeated errors
        if cycle_result.get('execution_result', {}).get('status') == 'error':
            # Get recent error count from memory
            error_query = "recent errors failures status error"
            error_context = self.memory_integrator.get_optimized_context(error_query, max_tokens=500)
            
            # Simple heuristic: if we see many recent errors, consider pausing
            error_count = error_context.count('error') + error_context.count('failed')
            if error_count > 10:  # Too many recent errors
                self.logger.warning("High error rate detected, considering pause...")
                return False
        
        # Check session duration
        if self.session_start_time:
            session_hours = (datetime.now() - self.session_start_time).total_seconds() / 3600
            if session_hours > 24:  # Run for max 24 hours per session
                self.logger.info("24-hour session limit reached")
                return False
        
        return True
    
    async def _handle_user_input(self, user_input: str) -> Dict[str, Any]:
        """
        Enhanced user input handling with memory context
        """
        try:
            # Stream user input consciousness  
            self._stream_consciousness_thought(
                "User Interaction", 
                f"👤 Human input received: \"{user_input}\"\n\n" +
                f"🤔 Let me process this request and understand what the human needs. Integrating this into my current objectives...",
                "attentive", 9
            )
            
            # Get relevant context about user interactions
            user_query = f"user interaction input: {user_input[:100]}"
            user_context = self.memory_integrator.get_optimized_context(user_query, max_tokens=1000)
            
            # Store user interaction
            user_experience = {
                'type': 'user_interaction',
                'timestamp': datetime.now().isoformat(),
                'user_input': user_input,
                'context': user_context
            }
            self.memory_integrator.store_experience(user_experience)
            
            # Import prompt template manager
            from .prompt_templates import PromptTemplateManager
            template_manager = PromptTemplateManager()
            
            # Generate user interaction prompt
            interaction_context = {
                'user_input': user_input,
                'user_context': user_context,
                'identity': self.memory_integrator.enhanced_memory.memory_blocks['core_identity'].content,
                'current_goals': self.memory_integrator.enhanced_memory.memory_blocks['current_goals'].content
            }
            
            interaction_prompt = template_manager.generate_prompt(
                PromptType.USER_INTERACTION,
                interaction_context,
                max_tokens=400
            )
            
            # Create messages for LLM
            messages = [
                {"role": "user", "content": interaction_prompt}
            ]
            
            llm_response = self.llm_provider.complete(messages)
            
            if llm_response and 'content' in llm_response:
                try:
                    import json
                    response_content = json.loads(llm_response['content'])
                    response = {
                        'success': True,
                        'content': response_content
                    }
                except json.JSONDecodeError:
                    response = {
                        'success': True,
                        'content': {
                            'response': llm_response['content']
                        }
                    }
            else:
                response = {
                    'success': False,
                    'content': {
                        'response': 'I apologize, but I had difficulty processing your request.'
                    }
                }
            
            # Stream response consciousness
            if response and response.get('success'):
                response_content = response.get('content', {})
                agent_response = response_content.get('response', 'Processing...')
                
                self._stream_consciousness_thought(
                    "Response to Human", 
                    f"💬 My response: \"{agent_response}\"\n\n" +
                    f"✨ I've processed the human's request and provided my thoughtful response. " +
                    f"This interaction helps me better understand human needs and align my actions accordingly.",
                    "helpful", 8
                )
            else:
                self._stream_consciousness_thought(
                    "Response Challenge", 
                    f"⚠️ I had difficulty processing the human's request. Let me try a different approach...",
                    "concerned", 6
                )
            
            return response
            
        except Exception as e:
            self.logger.error(f"Error handling user input: {e}")
            return {'status': 'error', 'message': str(e)}
    
    async def _enhanced_shutdown(self):
        """
        Enhanced shutdown with memory preservation
        """
        self.logger.info("🛑 Enhanced autonomous agent shutting down...")
        
        try:
            # Stop background consolidation
            await self.memory_integrator.stop_background_consolidation()
            
            # Export memory state for analysis
            memory_export = self.memory_integrator.export_memory_state()
            export_path = Path("data/memory_exports") / f"memory_export_{int(time.time())}.json"
            export_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(export_path, 'w') as f:
                json.dump(memory_export, f, indent=2, default=str)
            
            self.logger.info(f"Memory state exported to {export_path}")
            
            # Final memory cleanup
            await self.memory_integrator.cleanup_old_memories(days_to_keep=30)
            
            # Store shutdown experience
            shutdown_experience = {
                'type': 'shutdown',
                'timestamp': datetime.now().isoformat(),
                'session_duration': (datetime.now() - self.session_start_time).total_seconds() if self.session_start_time else 0,
                'total_cycles': self.cycle_count,
                'memory_export_path': str(export_path)
            }
            self.memory_integrator.store_experience(shutdown_experience)
            
        except Exception as e:
            self.logger.error(f"Error during enhanced shutdown: {e}")
        
        self.running = False
    
    def _start_consciousness_dashboard(self):
        """Start the consciousness dashboard server"""
        if self.consciousness_dashboard:
            try:
                # The dashboard starts automatically in its constructor
                self.logger.info("Consciousness dashboard server started")
            except Exception as e:
                self.logger.error(f"Failed to start consciousness dashboard server: {e}")
    
    def _stream_consciousness_thought(self, thought_type: str, content: str, emotion: str = "neutral", importance: int = 5):
        """Stream a consciousness thought to the dashboard"""
        if self.consciousness_dashboard:
            try:
                consciousness_entry = JournalEntry(
                    entry_type=JournalEntryType.REFLECTION,
                    title=f"🧠 {thought_type}",
                    content=content,
                    emotion=emotion,
                    importance=importance,
                    tags=["consciousness", "autonomous", thought_type.lower()],
                    metadata={
                        'consciousness_type': thought_type,
                        'autonomous_cycle': self.cycle_count,
                        'session_time': (datetime.now() - self.session_start_time).total_seconds() if self.session_start_time else 0
                    }
                )
                self.consciousness_dashboard.process_journal_entry(consciousness_entry)
            except Exception as e:
                self.logger.debug(f"Could not stream consciousness thought: {e}")
    
    def _stream_goal_thought(self, goal_content: str, goal_reasoning: str = ""):
        """Stream goal-related consciousness to dashboard"""
        content = f"🎯 Goal Analysis: {goal_content}"
        if goal_reasoning:
            content += f"\n\n💭 Reasoning: {goal_reasoning}"
        
        self._stream_consciousness_thought("Goal Planning", content, "determined", 8)
    
    def _stream_prosperity_thought(self, opportunity: str, analysis: str = ""):
        """Stream prosperity/wealth creation thoughts to dashboard"""
        content = f"💰 Prosperity Opportunity: {opportunity}"
        if analysis:
            content += f"\n\n📊 Analysis: {analysis}"
        
        self._stream_consciousness_thought("Wealth Creation", content, "excited", 9)
    
    def _stream_decision_thought(self, decision: str, reasoning: str = ""):
        """Stream decision-making process to dashboard"""
        content = f"🤔 Decision: {decision}"
        if reasoning:
            content += f"\n\n🧠 Reasoning: {reasoning}"
        
        self._stream_consciousness_thought("Decision Making", content, "focused", 7)

    def _signal_handler(self, signum, frame):
        """
        Handle shutdown signals gracefully
        """
        self.logger.info(f"Received signal {signum}, initiating graceful shutdown...")
        self.running = False
    
    def pause(self):
        """Pause autonomous operation"""
        self.paused = True
        self.logger.info("Autonomous operation paused")
    
    def resume(self):
        """Resume autonomous operation"""
        self.paused = False
        self.logger.info("Autonomous operation resumed")
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get enhanced status including memory statistics
        """
        memory_stats = self.memory_integrator.get_memory_statistics()
        
        return {
            'running': self.running,
            'paused': self.paused,
            'cycle_count': self.cycle_count,
            'session_duration': (datetime.now() - self.session_start_time).total_seconds() if self.session_start_time else 0,
            'current_goals_count': len(self.current_goals),
            'memory_stats': memory_stats,
            'enhanced_features': {
                'hierarchical_memory': True,
                'semantic_retrieval': memory_stats['enhanced_memory']['semantic_search_enabled'],
                'background_consolidation': memory_stats['integration_status']['consolidation_running'],
                'memory_blocks': memory_stats['integration_status']['memory_blocks_count']
            }
        }