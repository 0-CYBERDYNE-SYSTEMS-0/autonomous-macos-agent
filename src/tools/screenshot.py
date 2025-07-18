import os
import time
from pathlib import Path
from typing import Dict, Any, Optional, Tuple
import pyautogui
import mss
from PIL import Image
from .base_tool import BaseTool

class ScreenshotTool(BaseTool):
    """Tool for taking screenshots of the macOS screen"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.save_screenshots = config.get('save_screenshots', True)
        self.screenshot_dir = Path(config.get('screenshot_dir', './screenshots'))
        self.screenshot_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize MSS for faster screenshots
        self.sct = mss.mss()
    
    def execute(self, action: str, **kwargs) -> Dict[str, Any]:
        """Execute screenshot action"""
        if not self.is_enabled():
            return {'status': 'disabled', 'message': 'Screenshot tool is disabled'}
        
        if not self.validate_action(action):
            return {'status': 'error', 'message': f'Invalid action: {action}'}
        
        try:
            if action == 'take_screenshot':
                return self._take_screenshot(**kwargs)
            elif action == 'take_region_screenshot':
                return self._take_region_screenshot(**kwargs)
            elif action == 'find_on_screen':
                return self._find_on_screen(**kwargs)
            elif action == 'get_screen_size':
                return self._get_screen_size()
            else:
                return {'status': 'error', 'message': f'Unknown action: {action}'}
                
        except Exception as e:
            return self.handle_error(e, action)
    
    def _take_screenshot(self, filename: Optional[str] = None, save: Optional[bool] = None) -> Dict[str, Any]:
        """Take a full screenshot"""
        try:
            # Use MSS for faster screenshot
            monitor = self.sct.monitors[0]  # All monitors
            screenshot = self.sct.grab(monitor)
            
            # Convert to PIL Image
            img = Image.frombytes("RGB", screenshot.size, screenshot.bgra, "raw", "BGRX")
            
            # Save if requested
            filepath = None
            if save is not False and (save is True or self.save_screenshots):
                if filename is None:
                    filename = f"screenshot_{int(time.time())}.png"
                filepath = self.screenshot_dir / filename
                img.save(filepath)
            
            result = {
                'status': 'success',
                'action': 'take_screenshot',
                'size': screenshot.size,
                'filepath': str(filepath) if filepath else None,
                'timestamp': time.time()
            }
            
            self.log_action('take_screenshot', result)
            return result
            
        except Exception as e:
            return self.handle_error(e, 'take_screenshot')
    
    def _take_region_screenshot(self, x: int, y: int, width: int, height: int, 
                               filename: Optional[str] = None, save: Optional[bool] = None) -> Dict[str, Any]:
        """Take a screenshot of a specific region"""
        try:
            # Use MSS for region screenshot
            monitor = {
                "top": y,
                "left": x,
                "width": width,
                "height": height
            }
            screenshot = self.sct.grab(monitor)
            
            # Convert to PIL Image
            img = Image.frombytes("RGB", screenshot.size, screenshot.bgra, "raw", "BGRX")
            
            # Save if requested
            filepath = None
            if save is not False and (save is True or self.save_screenshots):
                if filename is None:
                    filename = f"region_screenshot_{int(time.time())}.png"
                filepath = self.screenshot_dir / filename
                img.save(filepath)
            
            result = {
                'status': 'success',
                'action': 'take_region_screenshot',
                'region': {'x': x, 'y': y, 'width': width, 'height': height},
                'size': screenshot.size,
                'filepath': str(filepath) if filepath else None,
                'timestamp': time.time()
            }
            
            self.log_action('take_region_screenshot', result)
            return result
            
        except Exception as e:
            return self.handle_error(e, 'take_region_screenshot')
    
    def _find_on_screen(self, template_path: str, confidence: float = 0.8) -> Dict[str, Any]:
        """Find a template image on screen"""
        try:
            if not os.path.exists(template_path):
                return {'status': 'error', 'message': f'Template file not found: {template_path}'}
            
            # Use PyAutoGUI for image recognition
            location = pyautogui.locateOnScreen(template_path, confidence=confidence)
            
            if location:
                center = pyautogui.center(location)
                result = {
                    'status': 'success',
                    'action': 'find_on_screen',
                    'found': True,
                    'location': {
                        'x': location.left,
                        'y': location.top,
                        'width': location.width,
                        'height': location.height
                    },
                    'center': {'x': center.x, 'y': center.y},
                    'confidence': confidence
                }
            else:
                result = {
                    'status': 'success',
                    'action': 'find_on_screen',
                    'found': False,
                    'confidence': confidence
                }
            
            self.log_action('find_on_screen', result)
            return result
            
        except Exception as e:
            return self.handle_error(e, 'find_on_screen')
    
    def _get_screen_size(self) -> Dict[str, Any]:
        """Get screen dimensions"""
        try:
            size = pyautogui.size()
            result = {
                'status': 'success',
                'action': 'get_screen_size',
                'width': size.width,
                'height': size.height
            }
            
            self.log_action('get_screen_size', result)
            return result
            
        except Exception as e:
            return self.handle_error(e, 'get_screen_size')
    
    def get_capabilities(self) -> Dict[str, Any]:
        """Get tool capabilities"""
        return {
            'name': 'screenshot',
            'description': 'Take screenshots and find images on screen',
            'actions': [
                'take_screenshot',
                'take_region_screenshot',
                'find_on_screen',
                'get_screen_size'
            ],
            'supported_formats': ['png', 'jpg', 'jpeg'],
            'features': [
                'full_screen_capture',
                'region_capture',
                'image_recognition',
                'screen_dimensions'
            ]
        }