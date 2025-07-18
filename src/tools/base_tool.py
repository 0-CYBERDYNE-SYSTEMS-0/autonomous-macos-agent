from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
import logging

class BaseTool(ABC):
    """Base class for all tools"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger(self.__class__.__name__)
        self.enabled = config.get('enabled', True)
    
    @abstractmethod
    def execute(self, action: str, **kwargs) -> Dict[str, Any]:
        """Execute a tool action"""
        pass
    
    @abstractmethod
    def get_capabilities(self) -> Dict[str, Any]:
        """Get tool capabilities"""
        pass
    
    def is_enabled(self) -> bool:
        """Check if tool is enabled"""
        return self.enabled
    
    def validate_action(self, action: str) -> bool:
        """Validate if action is supported"""
        capabilities = self.get_capabilities()
        return action in capabilities.get('actions', [])
    
    def log_action(self, action: str, result: Dict[str, Any]) -> None:
        """Log tool action"""
        self.logger.info(f"Action '{action}' executed with result: {result.get('status', 'unknown')}")
    
    def handle_error(self, error: Exception, action: str) -> Dict[str, Any]:
        """Handle errors in tool execution"""
        error_msg = f"Tool error in action '{action}': {str(error)}"
        self.logger.error(error_msg)
        return {
            'status': 'error',
            'message': error_msg,
            'action': action
        }