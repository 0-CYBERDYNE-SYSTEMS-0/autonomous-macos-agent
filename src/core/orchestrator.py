import time
import threading
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, List, Any, Optional, Callable
from ..config.models import Config
from .llm_provider import LLMProvider
from .agent import Agent
from ..tools.tool_manager import ToolManager

class Orchestrator:
    """
    Core orchestrator that manages parallel agent execution
    Based on the elegant architecture from the ditto project
    """
    
    def __init__(self, config: Config):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.llm_provider = LLMProvider(config)
        self.tool_manager = ToolManager(config)
        
        # Orchestrator settings
        self.num_agents = config.orchestrator.max_workers
        self.task_timeout = config.agent.task_timeout
        self.enable_synthesis = config.orchestrator.enable_synthesis
        self.synthesis_model = config.orchestrator.synthesis_model
        
        # Progress tracking
        self.progress_lock = threading.Lock()
        self.agent_progress: Dict[int, str] = {}
        self.progress_callback: Optional[Callable] = None
        
        self.logger.info(f"Orchestrator initialized with {self.num_agents} agents")
    
    def set_progress_callback(self, callback: Callable[[int, str], None]) -> None:
        """Set a callback for progress updates"""
        self.progress_callback = callback
    
    def execute_task(self, user_task: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Execute a task using parallel agent architecture
        
        Phase 1: Dynamic Task Decomposition
        Phase 2: Parallel Execution  
        Phase 3: AI-Driven Synthesis
        """
        start_time = time.time()
        
        try:
            # Phase 1: Dynamic Task Decomposition
            self.logger.info("Phase 1: Dynamic Task Decomposition")
            subtasks = self._decompose_task(user_task, context)
            
            if not subtasks:
                return {
                    'status': 'error',
                    'message': 'Failed to decompose task',
                    'execution_time': time.time() - start_time
                }
            
            # Phase 2: Parallel Execution
            self.logger.info("Phase 2: Parallel Execution")
            agent_results = self._execute_parallel(subtasks)
            
            # Phase 3: AI-Driven Synthesis
            self.logger.info("Phase 3: AI-Driven Synthesis")
            if self.enable_synthesis and len(agent_results) > 1:
                final_result = self._synthesize_results(user_task, agent_results)
            else:
                final_result = self._concatenate_results(agent_results)
            
            execution_time = time.time() - start_time
            
            return {
                'status': 'success',
                'task': user_task,
                'subtasks': subtasks,
                'agent_results': agent_results,
                'final_result': final_result,
                'execution_time': execution_time,
                'num_agents': len(agent_results)
            }
            
        except Exception as e:
            self.logger.error(f"Task execution failed: {e}")
            return {
                'status': 'error',
                'message': str(e),
                'execution_time': time.time() - start_time
            }
    
    def _decompose_task(self, user_task: str, context: Optional[Dict[str, Any]] = None) -> List[str]:
        """
        Dynamic task decomposition using AI
        Generates specialized questions/subtasks for parallel execution
        """
        try:
            decomposition_prompt = f"""
            You are an expert task decomposer for autonomous macOS agents. Your job is to break down complex tasks into {self.num_agents} specialized subtasks that can be executed in parallel.

            Original Task: {user_task}
            
            Context: {context or 'No additional context provided'}
            
            Available Tools:
            - Screenshot: Take screenshots, find images on screen, get screen dimensions
            - Mouse: Click, drag, move, scroll
            - Keyboard: Type text, press keys, key combinations
            - App Control: Launch, quit, activate applications
            
            Break this task into exactly {self.num_agents} specialized subtasks that:
            1. Can be executed independently and in parallel
            2. Each focuses on a specific aspect of the main task
            3. Together accomplish the complete original task
            4. Are concrete and actionable
            
            Return only the {self.num_agents} subtasks, one per line, no numbering:
            """
            
            messages = [{"role": "user", "content": decomposition_prompt}]
            response = self.llm_provider.complete(messages)
            
            if response.get('status') == 'error':
                self.logger.warning("AI decomposition failed, using fallback")
                return self._fallback_decomposition(user_task)
            
            # Parse the response into subtasks
            content = response.get('content', '').strip()
            subtasks = [line.strip() for line in content.split('\n') if line.strip()]
            
            # Ensure we have the right number of subtasks
            if len(subtasks) != self.num_agents:
                self.logger.warning(f"Expected {self.num_agents} subtasks, got {len(subtasks)}")
                if len(subtasks) > self.num_agents:
                    subtasks = subtasks[:self.num_agents]
                elif len(subtasks) < self.num_agents:
                    subtasks.extend(self._fallback_decomposition(user_task)[len(subtasks):])
            
            self.logger.info(f"Task decomposed into {len(subtasks)} subtasks")
            return subtasks
            
        except Exception as e:
            self.logger.error(f"Task decomposition failed: {e}")
            return self._fallback_decomposition(user_task)
    
    def _fallback_decomposition(self, user_task: str) -> List[str]:
        """Fallback task decomposition using templates"""
        templates = [
            f"Analyze the requirements for: {user_task}",
            f"Plan the execution steps for: {user_task}",
            f"Identify necessary tools and resources for: {user_task}",
            f"Execute the main actions for: {user_task}"
        ]
        
        return templates[:self.num_agents]
    
    def _execute_parallel(self, subtasks: List[str]) -> List[Dict[str, Any]]:
        """
        Execute subtasks in parallel using ThreadPoolExecutor
        This is the core 27-line magic from the ditto architecture
        """
        agent_results = []
        
        # Initialize progress tracking
        with self.progress_lock:
            self.agent_progress = {i: "starting" for i in range(self.num_agents)}
        
        # The magic 27 lines of parallel execution
        with ThreadPoolExecutor(max_workers=self.num_agents) as executor:
            future_to_agent = {
                executor.submit(self.run_agent_parallel, i, subtasks[i]): i
                for i in range(len(subtasks))
            }
            
            for future in as_completed(future_to_agent, timeout=self.task_timeout):
                try:
                    result = future.result()
                    agent_results.append(result)
                    
                    agent_id = future_to_agent[future]
                    with self.progress_lock:
                        self.agent_progress[agent_id] = "completed"
                    
                    self.logger.info(f"Agent {agent_id} completed")
                    
                except Exception as e:
                    agent_id = future_to_agent[future]
                    self.logger.error(f"Agent {agent_id} failed: {e}")
                    
                    error_result = {
                        'agent_id': agent_id,
                        'status': 'error',
                        'message': str(e),
                        'subtask': subtasks[agent_id] if agent_id < len(subtasks) else 'unknown'
                    }
                    agent_results.append(error_result)
                    
                    with self.progress_lock:
                        self.agent_progress[agent_id] = "failed"
        
        return agent_results
    
    def run_agent_parallel(self, agent_id: int, subtask: str) -> Dict[str, Any]:
        """
        Run a single agent in parallel
        Each agent gets a fresh instance for isolation
        """
        try:
            # Update progress
            with self.progress_lock:
                self.agent_progress[agent_id] = "running"
                if self.progress_callback:
                    self.progress_callback(agent_id, "running")
            
            # Create fresh agent instance for isolation
            agent = Agent(
                agent_id=agent_id,
                llm_provider=self.llm_provider,
                tool_manager=self.tool_manager,
                config=self.config
            )
            
            # Execute the subtask
            result = agent.execute_task(subtask)
            
            # Add agent metadata
            result['agent_id'] = agent_id
            result['subtask'] = subtask
            
            return result
            
        except Exception as e:
            self.logger.error(f"Agent {agent_id} execution failed: {e}")
            return {
                'agent_id': agent_id,
                'subtask': subtask,
                'status': 'error',
                'message': str(e)
            }
    
    def _synthesize_results(self, original_task: str, agent_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        AI-driven synthesis of agent results
        Uses a special synthesis agent with NO tools
        """
        try:
            synthesis_prompt = f"""
            You are a synthesis agent responsible for combining the results of multiple specialized agents into a coherent final result.

            Original Task: {original_task}
            
            Agent Results:
            {self._format_agent_results_for_synthesis(agent_results)}
            
            Your job is to:
            1. Analyze all agent results
            2. Identify successful completions and failures
            3. Combine successful results into a coherent final outcome
            4. Provide a clear summary of what was accomplished
            5. Note any partial completions or failures
            
            Provide a comprehensive synthesis that gives the user a clear understanding of:
            - What was successfully completed
            - What failed and why
            - Overall task completion status
            - Any recommendations for next steps
            
            Be concise but thorough.
            """
            
            messages = [{"role": "user", "content": synthesis_prompt}]
            
            # Use synthesis model (no tools)
            response = self.llm_provider.complete(
                messages, 
                model=self.synthesis_model.split('/')[-1] if '/' in self.synthesis_model else self.synthesis_model
            )
            
            if response.get('status') == 'error':
                self.logger.warning("AI synthesis failed, using fallback")
                return self._concatenate_results(agent_results)
            
            return {
                'type': 'synthesis',
                'content': response.get('content', ''),
                'model': response.get('model', 'unknown'),
                'agent_count': len(agent_results),
                'successful_agents': len([r for r in agent_results if r.get('status') == 'success'])
            }
            
        except Exception as e:
            self.logger.error(f"Result synthesis failed: {e}")
            return self._concatenate_results(agent_results)
    
    def _format_agent_results_for_synthesis(self, agent_results: List[Dict[str, Any]]) -> str:
        """Format agent results for synthesis"""
        formatted = []
        
        for result in agent_results:
            agent_id = result.get('agent_id', 'unknown')
            subtask = result.get('subtask', 'unknown')
            status = result.get('status', 'unknown')
            
            formatted.append(f"Agent {agent_id} - Subtask: {subtask}")
            formatted.append(f"Status: {status}")
            
            if status == 'success':
                content = result.get('content', result.get('result', 'No content'))
                formatted.append(f"Result: {content}")
            else:
                message = result.get('message', 'No error message')
                formatted.append(f"Error: {message}")
            
            formatted.append("---")
        
        return "\n".join(formatted)
    
    def _concatenate_results(self, agent_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Fallback: concatenate results when synthesis fails
        """
        successful_results = [r for r in agent_results if r.get('status') == 'success']
        failed_results = [r for r in agent_results if r.get('status') != 'success']
        
        content_parts = []
        
        if successful_results:
            content_parts.append("Successful Results:")
            for result in successful_results:
                agent_id = result.get('agent_id', 'unknown')
                subtask = result.get('subtask', 'unknown')
                content = result.get('content', result.get('result', 'No content'))
                content_parts.append(f"Agent {agent_id} ({subtask}): {content}")
        
        if failed_results:
            content_parts.append("\nFailed Results:")
            for result in failed_results:
                agent_id = result.get('agent_id', 'unknown')
                subtask = result.get('subtask', 'unknown')
                message = result.get('message', 'No error message')
                content_parts.append(f"Agent {agent_id} ({subtask}): {message}")
        
        return {
            'type': 'concatenation',
            'content': '\n'.join(content_parts),
            'agent_count': len(agent_results),
            'successful_agents': len(successful_results)
        }
    
    def get_progress(self) -> Dict[int, str]:
        """Get current progress of all agents"""
        with self.progress_lock:
            return self.agent_progress.copy()
    
    def health_check(self) -> Dict[str, Any]:
        """Perform health check on orchestrator components"""
        return {
            'orchestrator': 'healthy',
            'num_agents': self.num_agents,
            'task_timeout': self.task_timeout,
            'enable_synthesis': self.enable_synthesis,
            'llm_provider': self.llm_provider.health_check(),
            'tool_manager': self.tool_manager.health_check()
        }