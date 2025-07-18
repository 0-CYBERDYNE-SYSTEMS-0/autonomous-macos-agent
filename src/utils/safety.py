import time
import logging
from typing import Dict, List, Any, Optional
from ..config.models import SafetyConfig

class SafetyChecker:
    """Safety checker for autonomous agent operations"""
    
    def __init__(self, config: SafetyConfig):
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Track daily usage
        self.daily_tasks = 0
        self.daily_reset_time = time.time()
        
        # Track current session
        self.session_start_time = time.time()
        self.current_task_start_time: Optional[float] = None
        
        # Restricted patterns
        self.restricted_patterns = [
            'rm -rf',
            'sudo rm',
            'format',
            'delete all',
            'factory reset',
            'system preferences',
            'privacy settings'
        ]
    
    def check_task_safety(self, task: str) -> Dict[str, Any]:
        """Check if a task is safe to execute"""
        try:
            # Check for restricted patterns
            task_lower = task.lower()
            for pattern in self.restricted_patterns:
                if pattern in task_lower:
                    return {
                        'safe': False,
                        'reason': f'Task contains restricted pattern: {pattern}',
                        'severity': 'high'
                    }
            
            # Check for restricted actions
            for action in self.config.restricted_actions:
                if action.lower() in task_lower:
                    return {
                        'safe': False,
                        'reason': f'Task contains restricted action: {action}',
                        'severity': 'medium'
                    }
            
            # Check daily task limit
            if self._should_reset_daily_counter():
                self._reset_daily_counter()
            
            if self.daily_tasks >= self.config.max_daily_tasks:
                return {
                    'safe': False,
                    'reason': f'Daily task limit reached: {self.config.max_daily_tasks}',
                    'severity': 'low'
                }
            
            return {
                'safe': True,
                'reason': 'Task passed safety checks',
                'severity': 'none'
            }
            
        except Exception as e:
            self.logger.error(f"Safety check failed: {e}")
            return {
                'safe': False,
                'reason': f'Safety check error: {e}',
                'severity': 'high'
            }
    
    def check_tool_safety(self, tool_name: str, action: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Check if a tool action is safe"""
        try:
            # Check for restricted apps
            if tool_name == 'app_control':
                app_name = parameters.get('app_name', '')
                if app_name.lower() in [app.lower() for app in self.config.restricted_apps]:
                    return {
                        'safe': False,
                        'reason': f'App {app_name} is restricted',
                        'severity': 'high'
                    }
            
            # Check for dangerous file operations
            if tool_name == 'keyboard' and action == 'type':
                text = parameters.get('text', '')
                if any(pattern in text.lower() for pattern in self.restricted_patterns):
                    return {
                        'safe': False,
                        'reason': 'Keyboard input contains restricted pattern',
                        'severity': 'high'
                    }
            
            return {
                'safe': True,
                'reason': 'Tool action passed safety checks',
                'severity': 'none'
            }
            
        except Exception as e:
            self.logger.error(f"Tool safety check failed: {e}")
            return {
                'safe': False,
                'reason': f'Tool safety check error: {e}',
                'severity': 'high'
            }
    
    def start_task(self) -> bool:
        """Start tracking a new task"""
        self.current_task_start_time = time.time()
        self.daily_tasks += 1
        return True
    
    def check_task_timeout(self) -> bool:
        """Check if current task has exceeded timeout"""
        if self.current_task_start_time is None:
            return False
        
        elapsed = time.time() - self.current_task_start_time
        return elapsed > self.config.max_task_duration
    
    def end_task(self) -> None:
        """End current task tracking"""
        self.current_task_start_time = None
    
    def _should_reset_daily_counter(self) -> bool:
        """Check if daily counter should be reset"""
        return time.time() - self.daily_reset_time > 86400  # 24 hours
    
    def _reset_daily_counter(self) -> None:
        """Reset daily task counter"""
        self.daily_tasks = 0
        self.daily_reset_time = time.time()
    
    def get_safety_status(self) -> Dict[str, Any]:
        """Get current safety status"""
        return {
            'daily_tasks': self.daily_tasks,
            'daily_limit': self.config.max_daily_tasks,
            'task_timeout': self.config.max_task_duration,
            'current_task_running': self.current_task_start_time is not None,
            'restricted_apps': self.config.restricted_apps,
            'restricted_actions': self.config.restricted_actions
        }
    
    def require_confirmation(self, task: str) -> bool:
        """Check if task requires user confirmation"""
        if not self.config.require_confirmation:
            return False
        
        # Check for high-risk operations
        high_risk_patterns = [
            'delete',
            'remove',
            'quit',
            'install',
            'uninstall',
            'modify system',
            'change settings'
        ]
        
        task_lower = task.lower()
        return any(pattern in task_lower for pattern in high_risk_patterns)