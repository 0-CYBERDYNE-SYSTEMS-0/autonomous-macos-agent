import time
import subprocess
from typing import Dict, Any, List, Optional
import psutil
from .base_tool import BaseTool

try:
    from AppKit import NSWorkspace, NSRunningApplication, NSApplication
    from Foundation import NSBundle
    HAS_PYOBJC = True
except ImportError:
    HAS_PYOBJC = False

class AppControlTool(BaseTool):
    """Tool for controlling applications on macOS"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.wait_for_apps = config.get('wait_for_apps', True)
        self.app_timeout = config.get('app_timeout', 10)
        
        if HAS_PYOBJC:
            self.workspace = NSWorkspace.sharedWorkspace()
        else:
            self.workspace = None
            self.logger.warning("PyObjC not available, using fallback methods")
    
    def execute(self, action: str, **kwargs) -> Dict[str, Any]:
        """Execute app control action"""
        if not self.is_enabled():
            return {'status': 'disabled', 'message': 'App control tool is disabled'}
        
        if not self.validate_action(action):
            return {'status': 'error', 'message': f'Invalid action: {action}'}
        
        try:
            if action == 'launch':
                return self._launch_app(**kwargs)
            elif action == 'quit':
                return self._quit_app(**kwargs)
            elif action == 'activate':
                return self._activate_app(**kwargs)
            elif action == 'hide':
                return self._hide_app(**kwargs)
            elif action == 'list_running':
                return self._list_running_apps()
            elif action == 'get_active':
                return self._get_active_app()
            elif action == 'wait_for_app':
                return self._wait_for_app(**kwargs)
            else:
                return {'status': 'error', 'message': f'Unknown action: {action}'}
                
        except Exception as e:
            return self.handle_error(e, action)
    
    def _launch_app(self, app_name: str, wait: Optional[bool] = None) -> Dict[str, Any]:
        """Launch an application"""
        try:
            should_wait = wait if wait is not None else self.wait_for_apps
            
            if HAS_PYOBJC:
                # Try to launch using NSWorkspace
                success = self.workspace.launchApplication_(app_name)
                if not success:
                    # Try alternative method
                    success = self._launch_app_fallback(app_name)
            else:
                success = self._launch_app_fallback(app_name)
            
            if success:
                result = {
                    'status': 'success',
                    'action': 'launch',
                    'app_name': app_name,
                    'timestamp': time.time()
                }
                
                # Wait for app to fully launch if requested
                if should_wait:
                    wait_result = self._wait_for_app(app_name, timeout=self.app_timeout)
                    result['wait_result'] = wait_result
                
                self.log_action('launch', result)
                return result
            else:
                return {'status': 'error', 'message': f'Failed to launch {app_name}'}
                
        except Exception as e:
            return self.handle_error(e, 'launch')
    
    def _launch_app_fallback(self, app_name: str) -> bool:
        """Launch app using command line"""
        try:
            # Try different launch methods
            launch_commands = [
                ['open', '-a', app_name],
                ['open', f'/Applications/{app_name}.app'],
                ['open', f'/System/Applications/{app_name}.app']
            ]
            
            for cmd in launch_commands:
                try:
                    subprocess.run(cmd, check=True, capture_output=True)
                    return True
                except subprocess.CalledProcessError:
                    continue
            
            return False
            
        except Exception:
            return False
    
    def _quit_app(self, app_name: str, force: bool = False) -> Dict[str, Any]:
        """Quit an application"""
        try:
            if HAS_PYOBJC:
                # Find the running application
                running_apps = self.workspace.runningApplications()
                target_app = None
                
                for app in running_apps:
                    if app.localizedName() == app_name or app.bundleIdentifier() == app_name:
                        target_app = app
                        break
                
                if target_app:
                    if force:
                        success = target_app.forceTerminate()
                    else:
                        success = target_app.terminate()
                    
                    if success:
                        result = {
                            'status': 'success',
                            'action': 'quit',
                            'app_name': app_name,
                            'force': force,
                            'timestamp': time.time()
                        }
                        self.log_action('quit', result)
                        return result
                
            # Fallback to command line
            return self._quit_app_fallback(app_name, force)
            
        except Exception as e:
            return self.handle_error(e, 'quit')
    
    def _quit_app_fallback(self, app_name: str, force: bool = False) -> Dict[str, Any]:
        """Quit app using command line"""
        try:
            if force:
                cmd = ['pkill', '-f', app_name]
            else:
                cmd = ['osascript', '-e', f'tell application "{app_name}" to quit']
            
            subprocess.run(cmd, check=True, capture_output=True)
            
            result = {
                'status': 'success',
                'action': 'quit',
                'app_name': app_name,
                'force': force,
                'method': 'fallback',
                'timestamp': time.time()
            }
            
            self.log_action('quit', result)
            return result
            
        except subprocess.CalledProcessError as e:
            return {'status': 'error', 'message': f'Failed to quit {app_name}: {e}'}
    
    def _activate_app(self, app_name: str) -> Dict[str, Any]:
        """Activate (bring to front) an application"""
        try:
            if HAS_PYOBJC:
                # Find and activate the app
                running_apps = self.workspace.runningApplications()
                
                for app in running_apps:
                    if app.localizedName() == app_name or app.bundleIdentifier() == app_name:
                        success = app.activateWithOptions_(0)  # NSApplicationActivateAllWindows
                        
                        if success:
                            result = {
                                'status': 'success',
                                'action': 'activate',
                                'app_name': app_name,
                                'timestamp': time.time()
                            }
                            self.log_action('activate', result)
                            return result
                
                return {'status': 'error', 'message': f'App {app_name} not found or not running'}
            
            else:
                # Fallback using AppleScript
                cmd = ['osascript', '-e', f'tell application "{app_name}" to activate']
                subprocess.run(cmd, check=True, capture_output=True)
                
                result = {
                    'status': 'success',
                    'action': 'activate',
                    'app_name': app_name,
                    'method': 'fallback',
                    'timestamp': time.time()
                }
                
                self.log_action('activate', result)
                return result
                
        except Exception as e:
            return self.handle_error(e, 'activate')
    
    def _hide_app(self, app_name: str) -> Dict[str, Any]:
        """Hide an application"""
        try:
            if HAS_PYOBJC:
                running_apps = self.workspace.runningApplications()
                
                for app in running_apps:
                    if app.localizedName() == app_name or app.bundleIdentifier() == app_name:
                        app.hide()
                        
                        result = {
                            'status': 'success',
                            'action': 'hide',
                            'app_name': app_name,
                            'timestamp': time.time()
                        }
                        self.log_action('hide', result)
                        return result
                
                return {'status': 'error', 'message': f'App {app_name} not found or not running'}
            
            else:
                # Fallback using AppleScript
                cmd = ['osascript', '-e', f'tell application "System Events" to set visible of process "{app_name}" to false']
                subprocess.run(cmd, check=True, capture_output=True)
                
                result = {
                    'status': 'success',
                    'action': 'hide',
                    'app_name': app_name,
                    'method': 'fallback',
                    'timestamp': time.time()
                }
                
                self.log_action('hide', result)
                return result
                
        except Exception as e:
            return self.handle_error(e, 'hide')
    
    def _list_running_apps(self) -> Dict[str, Any]:
        """List all running applications"""
        try:
            apps = []
            
            if HAS_PYOBJC:
                running_apps = self.workspace.runningApplications()
                
                for app in running_apps:
                    app_info = {
                        'name': app.localizedName(),
                        'bundle_id': app.bundleIdentifier(),
                        'pid': app.processIdentifier(),
                        'is_active': app.isActive(),
                        'is_hidden': app.isHidden()
                    }
                    apps.append(app_info)
            
            else:
                # Fallback using psutil
                for proc in psutil.process_iter(['pid', 'name']):
                    try:
                        app_info = {
                            'name': proc.info['name'],
                            'pid': proc.info['pid'],
                            'bundle_id': None,
                            'is_active': None,
                            'is_hidden': None
                        }
                        apps.append(app_info)
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        continue
            
            result = {
                'status': 'success',
                'action': 'list_running',
                'apps': apps,
                'count': len(apps),
                'timestamp': time.time()
            }
            
            self.log_action('list_running', result)
            return result
            
        except Exception as e:
            return self.handle_error(e, 'list_running')
    
    def _get_active_app(self) -> Dict[str, Any]:
        """Get the currently active application"""
        try:
            if HAS_PYOBJC:
                active_app = self.workspace.activeApplication()
                
                if active_app:
                    result = {
                        'status': 'success',
                        'action': 'get_active',
                        'app': {
                            'name': active_app.get('NSApplicationName', 'Unknown'),
                            'bundle_id': active_app.get('NSApplicationBundleIdentifier', 'Unknown'),
                            'pid': active_app.get('NSApplicationProcessIdentifier', 0)
                        },
                        'timestamp': time.time()
                    }
                else:
                    result = {
                        'status': 'success',
                        'action': 'get_active',
                        'app': None,
                        'timestamp': time.time()
                    }
            
            else:
                # Fallback method
                result = {
                    'status': 'success',
                    'action': 'get_active',
                    'app': None,
                    'message': 'Active app detection not available without PyObjC',
                    'timestamp': time.time()
                }
            
            self.log_action('get_active', result)
            return result
            
        except Exception as e:
            return self.handle_error(e, 'get_active')
    
    def _wait_for_app(self, app_name: str, timeout: int = 10) -> Dict[str, Any]:
        """Wait for an application to be running"""
        try:
            start_time = time.time()
            
            while time.time() - start_time < timeout:
                if HAS_PYOBJC:
                    running_apps = self.workspace.runningApplications()
                    
                    for app in running_apps:
                        if app.localizedName() == app_name or app.bundleIdentifier() == app_name:
                            result = {
                                'status': 'success',
                                'action': 'wait_for_app',
                                'app_name': app_name,
                                'wait_time': time.time() - start_time,
                                'found': True,
                                'timestamp': time.time()
                            }
                            self.log_action('wait_for_app', result)
                            return result
                
                else:
                    # Fallback using psutil
                    for proc in psutil.process_iter(['name']):
                        if proc.info['name'] == app_name or app_name in proc.info['name']:
                            result = {
                                'status': 'success',
                                'action': 'wait_for_app',
                                'app_name': app_name,
                                'wait_time': time.time() - start_time,
                                'found': True,
                                'method': 'fallback',
                                'timestamp': time.time()
                            }
                            self.log_action('wait_for_app', result)
                            return result
                
                time.sleep(0.5)
            
            # Timeout reached
            result = {
                'status': 'timeout',
                'action': 'wait_for_app',
                'app_name': app_name,
                'wait_time': timeout,
                'found': False,
                'timestamp': time.time()
            }
            
            self.log_action('wait_for_app', result)
            return result
            
        except Exception as e:
            return self.handle_error(e, 'wait_for_app')
    
    def get_capabilities(self) -> Dict[str, Any]:
        """Get tool capabilities"""
        return {
            'name': 'app_control',
            'description': 'Control and manage macOS applications',
            'actions': [
                'launch',
                'quit',
                'activate',
                'hide',
                'list_running',
                'get_active',
                'wait_for_app'
            ],
            'features': [
                'launch_applications',
                'quit_applications',
                'activate_applications',
                'hide_applications',
                'list_running_apps',
                'get_active_app',
                'wait_for_launch',
                'force_quit'
            ],
            'requires_pyobjc': True,
            'has_pyobjc': HAS_PYOBJC
        }