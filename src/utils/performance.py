import time
import psutil
import threading
from typing import Dict, List, Any, Optional
from collections import deque
import logging

class PerformanceMonitor:
    """Monitor system performance and agent resource usage"""
    
    def __init__(self, history_size: int = 100):
        self.history_size = history_size
        self.logger = logging.getLogger(__name__)
        
        # Performance metrics
        self.cpu_history = deque(maxlen=history_size)
        self.memory_history = deque(maxlen=history_size)
        self.task_performance = []
        
        # Monitoring thread
        self.monitoring = False
        self.monitor_thread: Optional[threading.Thread] = None
        self.monitor_lock = threading.Lock()
        
        # Performance thresholds
        self.cpu_threshold = 80.0  # %
        self.memory_threshold = 85.0  # %
        
    def start_monitoring(self, interval: float = 1.0):
        """Start performance monitoring"""
        if self.monitoring:
            return
        
        self.monitoring = True
        self.monitor_thread = threading.Thread(
            target=self._monitor_loop,
            args=(interval,),
            daemon=True
        )
        self.monitor_thread.start()
        self.logger.info("Performance monitoring started")
    
    def stop_monitoring(self):
        """Stop performance monitoring"""
        self.monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=2.0)
        self.logger.info("Performance monitoring stopped")
    
    def _monitor_loop(self, interval: float):
        """Monitor system performance in a loop"""
        while self.monitoring:
            try:
                # Get system metrics
                cpu_percent = psutil.cpu_percent(interval=0.1)
                memory = psutil.virtual_memory()
                
                timestamp = time.time()
                
                with self.monitor_lock:
                    self.cpu_history.append((timestamp, cpu_percent))
                    self.memory_history.append((timestamp, memory.percent))
                
                # Check thresholds
                if cpu_percent > self.cpu_threshold:
                    self.logger.warning(f"High CPU usage: {cpu_percent:.1f}%")
                
                if memory.percent > self.memory_threshold:
                    self.logger.warning(f"High memory usage: {memory.percent:.1f}%")
                
                time.sleep(interval)
                
            except Exception as e:
                self.logger.error(f"Performance monitoring error: {e}")
                time.sleep(interval)
    
    def record_task_performance(self, task_info: Dict[str, Any]):
        """Record performance metrics for a completed task"""
        try:
            performance_data = {
                'task': task_info.get('task', 'unknown'),
                'execution_time': task_info.get('execution_time', 0),
                'agent_count': task_info.get('num_agents', 0),
                'tool_executions': task_info.get('tool_executions', 0),
                'success': task_info.get('status') == 'success',
                'timestamp': time.time()
            }
            
            # Add system metrics at task completion
            performance_data.update(self._get_current_system_metrics())
            
            self.task_performance.append(performance_data)
            
            # Limit history size
            if len(self.task_performance) > self.history_size:
                self.task_performance = self.task_performance[-self.history_size:]
            
        except Exception as e:
            self.logger.error(f"Failed to record task performance: {e}")
    
    def _get_current_system_metrics(self) -> Dict[str, Any]:
        """Get current system performance metrics"""
        try:
            cpu_percent = psutil.cpu_percent(interval=0.1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            return {
                'cpu_percent': cpu_percent,
                'memory_percent': memory.percent,
                'memory_available': memory.available,
                'disk_percent': disk.percent,
                'disk_free': disk.free
            }
        except Exception as e:
            self.logger.error(f"Failed to get system metrics: {e}")
            return {}
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get performance summary"""
        try:
            with self.monitor_lock:
                cpu_history = list(self.cpu_history)
                memory_history = list(self.memory_history)
            
            current_metrics = self._get_current_system_metrics()
            
            # Calculate averages
            cpu_values = [item[1] for item in cpu_history]
            memory_values = [item[1] for item in memory_history]
            
            avg_cpu = sum(cpu_values) / len(cpu_values) if cpu_values else 0
            avg_memory = sum(memory_values) / len(memory_values) if memory_values else 0
            
            # Task performance stats
            successful_tasks = len([t for t in self.task_performance if t['success']])
            total_tasks = len(self.task_performance)
            
            if total_tasks > 0:
                avg_execution_time = sum(t['execution_time'] for t in self.task_performance) / total_tasks
                avg_tool_executions = sum(t['tool_executions'] for t in self.task_performance) / total_tasks
            else:
                avg_execution_time = 0
                avg_tool_executions = 0
            
            return {
                'current_metrics': current_metrics,
                'averages': {
                    'cpu_percent': avg_cpu,
                    'memory_percent': avg_memory
                },
                'task_stats': {
                    'total_tasks': total_tasks,
                    'successful_tasks': successful_tasks,
                    'success_rate': successful_tasks / total_tasks if total_tasks > 0 else 0,
                    'avg_execution_time': avg_execution_time,
                    'avg_tool_executions': avg_tool_executions
                },
                'monitoring_active': self.monitoring,
                'history_size': len(cpu_history)
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get performance summary: {e}")
            return {
                'error': str(e),
                'monitoring_active': self.monitoring
            }
    
    def get_resource_warnings(self) -> List[str]:
        """Get current resource warnings"""
        warnings = []
        
        try:
            current_metrics = self._get_current_system_metrics()
            
            if current_metrics.get('cpu_percent', 0) > self.cpu_threshold:
                warnings.append(f"High CPU usage: {current_metrics['cpu_percent']:.1f}%")
            
            if current_metrics.get('memory_percent', 0) > self.memory_threshold:
                warnings.append(f"High memory usage: {current_metrics['memory_percent']:.1f}%")
            
            if current_metrics.get('disk_percent', 0) > 90:
                warnings.append(f"Low disk space: {current_metrics['disk_percent']:.1f}% used")
            
        except Exception as e:
            warnings.append(f"Error checking resources: {e}")
        
        return warnings
    
    def optimize_performance(self) -> Dict[str, Any]:
        """Suggest performance optimizations"""
        suggestions = []
        
        try:
            current_metrics = self._get_current_system_metrics()
            summary = self.get_performance_summary()
            
            # CPU optimization
            if current_metrics.get('cpu_percent', 0) > 70:
                suggestions.append("Consider reducing the number of parallel agents")
            
            # Memory optimization
            if current_metrics.get('memory_percent', 0) > 75:
                suggestions.append("Consider reducing task complexity or frequency")
            
            # Task performance optimization
            task_stats = summary.get('task_stats', {})
            if task_stats.get('success_rate', 1) < 0.8:
                suggestions.append("Consider adjusting task decomposition or timeout settings")
            
            if task_stats.get('avg_execution_time', 0) > 60:
                suggestions.append("Consider breaking down complex tasks into smaller subtasks")
            
            return {
                'suggestions': suggestions,
                'current_metrics': current_metrics,
                'performance_score': self._calculate_performance_score(current_metrics, task_stats)
            }
            
        except Exception as e:
            return {
                'error': str(e),
                'suggestions': []
            }
    
    def _calculate_performance_score(self, metrics: Dict[str, Any], task_stats: Dict[str, Any]) -> float:
        """Calculate overall performance score (0-100)"""
        try:
            # System performance component (0-50)
            cpu_score = max(0, 50 - (metrics.get('cpu_percent', 0) * 0.5))
            memory_score = max(0, 50 - (metrics.get('memory_percent', 0) * 0.5))
            system_score = (cpu_score + memory_score) / 2
            
            # Task performance component (0-50)
            success_rate = task_stats.get('success_rate', 1)
            execution_time = task_stats.get('avg_execution_time', 0)
            
            task_score = success_rate * 30  # Up to 30 points for success rate
            
            # Penalty for long execution times
            if execution_time > 30:
                task_score -= min(20, (execution_time - 30) * 0.5)
            
            total_score = max(0, min(100, system_score + task_score))
            return total_score
            
        except Exception:
            return 50.0  # Default score if calculation fails