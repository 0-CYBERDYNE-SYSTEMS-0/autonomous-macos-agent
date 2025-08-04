import time
import logging
import psutil
import subprocess
from typing import Dict, List, Any, Optional
from datetime import datetime
from pathlib import Path
import json
from ..config.models import Config
from ..tools.tool_manager import ToolManager

try:
    from AppKit import NSWorkspace
    HAS_PYOBJC = True
except ImportError:
    HAS_PYOBJC = False

class EnvironmentalAssessment:
    """
    Assesses the current environment and context for the autonomous agent.
    This system provides situational awareness and environmental understanding.
    """
    
    def __init__(self, config: Config):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.tool_manager = ToolManager(config)
        
        # Cache for environment data
        self.environment_cache = {}
        self.cache_timeout = 30  # seconds
        self.last_assessment_time = None
        
        # Initialize workspace if available
        if HAS_PYOBJC:
            self.workspace = NSWorkspace.sharedWorkspace()
        else:
            self.workspace = None
            
        self.logger.info("Environmental assessment system initialized")
    
    def assess(self, force_refresh: bool = False) -> Dict[str, Any]:
        """
        Perform a comprehensive environmental assessment.
        Returns current state of the system and environment.
        """
        current_time = time.time()
        
        # Check if we can use cached data
        if (not force_refresh and 
            self.last_assessment_time and 
            current_time - self.last_assessment_time < self.cache_timeout):
            return self.environment_cache
        
        try:
            assessment = {}
            
            # System information
            assessment['system'] = self._assess_system()
            
            # Display information
            assessment['display'] = self._assess_display()
            
            # Applications
            assessment['applications'] = self._assess_applications()
            
            # Network connectivity
            assessment['network'] = self._assess_network()
            
            # File system
            assessment['filesystem'] = self._assess_filesystem()
            
            # User activity
            assessment['user_activity'] = self._assess_user_activity()
            
            # Time and context
            assessment['temporal'] = self._assess_temporal_context()
            
            # System performance
            assessment['performance'] = self._assess_performance()
            
            # Security context
            assessment['security'] = self._assess_security_context()
            
            # Generate summary
            assessment['summary'] = self._generate_assessment_summary(assessment)
            
            # Update cache
            assessment['assessed_at'] = datetime.now().isoformat()
            self.environment_cache = assessment
            self.last_assessment_time = current_time
            
            return assessment
            
        except Exception as e:
            self.logger.error(f"Environmental assessment failed: {e}")
            return {
                'error': str(e),
                'assessed_at': datetime.now().isoformat()
            }
    
    def _assess_system(self) -> Dict[str, Any]:
        """Assess basic system information"""
        try:
            system_info = {
                'platform': 'macOS',
                'architecture': subprocess.check_output(['uname', '-m']).decode().strip(),
                'hostname': subprocess.check_output(['hostname']).decode().strip(),
                'uptime': self._get_system_uptime(),
                'load_average': list(psutil.getloadavg()),
                'cpu_count': psutil.cpu_count(),
                'memory_total': psutil.virtual_memory().total,
                'memory_available': psutil.virtual_memory().available,
                'disk_usage': self._get_disk_usage()
            }
            
            # macOS version
            try:
                version_info = subprocess.check_output(['sw_vers']).decode().strip()
                system_info['macos_version'] = version_info
            except subprocess.CalledProcessError:
                system_info['macos_version'] = 'Unknown'
            
            return system_info
            
        except Exception as e:
            self.logger.error(f"Failed to assess system: {e}")
            return {'error': str(e)}
    
    def _assess_display(self) -> Dict[str, Any]:
        """Assess display and screen information"""
        try:
            display_info = {}
            
            # Try to get screen information using tool manager
            screen_result = self.tool_manager.execute_tool('screenshot', 'get_screen_size')
            
            if screen_result.get('status') == 'success':
                display_info['screen_size'] = {
                    'width': screen_result.get('width'),
                    'height': screen_result.get('height')
                }
            
            # Get display information using system commands
            try:
                display_info['displays'] = self._get_display_info()
            except Exception as e:
                self.logger.debug(f"Could not get display info: {e}")
            
            return display_info
            
        except Exception as e:
            self.logger.error(f"Failed to assess display: {e}")
            return {'error': str(e)}
    
    def _assess_applications(self) -> Dict[str, Any]:
        """Assess running applications and windows"""
        try:
            app_info = {}
            
            # Get running applications
            apps_result = self.tool_manager.execute_tool('app_control', 'list_running')
            
            if apps_result.get('status') == 'success':
                apps = apps_result.get('apps', [])
                app_info['running_apps'] = len(apps)
                app_info['app_names'] = [app.get('name') for app in apps[:10]]  # Top 10
            
            # Get active application
            active_result = self.tool_manager.execute_tool('app_control', 'get_active')
            
            if active_result.get('status') == 'success':
                active_app = active_result.get('app')
                if active_app:
                    app_info['active_app'] = active_app.get('name', 'Unknown')
            
            return app_info
            
        except Exception as e:
            self.logger.error(f"Failed to assess applications: {e}")
            return {'error': str(e)}
    
    def _assess_network(self) -> Dict[str, Any]:
        """Assess network connectivity"""
        try:
            network_info = {}
            
            # Check internet connectivity
            network_info['internet_connected'] = self._check_internet_connectivity()
            
            # Network interfaces
            network_info['network_interfaces'] = self._get_network_interfaces()
            
            # Network statistics
            network_stats = psutil.net_io_counters()
            network_info['bytes_sent'] = network_stats.bytes_sent
            network_info['bytes_recv'] = network_stats.bytes_recv
            
            return network_info
            
        except Exception as e:
            self.logger.error(f"Failed to assess network: {e}")
            return {'error': str(e)}
    
    def _assess_filesystem(self) -> Dict[str, Any]:
        """Assess file system state"""
        try:
            fs_info = {}
            
            # Home directory
            home_dir = Path.home()
            fs_info['home_directory'] = str(home_dir)
            fs_info['home_exists'] = home_dir.exists()
            
            # Common directories
            common_dirs = ['Desktop', 'Documents', 'Downloads', 'Applications']
            fs_info['common_directories'] = {}
            
            for dir_name in common_dirs:
                dir_path = home_dir / dir_name
                fs_info['common_directories'][dir_name] = {
                    'exists': dir_path.exists(),
                    'path': str(dir_path)
                }
            
            # Current working directory
            fs_info['current_directory'] = str(Path.cwd())
            
            # Disk usage
            fs_info['disk_usage'] = self._get_disk_usage()
            
            return fs_info
            
        except Exception as e:
            self.logger.error(f"Failed to assess filesystem: {e}")
            return {'error': str(e)}
    
    def _assess_user_activity(self) -> Dict[str, Any]:
        """Assess user activity and idle time"""
        try:
            activity_info = {}
            
            # System idle time
            activity_info['idle_time'] = self._get_idle_time()
            
            # User session info
            activity_info['user_sessions'] = self._get_user_sessions()
            
            # Screen saver status
            activity_info['screen_saver_active'] = self._is_screen_saver_active()
            
            # Determine activity level
            idle_minutes = activity_info['idle_time'] / 60
            if idle_minutes < 1:
                activity_info['activity_level'] = 'active'
            elif idle_minutes < 5:
                activity_info['activity_level'] = 'recently_active'
            elif idle_minutes < 15:
                activity_info['activity_level'] = 'idle'
            else:
                activity_info['activity_level'] = 'inactive'
            
            return activity_info
            
        except Exception as e:
            self.logger.error(f"Failed to assess user activity: {e}")
            return {'error': str(e)}
    
    def _assess_temporal_context(self) -> Dict[str, Any]:
        """Assess temporal context and time-based information"""
        try:
            now = datetime.now()
            
            temporal_info = {
                'current_time': now.isoformat(),
                'hour': now.hour,
                'day_of_week': now.weekday(),
                'day_name': now.strftime('%A'),
                'is_weekend': now.weekday() >= 5,
                'is_business_hours': 9 <= now.hour <= 17,
                'is_evening': 17 <= now.hour <= 21,
                'is_night': now.hour >= 22 or now.hour <= 6,
                'time_zone': str(now.astimezone().tzinfo)
            }
            
            # Determine time context
            if temporal_info['is_business_hours'] and not temporal_info['is_weekend']:
                temporal_info['context'] = 'business_hours'
            elif temporal_info['is_evening']:
                temporal_info['context'] = 'evening'
            elif temporal_info['is_night']:
                temporal_info['context'] = 'night'
            elif temporal_info['is_weekend']:
                temporal_info['context'] = 'weekend'
            else:
                temporal_info['context'] = 'other'
            
            return temporal_info
            
        except Exception as e:
            self.logger.error(f"Failed to assess temporal context: {e}")
            return {'error': str(e)}
    
    def _assess_performance(self) -> Dict[str, Any]:
        """Assess current system performance"""
        try:
            performance_info = {}
            
            # CPU usage
            cpu_percent = psutil.cpu_percent(interval=1)
            performance_info['cpu_usage'] = cpu_percent
            
            # Memory usage
            memory = psutil.virtual_memory()
            performance_info['memory_usage'] = {
                'percent': memory.percent,
                'available': memory.available,
                'used': memory.used
            }
            
            # Disk I/O
            disk_io = psutil.disk_io_counters()
            performance_info['disk_io'] = {
                'read_bytes': disk_io.read_bytes,
                'write_bytes': disk_io.write_bytes
            }
            
            # Network I/O
            network_io = psutil.net_io_counters()
            performance_info['network_io'] = {
                'bytes_sent': network_io.bytes_sent,
                'bytes_recv': network_io.bytes_recv
            }
            
            # Performance level assessment
            if cpu_percent > 80 or memory.percent > 85:
                performance_info['performance_level'] = 'high_load'
            elif cpu_percent > 50 or memory.percent > 70:
                performance_info['performance_level'] = 'moderate_load'
            else:
                performance_info['performance_level'] = 'low_load'
            
            return performance_info
            
        except Exception as e:
            self.logger.error(f"Failed to assess performance: {e}")
            return {'error': str(e)}
    
    def _assess_security_context(self) -> Dict[str, Any]:
        """Assess security context and permissions"""
        try:
            security_info = {}
            
            # Check if running as admin
            security_info['is_admin'] = self._is_admin_user()
            
            # Check accessibility permissions
            security_info['accessibility_permissions'] = self._check_accessibility_permissions()
            
            # Check system integrity protection
            security_info['sip_status'] = self._get_sip_status()
            
            # Check if screen recording is enabled
            security_info['screen_recording_enabled'] = self._check_screen_recording_permission()
            
            return security_info
            
        except Exception as e:
            self.logger.error(f"Failed to assess security context: {e}")
            return {'error': str(e)}
    
    def _generate_assessment_summary(self, assessment: Dict[str, Any]) -> str:
        """Generate a human-readable summary of the assessment"""
        try:
            summary_parts = []
            
            # System summary
            system = assessment.get('system', {})
            if system.get('hostname'):
                summary_parts.append(f"System: {system.get('hostname')}")
            
            # Performance summary
            performance = assessment.get('performance', {})
            perf_level = performance.get('performance_level', 'unknown')
            summary_parts.append(f"Performance: {perf_level}")
            
            # Applications summary
            apps = assessment.get('applications', {})
            if apps.get('running_apps'):
                summary_parts.append(f"Running apps: {apps['running_apps']}")
            if apps.get('active_app'):
                summary_parts.append(f"Active: {apps['active_app']}")
            
            # Activity summary
            activity = assessment.get('user_activity', {})
            activity_level = activity.get('activity_level', 'unknown')
            summary_parts.append(f"User: {activity_level}")
            
            # Temporal summary
            temporal = assessment.get('temporal', {})
            context = temporal.get('context', 'unknown')
            summary_parts.append(f"Time: {context}")
            
            # Network summary
            network = assessment.get('network', {})
            if network.get('internet_connected'):
                summary_parts.append("Internet: connected")
            else:
                summary_parts.append("Internet: disconnected")
            
            return " | ".join(summary_parts)
            
        except Exception as e:
            self.logger.error(f"Failed to generate assessment summary: {e}")
            return "Assessment summary unavailable"
    
    # Helper methods
    
    def _get_system_uptime(self) -> float:
        """Get system uptime in seconds"""
        try:
            uptime_output = subprocess.check_output(['uptime']).decode().strip()
            # Parse uptime from output
            if 'up' in uptime_output:
                return psutil.boot_time()
            return 0
        except Exception:
            return 0
    
    def _get_disk_usage(self) -> Dict[str, Any]:
        """Get disk usage information"""
        try:
            disk_usage = psutil.disk_usage('/')
            return {
                'total': disk_usage.total,
                'used': disk_usage.used,
                'free': disk_usage.free,
                'percent': (disk_usage.used / disk_usage.total) * 100
            }
        except Exception as e:
            self.logger.error(f"Failed to get disk usage: {e}")
            return {}
    
    def _get_display_info(self) -> List[Dict[str, Any]]:
        """Get display information"""
        try:
            # Use system_profiler to get display info
            result = subprocess.run([
                'system_profiler', 'SPDisplaysDataType', '-json'
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                data = json.loads(result.stdout)
                displays = data.get('SPDisplaysDataType', [])
                return displays
            
            return []
            
        except Exception as e:
            self.logger.error(f"Failed to get display info: {e}")
            return []
    
    def _check_internet_connectivity(self) -> bool:
        """Check internet connectivity"""
        try:
            result = subprocess.run([
                'ping', '-c', '1', '-W', '1000', '8.8.8.8'
            ], capture_output=True, text=True, timeout=5)
            return result.returncode == 0
        except Exception:
            return False
    
    def _get_network_interfaces(self) -> List[Dict[str, Any]]:
        """Get network interface information"""
        try:
            interfaces = []
            for interface, addrs in psutil.net_if_addrs().items():
                interface_info = {
                    'name': interface,
                    'addresses': []
                }
                
                for addr in addrs:
                    interface_info['addresses'].append({
                        'family': str(addr.family),
                        'address': addr.address,
                        'netmask': addr.netmask
                    })
                
                interfaces.append(interface_info)
            
            return interfaces
            
        except Exception as e:
            self.logger.error(f"Failed to get network interfaces: {e}")
            return []
    
    def _get_idle_time(self) -> float:
        """Get system idle time in seconds"""
        try:
            # Use ioreg to get idle time
            result = subprocess.run([
                'ioreg', '-c', 'IOHIDSystem'
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                # Parse idle time from output
                lines = result.stdout.split('\n')
                for line in lines:
                    if 'HIDIdleTime' in line:
                        # Extract idle time value
                        idle_time_ns = int(line.split('=')[1].strip())
                        return idle_time_ns / 1000000000  # Convert to seconds
            
            return 0
            
        except Exception:
            return 0
    
    def _get_user_sessions(self) -> List[Dict[str, Any]]:
        """Get user session information"""
        try:
            result = subprocess.run(['who'], capture_output=True, text=True)
            
            if result.returncode == 0:
                sessions = []
                for line in result.stdout.strip().split('\n'):
                    if line.strip():
                        parts = line.split()
                        if len(parts) >= 2:
                            sessions.append({
                                'user': parts[0],
                                'terminal': parts[1],
                                'time': ' '.join(parts[2:]) if len(parts) > 2 else ''
                            })
                return sessions
            
            return []
            
        except Exception as e:
            self.logger.error(f"Failed to get user sessions: {e}")
            return []
    
    def _is_screen_saver_active(self) -> bool:
        """Check if screen saver is active"""
        try:
            # This would require additional macOS-specific APIs
            # For now, return False as a placeholder
            return False
        except Exception:
            return False
    
    def _is_admin_user(self) -> bool:
        """Check if current user has admin privileges"""
        try:
            result = subprocess.run(['id', '-G'], capture_output=True, text=True)
            if result.returncode == 0:
                groups = result.stdout.strip().split()
                return '80' in groups  # admin group on macOS
            return False
        except Exception:
            return False
    
    def _check_accessibility_permissions(self) -> bool:
        """Check if accessibility permissions are granted"""
        try:
            # This would require checking system preferences
            # For now, assume permissions are granted if no error occurs
            return True
        except Exception:
            return False
    
    def _get_sip_status(self) -> str:
        """Get System Integrity Protection status"""
        try:
            result = subprocess.run(['csrutil', 'status'], capture_output=True, text=True)
            if result.returncode == 0:
                return result.stdout.strip()
            return 'unknown'
        except Exception:
            return 'unknown'
    
    def _check_screen_recording_permission(self) -> bool:
        """Check if screen recording permission is granted"""
        try:
            # Try to take a screenshot as a test
            screenshot_result = self.tool_manager.execute_tool('screenshot', 'take_screenshot', save=False)
            return screenshot_result.get('status') == 'success'
        except Exception:
            return False
    
    def get_contextual_assessment(self, context: str) -> Dict[str, Any]:
        """Get assessment focused on a specific context"""
        full_assessment = self.assess()
        
        if context == 'performance':
            return {
                'performance': full_assessment.get('performance', {}),
                'system': {
                    'load_average': full_assessment.get('system', {}).get('load_average'),
                    'memory_available': full_assessment.get('system', {}).get('memory_available')
                }
            }
        elif context == 'applications':
            return {
                'applications': full_assessment.get('applications', {}),
                'display': full_assessment.get('display', {})
            }
        elif context == 'user_activity':
            return {
                'user_activity': full_assessment.get('user_activity', {}),
                'temporal': full_assessment.get('temporal', {})
            }
        else:
            return full_assessment
    
    def is_suitable_for_automation(self) -> Dict[str, Any]:
        """Determine if current environment is suitable for automation"""
        assessment = self.assess()
        
        suitability = {
            'suitable': True,
            'reasons': [],
            'concerns': []
        }
        
        # Check user activity
        user_activity = assessment.get('user_activity', {})
        activity_level = user_activity.get('activity_level', 'unknown')
        
        if activity_level == 'active':
            suitability['concerns'].append('User is currently active')
        elif activity_level in ['idle', 'inactive']:
            suitability['reasons'].append('User is not actively using the system')
        
        # Check performance
        performance = assessment.get('performance', {})
        perf_level = performance.get('performance_level', 'unknown')
        
        if perf_level == 'high_load':
            suitability['concerns'].append('System is under high load')
            suitability['suitable'] = False
        elif perf_level == 'low_load':
            suitability['reasons'].append('System has low resource usage')
        
        # Check temporal context
        temporal = assessment.get('temporal', {})
        if temporal.get('is_night'):
            suitability['reasons'].append('Operating during night hours')
        elif temporal.get('is_business_hours'):
            suitability['concerns'].append('Operating during business hours')
        
        # Check security context
        security = assessment.get('security', {})
        if not security.get('accessibility_permissions'):
            suitability['concerns'].append('Missing accessibility permissions')
            suitability['suitable'] = False
        
        return suitability