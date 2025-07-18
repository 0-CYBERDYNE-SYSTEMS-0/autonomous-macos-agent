import time
from typing import Dict, Any, List, Optional
import pyautogui
from pynput import keyboard
from pynput.keyboard import Key, Listener
from .base_tool import BaseTool

class KeyboardTool(BaseTool):
    """Tool for controlling keyboard input on macOS"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.type_delay = config.get('type_delay', 0.05)
        self.hotkey_delay = config.get('hotkey_delay', 0.1)
        self.keyboard_controller = keyboard.Controller()
        
        # Set PyAutoGUI typing settings
        pyautogui.PAUSE = self.type_delay
    
    def execute(self, action: str, **kwargs) -> Dict[str, Any]:
        """Execute keyboard action"""
        if not self.is_enabled():
            return {'status': 'disabled', 'message': 'Keyboard tool is disabled'}
        
        if not self.validate_action(action):
            return {'status': 'error', 'message': f'Invalid action: {action}'}
        
        try:
            if action == 'type':
                return self._type(**kwargs)
            elif action == 'press':
                return self._press(**kwargs)
            elif action == 'hotkey':
                return self._hotkey(**kwargs)
            elif action == 'hold':
                return self._hold(**kwargs)
            elif action == 'release':
                return self._release(**kwargs)
            else:
                return {'status': 'error', 'message': f'Unknown action: {action}'}
                
        except Exception as e:
            return self.handle_error(e, action)
    
    def _type(self, text: str, interval: Optional[float] = None) -> Dict[str, Any]:
        """Type text with optional interval between characters"""
        try:
            typing_interval = interval or self.type_delay
            
            pyautogui.typewrite(text, interval=typing_interval)
            
            result = {
                'status': 'success',
                'action': 'type',
                'text': text,
                'length': len(text),
                'interval': typing_interval,
                'timestamp': time.time()
            }
            
            self.log_action('type', result)
            return result
            
        except Exception as e:
            return self.handle_error(e, 'type')
    
    def _press(self, key: str, presses: int = 1, interval: Optional[float] = None) -> Dict[str, Any]:
        """Press a key or combination of keys"""
        try:
            press_interval = interval or self.hotkey_delay
            
            for _ in range(presses):
                pyautogui.press(key)
                if presses > 1:
                    time.sleep(press_interval)
            
            result = {
                'status': 'success',
                'action': 'press',
                'key': key,
                'presses': presses,
                'interval': press_interval,
                'timestamp': time.time()
            }
            
            self.log_action('press', result)
            return result
            
        except Exception as e:
            return self.handle_error(e, 'press')
    
    def _hotkey(self, keys: List[str], interval: Optional[float] = None) -> Dict[str, Any]:
        """Press a combination of keys (hotkey)"""
        try:
            hotkey_interval = interval or self.hotkey_delay
            
            if isinstance(keys, str):
                keys = [keys]
            
            # Use PyAutoGUI hotkey function for simultaneous key presses
            pyautogui.hotkey(*keys)
            
            time.sleep(hotkey_interval)
            
            result = {
                'status': 'success',
                'action': 'hotkey',
                'keys': keys,
                'interval': hotkey_interval,
                'timestamp': time.time()
            }
            
            self.log_action('hotkey', result)
            return result
            
        except Exception as e:
            return self.handle_error(e, 'hotkey')
    
    def _hold(self, key: str) -> Dict[str, Any]:
        """Hold down a key"""
        try:
            pyautogui.keyDown(key)
            
            result = {
                'status': 'success',
                'action': 'hold',
                'key': key,
                'timestamp': time.time()
            }
            
            self.log_action('hold', result)
            return result
            
        except Exception as e:
            return self.handle_error(e, 'hold')
    
    def _release(self, key: str) -> Dict[str, Any]:
        """Release a held key"""
        try:
            pyautogui.keyUp(key)
            
            result = {
                'status': 'success',
                'action': 'release',
                'key': key,
                'timestamp': time.time()
            }
            
            self.log_action('release', result)
            return result
            
        except Exception as e:
            return self.handle_error(e, 'release')
    
    def get_capabilities(self) -> Dict[str, Any]:
        """Get tool capabilities"""
        return {
            'name': 'keyboard',
            'description': 'Control keyboard input and key combinations',
            'actions': [
                'type',
                'press',
                'hotkey',
                'hold',
                'release'
            ],
            'special_keys': [
                'enter', 'return', 'tab', 'space', 'backspace', 'delete',
                'shift', 'ctrl', 'alt', 'cmd', 'command', 'option',
                'esc', 'escape', 'up', 'down', 'left', 'right',
                'home', 'end', 'pageup', 'pagedown', 'insert',
                'f1', 'f2', 'f3', 'f4', 'f5', 'f6', 'f7', 'f8',
                'f9', 'f10', 'f11', 'f12'
            ],
            'features': [
                'text_input',
                'key_combinations',
                'special_keys',
                'key_holding',
                'variable_typing_speed'
            ]
        }