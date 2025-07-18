import time
from typing import Dict, Any, Optional, Tuple
import pyautogui
from pynput import mouse
from pynput.mouse import Button, Listener
from .base_tool import BaseTool

class MouseTool(BaseTool):
    """Tool for controlling mouse input on macOS"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.click_delay = config.get('click_delay', 0.1)
        self.drag_delay = config.get('drag_delay', 0.1)
        self.mouse_controller = mouse.Controller()
        
        # Set PyAutoGUI settings
        pyautogui.MINIMUM_DURATION = 0.1
        pyautogui.PAUSE = 0.05
    
    def execute(self, action: str, **kwargs) -> Dict[str, Any]:
        """Execute mouse action"""
        if not self.is_enabled():
            return {'status': 'disabled', 'message': 'Mouse tool is disabled'}
        
        if not self.validate_action(action):
            return {'status': 'error', 'message': f'Invalid action: {action}'}
        
        try:
            if action == 'click':
                return self._click(**kwargs)
            elif action == 'double_click':
                return self._double_click(**kwargs)
            elif action == 'right_click':
                return self._right_click(**kwargs)
            elif action == 'move':
                return self._move(**kwargs)
            elif action == 'drag':
                return self._drag(**kwargs)
            elif action == 'scroll':
                return self._scroll(**kwargs)
            elif action == 'get_position':
                return self._get_position()
            else:
                return {'status': 'error', 'message': f'Unknown action: {action}'}
                
        except Exception as e:
            return self.handle_error(e, action)
    
    def _click(self, x: Optional[int] = None, y: Optional[int] = None, 
               button: str = 'left', duration: Optional[float] = None) -> Dict[str, Any]:
        """Click at specified coordinates or current position"""
        try:
            if x is not None and y is not None:
                pyautogui.click(x, y, button=button, duration=duration)
                position = (x, y)
            else:
                pyautogui.click(button=button, duration=duration)
                position = pyautogui.position()
            
            time.sleep(self.click_delay)
            
            result = {
                'status': 'success',
                'action': 'click',
                'position': {'x': position[0], 'y': position[1]},
                'button': button,
                'timestamp': time.time()
            }
            
            self.log_action('click', result)
            return result
            
        except Exception as e:
            return self.handle_error(e, 'click')
    
    def _double_click(self, x: Optional[int] = None, y: Optional[int] = None) -> Dict[str, Any]:
        """Double-click at specified coordinates or current position"""
        try:
            if x is not None and y is not None:
                pyautogui.doubleClick(x, y)
                position = (x, y)
            else:
                pyautogui.doubleClick()
                position = pyautogui.position()
            
            time.sleep(self.click_delay)
            
            result = {
                'status': 'success',
                'action': 'double_click',
                'position': {'x': position[0], 'y': position[1]},
                'timestamp': time.time()
            }
            
            self.log_action('double_click', result)
            return result
            
        except Exception as e:
            return self.handle_error(e, 'double_click')
    
    def _right_click(self, x: Optional[int] = None, y: Optional[int] = None) -> Dict[str, Any]:
        """Right-click at specified coordinates or current position"""
        try:
            if x is not None and y is not None:
                pyautogui.rightClick(x, y)
                position = (x, y)
            else:
                pyautogui.rightClick()
                position = pyautogui.position()
            
            time.sleep(self.click_delay)
            
            result = {
                'status': 'success',
                'action': 'right_click',
                'position': {'x': position[0], 'y': position[1]},
                'timestamp': time.time()
            }
            
            self.log_action('right_click', result)
            return result
            
        except Exception as e:
            return self.handle_error(e, 'right_click')
    
    def _move(self, x: int, y: int, duration: Optional[float] = None) -> Dict[str, Any]:
        """Move mouse to specified coordinates"""
        try:
            pyautogui.moveTo(x, y, duration=duration)
            
            result = {
                'status': 'success',
                'action': 'move',
                'position': {'x': x, 'y': y},
                'duration': duration,
                'timestamp': time.time()
            }
            
            self.log_action('move', result)
            return result
            
        except Exception as e:
            return self.handle_error(e, 'move')
    
    def _drag(self, from_x: int, from_y: int, to_x: int, to_y: int, 
              duration: Optional[float] = None, button: str = 'left') -> Dict[str, Any]:
        """Drag from one point to another"""
        try:
            pyautogui.drag(to_x - from_x, to_y - from_y, duration=duration, button=button)
            
            time.sleep(self.drag_delay)
            
            result = {
                'status': 'success',
                'action': 'drag',
                'from': {'x': from_x, 'y': from_y},
                'to': {'x': to_x, 'y': to_y},
                'duration': duration,
                'button': button,
                'timestamp': time.time()
            }
            
            self.log_action('drag', result)
            return result
            
        except Exception as e:
            return self.handle_error(e, 'drag')
    
    def _scroll(self, x: int, y: int, clicks: int, direction: str = 'up') -> Dict[str, Any]:
        """Scroll at specified coordinates"""
        try:
            # Move to position first
            pyautogui.moveTo(x, y)
            
            # Convert direction to scroll amount
            scroll_amount = clicks if direction == 'up' else -clicks
            
            pyautogui.scroll(scroll_amount)
            
            result = {
                'status': 'success',
                'action': 'scroll',
                'position': {'x': x, 'y': y},
                'clicks': clicks,
                'direction': direction,
                'timestamp': time.time()
            }
            
            self.log_action('scroll', result)
            return result
            
        except Exception as e:
            return self.handle_error(e, 'scroll')
    
    def _get_position(self) -> Dict[str, Any]:
        """Get current mouse position"""
        try:
            position = pyautogui.position()
            
            result = {
                'status': 'success',
                'action': 'get_position',
                'position': {'x': position.x, 'y': position.y},
                'timestamp': time.time()
            }
            
            self.log_action('get_position', result)
            return result
            
        except Exception as e:
            return self.handle_error(e, 'get_position')
    
    def get_capabilities(self) -> Dict[str, Any]:
        """Get tool capabilities"""
        return {
            'name': 'mouse',
            'description': 'Control mouse input and movement',
            'actions': [
                'click',
                'double_click',
                'right_click',
                'move',
                'drag',
                'scroll',
                'get_position'
            ],
            'buttons': ['left', 'right', 'middle'],
            'features': [
                'precise_positioning',
                'drag_and_drop',
                'scrolling',
                'multi_button_support'
            ]
        }