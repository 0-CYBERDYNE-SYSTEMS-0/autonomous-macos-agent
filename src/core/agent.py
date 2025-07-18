import time
import logging
from typing import Dict, List, Any, Optional
from ..config.models import Config
from .llm_provider import LLMProvider
from ..tools.tool_manager import ToolManager

class Agent:
    """
    Individual agent with full tool access and conversation context
    Each agent is a complete, isolated unit that receives a task and returns a result
    """
    
    def __init__(self, agent_id: int, llm_provider: LLMProvider, tool_manager: ToolManager, config: Config):
        self.agent_id = agent_id
        self.llm_provider = llm_provider
        self.tool_manager = tool_manager
        self.config = config
        self.logger = logging.getLogger(f"Agent-{agent_id}")
        
        # Agent settings
        self.max_iterations = 10
        self.max_retries = config.agent.max_retries
        self.safety_mode = config.agent.safety_mode
        
        # Conversation context
        self.conversation_history: List[Dict[str, str]] = []
        self.tool_usage_history: List[Dict[str, Any]] = []
        
        self.logger.info(f"Agent {agent_id} initialized")
    
    def execute_task(self, task: str) -> Dict[str, Any]:
        """
        Execute a task with full autonomy and tool access
        The agent will iterate until the task is complete or max iterations reached
        """
        start_time = time.time()
        
        try:
            self.logger.info(f"Starting task: {task}")
            
            # Initialize conversation with system prompt and task
            self._initialize_conversation(task)
            
            # Main execution loop
            for iteration in range(self.max_iterations):
                self.logger.info(f"Iteration {iteration + 1}/{self.max_iterations}")
                
                # Get next action from LLM
                action_response = self._get_next_action()
                
                if action_response.get('status') == 'error':
                    self.logger.error(f"LLM error: {action_response.get('message')}")
                    break
                
                # Parse and execute action
                execution_result = self._execute_action(action_response)
                
                # Check if task is complete
                if self._is_task_complete(execution_result):
                    self.logger.info("Task completed successfully")
                    break
                
                # Add results to conversation context
                self._update_conversation_context(execution_result)
                
                # Safety check
                if self.safety_mode and self._should_stop_for_safety():
                    self.logger.warning("Stopping execution due to safety concerns")
                    break
            
            # Generate final result
            final_result = self._generate_final_result(task, start_time)
            
            return final_result
            
        except Exception as e:
            self.logger.error(f"Task execution failed: {e}")
            return {
                'status': 'error',
                'message': str(e),
                'execution_time': time.time() - start_time,
                'agent_id': self.agent_id
            }
    
    def _initialize_conversation(self, task: str) -> None:
        """Initialize conversation with system prompt"""
        system_prompt = f"""
        You are an autonomous macOS agent with the following capabilities:
        
        Available Tools:
        {self._get_tool_documentation()}
        
        Your task is: {task}
        
        You should:
        1. Analyze the task and break it down into specific actions
        2. Use the available tools to complete the task
        3. Take screenshots when needed to understand the current state
        4. Interact with applications and the system as required
        5. Provide clear feedback about what you're doing and why
        
        When you want to use a tool, respond with a JSON object like:
        {{
            "action": "use_tool",
            "tool": "screenshot",
            "function": "take_screenshot",
            "parameters": {{}},
            "reasoning": "Why you're taking this action"
        }}
        
        When you think the task is complete, respond with:
        {{
            "action": "complete",
            "result": "Description of what was accomplished",
            "success": true/false
        }}
        
        Always explain your reasoning and be thorough in your approach.
        """
        
        self.conversation_history = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Please begin working on this task: {task}"}
        ]
    
    def _get_tool_documentation(self) -> str:
        """Get documentation for available tools"""
        docs = self.tool_manager.get_tool_documentation()
        doc_lines = []
        
        for tool_name, tool_info in docs.items():
            doc_lines.append(f"- {tool_name}: {tool_info['description']}")
            doc_lines.append(f"  Actions: {', '.join(tool_info['actions'])}")
            doc_lines.append(f"  Enabled: {tool_info['enabled']}")
        
        return "\n".join(doc_lines)
    
    def _get_next_action(self) -> Dict[str, Any]:
        """Get the next action from the LLM"""
        try:
            response = self.llm_provider.complete(self.conversation_history)
            
            if response.get('status') == 'error':
                return response
            
            content = response.get('content', '').strip()
            
            # Try to parse JSON response
            try:
                import json
                action_data = json.loads(content)
                return {
                    'status': 'success',
                    'action_data': action_data,
                    'raw_content': content
                }
            except json.JSONDecodeError:
                # If not JSON, treat as conversational response
                return {
                    'status': 'success',
                    'action_data': {
                        'action': 'think',
                        'content': content
                    },
                    'raw_content': content
                }
                
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }
    
    def _execute_action(self, action_response: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the action specified by the LLM"""
        try:
            action_data = action_response.get('action_data', {})
            action = action_data.get('action')
            
            if action == 'use_tool':
                return self._execute_tool_action(action_data)
            elif action == 'complete':
                return self._handle_completion(action_data)
            elif action == 'think':
                return self._handle_thinking(action_data)
            else:
                return {
                    'status': 'error',
                    'message': f'Unknown action: {action}'
                }
                
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }
    
    def _execute_tool_action(self, action_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a tool action"""
        try:
            tool_name = action_data.get('tool')
            function_name = action_data.get('function')
            parameters = action_data.get('parameters', {})
            reasoning = action_data.get('reasoning', 'No reasoning provided')
            
            if not tool_name or not function_name:
                return {
                    'status': 'error',
                    'message': 'Missing tool or function name'
                }
            
            self.logger.info(f"Executing {tool_name}.{function_name} - {reasoning}")
            
            # Execute the tool
            result = self.tool_manager.execute_tool(tool_name, function_name, **parameters)
            
            # Record tool usage
            self.tool_usage_history.append({
                'tool': tool_name,
                'function': function_name,
                'parameters': parameters,
                'reasoning': reasoning,
                'result': result,
                'timestamp': time.time()
            })
            
            return {
                'status': 'success',
                'action': 'tool_execution',
                'tool': tool_name,
                'function': function_name,
                'reasoning': reasoning,
                'result': result
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }
    
    def _handle_completion(self, action_data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle task completion"""
        return {
            'status': 'success',
            'action': 'complete',
            'result': action_data.get('result', 'Task completed'),
            'success': action_data.get('success', True),
            'is_complete': True
        }
    
    def _handle_thinking(self, action_data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle thinking/planning action"""
        return {
            'status': 'success',
            'action': 'think',
            'content': action_data.get('content', ''),
            'is_complete': False
        }
    
    def _is_task_complete(self, execution_result: Dict[str, Any]) -> bool:
        """Check if the task is complete"""
        return execution_result.get('is_complete', False)
    
    def _update_conversation_context(self, execution_result: Dict[str, Any]) -> None:
        """Update conversation context with execution results"""
        if execution_result.get('status') == 'success':
            action = execution_result.get('action')
            
            if action == 'tool_execution':
                # Add tool result to conversation
                tool_result = execution_result.get('result', {})
                context_message = f"Tool execution result: {tool_result}"
                
                self.conversation_history.append({
                    "role": "assistant",
                    "content": f"I executed {execution_result.get('tool')}.{execution_result.get('function')} - {execution_result.get('reasoning')}"
                })
                
                self.conversation_history.append({
                    "role": "user", 
                    "content": context_message
                })
                
            elif action == 'think':
                # Add thinking to conversation
                self.conversation_history.append({
                    "role": "assistant",
                    "content": execution_result.get('content', '')
                })
        
        else:
            # Add error to conversation
            self.conversation_history.append({
                "role": "user",
                "content": f"Error occurred: {execution_result.get('message')}"
            })
    
    def _should_stop_for_safety(self) -> bool:
        """Check if execution should stop for safety reasons"""
        # Basic safety checks
        if len(self.tool_usage_history) > 50:  # Too many tool calls
            return True
        
        # Check for restricted actions
        recent_tools = [t['tool'] for t in self.tool_usage_history[-5:]]
        if recent_tools.count('app_control') > 3:  # Too many app control actions
            return True
        
        return False
    
    def _generate_final_result(self, task: str, start_time: float) -> Dict[str, Any]:
        """Generate the final result for the task"""
        execution_time = time.time() - start_time
        
        # Count successful vs failed tool executions
        successful_tools = len([t for t in self.tool_usage_history if t['result'].get('status') == 'success'])
        failed_tools = len([t for t in self.tool_usage_history if t['result'].get('status') != 'success'])
        
        # Get the last few conversation entries for context
        recent_conversation = self.conversation_history[-5:] if len(self.conversation_history) > 5 else self.conversation_history
        
        # Determine overall success
        has_completion = any(msg.get('content', '').find('"action": "complete"') != -1 for msg in recent_conversation)
        overall_success = has_completion and successful_tools > failed_tools
        
        # Generate summary
        summary = f"Agent {self.agent_id} executed {len(self.tool_usage_history)} tool actions ({successful_tools} successful, {failed_tools} failed)"
        
        return {
            'status': 'success' if overall_success else 'partial',
            'agent_id': self.agent_id,
            'task': task,
            'summary': summary,
            'execution_time': execution_time,
            'tool_executions': len(self.tool_usage_history),
            'successful_tools': successful_tools,
            'failed_tools': failed_tools,
            'conversation_length': len(self.conversation_history),
            'tool_usage_history': self.tool_usage_history,
            'final_conversation': recent_conversation[-3:] if recent_conversation else []
        }
    
    def get_conversation_history(self) -> List[Dict[str, str]]:
        """Get the conversation history"""
        return self.conversation_history.copy()
    
    def get_tool_usage_history(self) -> List[Dict[str, Any]]:
        """Get the tool usage history"""
        return self.tool_usage_history.copy()