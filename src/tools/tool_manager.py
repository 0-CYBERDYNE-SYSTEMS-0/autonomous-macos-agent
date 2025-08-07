import logging
from typing import Dict, Any, List, Optional
from ..config.models import Config
from .screenshot import ScreenshotTool
from .mouse import MouseTool
from .keyboard import KeyboardTool
from .app_control import AppControlTool
from .vision import VisionTool
from .web_research import WebResearchTool
from .todo_write import TodoWriteTool

class ToolManager:
    """Manages all available tools and their execution"""
    
    def __init__(self, config: Config):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.tools: Dict[str, Any] = {}
        self._initialize_tools()
    
    def _initialize_tools(self):
        """Initialize all available tools"""
        tool_configs = {
            'screenshot': self.config.tools.screenshot.dict(),
            'mouse': self.config.tools.mouse.dict(),
            'keyboard': self.config.tools.keyboard.dict(),
            'app_control': self.config.tools.app_control.dict(),
            'vision': self.config.tools.vision.dict(),
            'web_research': getattr(self.config.tools, 'web_research', {'enabled': True}).dict() if hasattr(getattr(self.config.tools, 'web_research', {}), 'dict') else {'enabled': True},
            'todo_write': {'enabled': True}  # Always enable TodoWrite for task management
        }
        
        # Initialize tools
        try:
            if tool_configs['screenshot']['enabled']:
                self.tools['screenshot'] = ScreenshotTool(tool_configs['screenshot'])
                self.logger.info("Screenshot tool initialized")
        except Exception as e:
            self.logger.error(f"Failed to initialize screenshot tool: {e}")
        
        try:
            if tool_configs['mouse']['enabled']:
                self.tools['mouse'] = MouseTool(tool_configs['mouse'])
                self.logger.info("Mouse tool initialized")
        except Exception as e:
            self.logger.error(f"Failed to initialize mouse tool: {e}")
        
        try:
            if tool_configs['keyboard']['enabled']:
                self.tools['keyboard'] = KeyboardTool(tool_configs['keyboard'])
                self.logger.info("Keyboard tool initialized")
        except Exception as e:
            self.logger.error(f"Failed to initialize keyboard tool: {e}")
        
        try:
            if tool_configs['app_control']['enabled']:
                self.tools['app_control'] = AppControlTool(tool_configs['app_control'])
                self.logger.info("App control tool initialized")
        except Exception as e:
            self.logger.error(f"Failed to initialize app control tool: {e}")
        
        # Vision tool
        try:
            if tool_configs['vision']['enabled']:
                self.tools['vision'] = VisionTool(tool_configs['vision'])
                self.logger.info("Vision tool initialized")
        except Exception as e:
            self.logger.error(f"Failed to initialize vision tool: {e}")
        
        try:
            if tool_configs['web_research']['enabled']:
                self.tools['web_research'] = WebResearchTool(tool_configs['web_research'])
                self.logger.info("Web research tool initialized")
        except Exception as e:
            self.logger.error(f"Failed to initialize web research tool: {e}")
        
        # TodoWrite tool (always enabled for task management)
        try:
            if tool_configs['todo_write']['enabled']:
                self.tools['todo_write'] = TodoWriteTool(tool_configs['todo_write'])
                self.logger.info("TodoWrite tool initialized")
        except Exception as e:
            self.logger.error(f"Failed to initialize TodoWrite tool: {e}")
        
        self.logger.info(f"Tool manager initialized with {len(self.tools)} tools")
    
    def execute_tool(self, tool_name: str, action: str, **kwargs) -> Dict[str, Any]:
        """Execute a tool action"""
        if tool_name not in self.tools:
            return {
                'status': 'error',
                'message': f'Tool {tool_name} not available',
                'available_tools': list(self.tools.keys())
            }
        
        tool = self.tools[tool_name]
        
        if not tool.is_enabled():
            return {
                'status': 'disabled',
                'message': f'Tool {tool_name} is disabled'
            }
        
        try:
            result = tool.execute(action, **kwargs)
            result['tool'] = tool_name
            return result
        except Exception as e:
            self.logger.error(f"Error executing {tool_name}.{action}: {e}")
            return {
                'status': 'error',
                'message': f'Error executing {tool_name}.{action}: {str(e)}',
                'tool': tool_name,
                'action': action
            }
    
    def get_available_tools(self) -> List[str]:
        """Get list of available tools"""
        return list(self.tools.keys())
    
    def get_tool_capabilities(self, tool_name: Optional[str] = None) -> Dict[str, Any]:
        """Get capabilities of a specific tool or all tools"""
        if tool_name:
            if tool_name not in self.tools:
                return {'error': f'Tool {tool_name} not found'}
            return self.tools[tool_name].get_capabilities()
        
        # Return all tool capabilities
        capabilities = {}
        for name, tool in self.tools.items():
            capabilities[name] = tool.get_capabilities()
        
        return capabilities
    
    def health_check(self) -> Dict[str, Any]:
        """Perform health check on all tools"""
        results = {}
        
        for tool_name, tool in self.tools.items():
            try:
                # Basic health check - check if tool is enabled and responsive
                if tool.is_enabled():
                    # Try to get capabilities as a basic health check
                    capabilities = tool.get_capabilities()
                    results[tool_name] = {
                        'status': 'healthy',
                        'enabled': True,
                        'actions': len(capabilities.get('actions', []))
                    }
                else:
                    results[tool_name] = {
                        'status': 'disabled',
                        'enabled': False
                    }
            except Exception as e:
                results[tool_name] = {
                    'status': 'error',
                    'enabled': tool.is_enabled(),
                    'error': str(e)
                }
        
        return results
    
    def get_tool_actions(self, tool_name: str) -> List[str]:
        """Get available actions for a specific tool"""
        if tool_name not in self.tools:
            return []
        
        capabilities = self.tools[tool_name].get_capabilities()
        return capabilities.get('actions', [])
    
    def validate_tool_action(self, tool_name: str, action: str) -> bool:
        """Validate if a tool action is available"""
        if tool_name not in self.tools:
            return False
        
        return self.tools[tool_name].validate_action(action)
    
    def get_tool_documentation(self) -> Dict[str, Any]:
        """Get documentation for all tools"""
        docs = {}
        
        for tool_name, tool in self.tools.items():
            capabilities = tool.get_capabilities()
            docs[tool_name] = {
                'name': capabilities.get('name', tool_name),
                'description': capabilities.get('description', 'No description available'),
                'actions': capabilities.get('actions', []),
                'features': capabilities.get('features', []),
                'enabled': tool.is_enabled()
            }
        
        return docs
    
    def execute_tool_sequence(self, sequence: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Execute a sequence of tool actions"""
        results = []
        
        for step in sequence:
            tool_name = step.get('tool')
            action = step.get('action')
            kwargs = step.get('kwargs', {})
            
            if not tool_name or not action:
                results.append({
                    'status': 'error',
                    'message': 'Missing tool or action in sequence step',
                    'step': step
                })
                continue
            
            result = self.execute_tool(tool_name, action, **kwargs)
            results.append(result)
            
            # If a step fails and it's marked as critical, stop execution
            if result.get('status') == 'error' and step.get('critical', False):
                self.logger.error(f"Critical step failed: {tool_name}.{action}")
                break
        
        return results