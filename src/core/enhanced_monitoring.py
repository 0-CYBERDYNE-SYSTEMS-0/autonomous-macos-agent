"""
Enhanced Multi-Modal Agent Monitoring System

Provides the best possible UX for monitoring autonomous agent activity
through multiple synchronized channels.
"""

import json
import time
import asyncio
import threading
from pathlib import Path
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime
from dataclasses import dataclass, asdict
from enum import Enum
import logging

# Optional imports with graceful fallbacks
try:
    import socketio
    SOCKETIO_AVAILABLE = True
except ImportError:
    SOCKETIO_AVAILABLE = False

try:
    import rumps
    RUMPS_AVAILABLE = True
except ImportError:
    RUMPS_AVAILABLE = False

try:
    from rich.live import Live
    from rich.table import Table
    from rich.console import Console
    from rich.panel import Panel
    from rich.layout import Layout
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False

logger = logging.getLogger(__name__)

class EventType(Enum):
    """Types of agent events for better UX categorization"""
    STATUS_CHANGE = "status_change"
    ACTION_START = "action_start"
    ACTION_COMPLETE = "action_complete"
    DECISION_MADE = "decision_made"
    LEARNING = "learning"
    ERROR = "error"
    MILESTONE = "milestone"
    USER_INTERACTION = "user_interaction"

@dataclass
class AgentEvent:
    """Enhanced event data structure for better UX"""
    id: str
    type: EventType
    title: str
    description: str
    timestamp: float
    importance: int  # 1-10
    category: str
    data: Dict[str, Any]
    duration_ms: Optional[int] = None
    status: str = "info"  # info, success, warning, error
    
class EnhancedMonitoringSystem:
    """
    Multi-modal monitoring system that provides the best UX across
    web dashboard, native macOS integration, and terminal interface.
    """
    
    def __init__(self, config=None):
        self.config = config or {}
        self.logger = logging.getLogger(__name__)
        
        # Event storage and management
        self.events: List[AgentEvent] = []
        self.current_status = "Starting..."
        self.stats = {
            'total_actions': 0,
            'successful_actions': 0,
            'errors': 0,
            'uptime_start': time.time()
        }
        
        # Subscribers for real-time updates
        self.subscribers: List[Callable] = []
        
        # Initialize monitoring channels
        self.web_dashboard = None
        self.menu_bar_app = None
        self.terminal_dashboard = None
        
        self._initialize_channels()
    
    def _initialize_channels(self):
        """Initialize all monitoring channels based on availability"""
        
        # 1. Web Dashboard (Socket.IO based)
        if SOCKETIO_AVAILABLE:
            self.web_dashboard = WebDashboard(self)
            self.logger.info("✅ Web dashboard initialized")
        else:
            self.logger.warning("⚠️ Socket.IO not available - install with: pip install python-socketio")
        
        # 2. macOS Menu Bar Integration
        if RUMPS_AVAILABLE:
            self.menu_bar_app = MenuBarApp(self)
            self.logger.info("✅ macOS menu bar integration initialized")
        else:
            self.logger.info("ℹ️ rumps not available - install with: pip install rumps")
        
        # 3. Terminal Dashboard
        if RICH_AVAILABLE:
            self.terminal_dashboard = TerminalDashboard(self)
            self.logger.info("✅ Terminal dashboard initialized")
        else:
            self.logger.info("ℹ️ rich not available - install with: pip install rich")
    
    def start_monitoring(self):
        """Start all monitoring channels"""
        threads = []
        
        # Start web dashboard
        if self.web_dashboard:
            web_thread = threading.Thread(target=self.web_dashboard.start, daemon=True)
            web_thread.start()
            threads.append(web_thread)
        
        # Start menu bar app
        if self.menu_bar_app:
            menu_thread = threading.Thread(target=self.menu_bar_app.start, daemon=True)
            menu_thread.start()
            threads.append(menu_thread)
        
        # Start terminal dashboard (optional - user can choose)
        if self.terminal_dashboard:
            self.logger.info("🖥️ Terminal dashboard available - call show_terminal_dashboard() to display")
        
        self.logger.info(f"🚀 Enhanced monitoring started with {len(threads)} active channels")
        
        # Auto-launch web dashboard
        def launch_browser():
            import subprocess
            import time
            time.sleep(2)  # Wait for server to start
            try:
                subprocess.run(["open", "http://localhost:8080"], check=False)
                self.logger.info("🌐 Web dashboard opened in browser")
            except:
                pass
        
        browser_thread = threading.Thread(target=launch_browser, daemon=True)
        browser_thread.start()
    
    def log_event(self, event: AgentEvent):
        """Log an event to all monitoring channels"""
        # Add to event history
        self.events.append(event)
        
        # Keep only last 1000 events for performance
        if len(self.events) > 1000:
            self.events = self.events[-1000:]
        
        # Update stats
        self._update_stats(event)
        
        # Broadcast to all subscribers
        self._broadcast_event(event)
        
        # Update current status for quick reference
        if event.type in [EventType.STATUS_CHANGE, EventType.ACTION_START]:
            self.current_status = event.title
    
    def _update_stats(self, event: AgentEvent):
        """Update internal statistics"""
        if event.type == EventType.ACTION_COMPLETE:
            self.stats['total_actions'] += 1
            if event.status == 'success':
                self.stats['successful_actions'] += 1
        elif event.type == EventType.ERROR:
            self.stats['errors'] += 1
    
    def _broadcast_event(self, event: AgentEvent):
        """Broadcast event to all monitoring channels"""
        event_data = asdict(event)
        
        # Web dashboard
        if self.web_dashboard:
            self.web_dashboard.broadcast_event(event_data)
        
        # Menu bar app
        if self.menu_bar_app:
            self.menu_bar_app.update_status(event)
        
        # Terminal dashboard (if running)
        if self.terminal_dashboard and self.terminal_dashboard.is_running:
            self.terminal_dashboard.add_event(event)
        
        # File backup (always works)
        self._write_to_file(event)
    
    def _write_to_file(self, event: AgentEvent):
        """Write event to file as backup"""
        try:
            events_file = Path("agent_events.jsonl")
            with open(events_file, 'a') as f:
                f.write(json.dumps(asdict(event)) + '\n')
        except Exception as e:
            self.logger.debug(f"Could not write to events file: {e}")
    
    def show_terminal_dashboard(self):
        """Show the terminal dashboard (blocks current terminal)"""
        if self.terminal_dashboard:
            self.terminal_dashboard.show()
        else:
            self.logger.error("Terminal dashboard not available (install 'rich' package)")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get current monitoring statistics"""
        uptime = time.time() - self.stats['uptime_start']
        return {
            **self.stats,
            'uptime_seconds': uptime,
            'uptime_formatted': self._format_duration(uptime),
            'current_status': self.current_status,
            'total_events': len(self.events),
            'success_rate': (self.stats['successful_actions'] / max(1, self.stats['total_actions'])) * 100
        }
    
    def _format_duration(self, seconds: float) -> str:
        """Format duration in human-readable format"""
        if seconds < 60:
            return f"{int(seconds)}s"
        elif seconds < 3600:
            return f"{int(seconds/60)}m {int(seconds%60)}s"
        else:
            hours = int(seconds / 3600)
            minutes = int((seconds % 3600) / 60)
            return f"{hours}h {minutes}m"

class WebDashboard:
    """Modern web dashboard with Socket.IO for ultra-reliable real-time updates"""
    
    def __init__(self, monitor: EnhancedMonitoringSystem):
        self.monitor = monitor
        self.sio = None
        self.app = None
        self.port = 8080
        
    def start(self):
        """Start the web dashboard server"""
        if not SOCKETIO_AVAILABLE:
            self.monitor.logger.warning("Socket.IO not available - falling back to simple HTTP server")
            self._start_simple_server()
            return
        
        try:
            self.sio = socketio.AsyncServer(cors_allowed_origins="*")
            from aiohttp import web
            
            # Create web application
            app = web.Application()
            
            # Serve static dashboard
            app.router.add_get('/', self.dashboard_handler)
            app.router.add_get('/dashboard', self.dashboard_handler)
            app.router.add_get('/api/stats', self.stats_handler)
            app.router.add_get('/api/events', self.events_handler)
            
            # Attach Socket.IO
            self.sio.attach(app)
            
            # Socket.IO event handlers
            @self.sio.event
            async def connect(sid, environ):
                self.monitor.logger.info(f"Web dashboard client connected: {sid}")
                # Send current status and recent events
                await self.sio.emit('status_update', self.monitor.get_stats(), room=sid)
                await self.sio.emit('recent_events', 
                                  [asdict(e) for e in self.monitor.events[-20:]], room=sid)
            
            @self.sio.event
            async def disconnect(sid):
                self.monitor.logger.info(f"Web dashboard client disconnected: {sid}")
            
            @self.sio.event
            async def get_events(sid, data):
                limit = data.get('limit', 50)
                events = [asdict(e) for e in self.monitor.events[-limit:]]
                await self.sio.emit('events_response', events, room=sid)
            
            # Start server
            asyncio.run(self._run_socketio_server(app))
            
        except Exception as e:
            self.monitor.logger.error(f"Failed to start Socket.IO server: {e}")
            self.monitor.logger.info("Falling back to simple HTTP server...")
            self._start_simple_server()
    
    def _start_simple_server(self):
        """Start simple HTTP server as fallback"""
        try:
            from http.server import HTTPServer, BaseHTTPRequestHandler
            import json
            
            class DashboardHandler(BaseHTTPRequestHandler):
                def do_GET(self):
                    if self.path in ['/', '/dashboard']:
                        self.send_response(200)
                        self.send_header('Content-type', 'text/html')
                        self.end_headers()
                        html = self._parent.generate_simple_dashboard_html()
                        self.wfile.write(html.encode())
                    elif self.path == '/api/stats':
                        self.send_response(200)
                        self.send_header('Content-type', 'application/json')
                        self.send_header('Access-Control-Allow-Origin', '*')
                        self.end_headers()
                        stats = self._parent.monitor.get_stats()
                        self.wfile.write(json.dumps(stats).encode())
                    elif self.path.startswith('/api/events'):
                        self.send_response(200)
                        self.send_header('Content-type', 'application/json')
                        self.send_header('Access-Control-Allow-Origin', '*')
                        self.end_headers()
                        events = [asdict(e) for e in self._parent.monitor.events[-20:]]
                        self.wfile.write(json.dumps(events).encode())
                    else:
                        self.send_response(404)
                        self.end_headers()
                
                def log_message(self, format, *args):
                    pass  # Suppress HTTP logs
            
            DashboardHandler._parent = self
            
            server = HTTPServer(('localhost', self.port), DashboardHandler)
            self.monitor.logger.info(f"🌐 Simple HTTP dashboard running at http://localhost:{self.port}")
            server.serve_forever()
            
        except Exception as e:
            self.monitor.logger.error(f"Failed to start simple HTTP server: {e}")
    
    async def _run_socketio_server(self, app):
        """Run the Socket.IO server"""
        from aiohttp import web
        
        runner = web.AppRunner(app)
        await runner.setup()
        site = web.TCPSite(runner, 'localhost', self.port)
        await site.start()
        self.monitor.logger.info(f"🌐 Socket.IO dashboard running at http://localhost:{self.port}")
        
        # Keep server running
        try:
            while True:
                await asyncio.sleep(1)
        except KeyboardInterrupt:
            pass
        finally:
            await runner.cleanup()
    
    async def dashboard_handler(self, request):
        """Serve the dashboard HTML"""
        from aiohttp import web
        
        html = self.generate_socketio_dashboard_html()
        return web.Response(text=html, content_type='text/html')
    
    async def stats_handler(self, request):
        """API endpoint for statistics"""
        from aiohttp import web
        
        stats = self.monitor.get_stats()
        return web.json_response(stats)
    
    async def events_handler(self, request):
        """API endpoint for events"""
        from aiohttp import web
        
        events = [asdict(e) for e in self.monitor.events[-50:]]
        return web.json_response(events)
    
    def broadcast_event(self, event_data: Dict[str, Any]):
        """Broadcast event to all connected clients"""
        if not self.sio:
            return
        
        try:
            # Try to get existing event loop, create new one if needed
            try:
                loop = asyncio.get_event_loop()
                if loop.is_running():
                    # Create task in existing loop
                    asyncio.create_task(self.sio.emit('new_event', event_data))
                else:
                    # Run in existing loop
                    loop.run_until_complete(self.sio.emit('new_event', event_data))
            except RuntimeError:
                # No loop exists, create new one
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                loop.run_until_complete(self.sio.emit('new_event', event_data))
                loop.close()
        except Exception as e:
            self.monitor.logger.debug(f"Could not broadcast to web clients: {e}")
    
    def generate_socketio_dashboard_html(self) -> str:
        """Generate Socket.IO-powered dashboard HTML"""
        return f'''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🤖 Autonomous Agent Dashboard</title>
    <script src="https://cdn.socket.io/4.7.4/socket.io.min.js"></script>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', system-ui, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: #333;
            min-height: 100vh;
        }}
        
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }}
        
        .header {{
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(10px);
            border-radius: 20px;
            padding: 30px;
            margin-bottom: 30px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
        }}
        
        .status-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        
        .status-card {{
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(10px);
            border-radius: 15px;
            padding: 25px;
            box-shadow: 0 15px 30px rgba(0,0,0,0.1);
            transition: transform 0.3s ease;
        }}
        
        .status-card:hover {{
            transform: translateY(-5px);
        }}
        
        .status-value {{
            font-size: 2.2em;
            font-weight: bold;
            color: #4CAF50;
            margin-bottom: 10px;
        }}
        
        .status-label {{
            color: #666;
            font-size: 0.9em;
            text-transform: uppercase;
            letter-spacing: 1px;
        }}
        
        .events-container {{
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(10px);
            border-radius: 20px;
            padding: 30px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
        }}
        
        .event-item {{
            background: #f8f9fa;
            border-left: 4px solid #4CAF50;
            border-radius: 8px;
            padding: 20px;
            margin-bottom: 15px;
            transition: all 0.3s ease;
            animation: slideIn 0.3s ease;
        }}
        
        .event-item:hover {{
            background: #e9ecef;
            transform: translateX(5px);
        }}
        
        .event-item.error {{
            border-left-color: #f44336;
        }}
        
        .event-item.warning {{
            border-left-color: #ff9800;
        }}
        
        .event-title {{
            font-weight: bold;
            font-size: 1.1em;
            margin-bottom: 8px;
            color: #333;
        }}
        
        .event-description {{
            color: #666;
            margin-bottom: 10px;
            line-height: 1.5;
        }}
        
        .event-meta {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-size: 0.85em;
            color: #999;
        }}
        
        .connection-status {{
            position: fixed;
            top: 20px;
            right: 20px;
            background: #4CAF50;
            color: white;
            padding: 10px 20px;
            border-radius: 25px;
            font-weight: bold;
            z-index: 1000;
            transition: all 0.3s ease;
        }}
        
        .connection-status.disconnected {{
            background: #f44336;
        }}
        
        .pulse {{
            animation: pulse 2s infinite;
        }}
        
        @keyframes pulse {{
            0% {{ opacity: 1; }}
            50% {{ opacity: 0.7; }}
            100% {{ opacity: 1; }}
        }}
        
        @keyframes slideIn {{
            from {{ opacity: 0; transform: translateY(-10px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}
        
        @media (max-width: 768px) {{
            .container {{
                padding: 10px;
            }}
            
            .header, .events-container {{
                padding: 20px;
            }}
            
            .status-grid {{
                grid-template-columns: 1fr;
            }}
        }}
    </style>
</head>
<body>
    <div class="connection-status pulse" id="connectionStatus">
        🔄 Connecting...
    </div>
    
    <div class="container">
        <div class="header">
            <h1>🤖 Autonomous Agent Dashboard</h1>
            <p>Real-time monitoring and control interface</p>
            <p id="currentStatus">Initializing...</p>
        </div>
        
        <div class="status-grid">
            <div class="status-card">
                <div class="status-value" id="uptime">--</div>
                <div class="status-label">Uptime</div>
            </div>
            
            <div class="status-card">
                <div class="status-value" id="totalActions">--</div>
                <div class="status-label">Total Actions</div>
            </div>
            
            <div class="status-card">
                <div class="status-value" id="successRate">--%</div>
                <div class="status-label">Success Rate</div>
            </div>
            
            <div class="status-card">
                <div class="status-value" id="totalEvents">--</div>
                <div class="status-label">Total Events</div>
            </div>
        </div>
        
        <div class="events-container">
            <h2>🔥 Live Event Stream</h2>
            <div id="events"></div>
        </div>
    </div>
    
    <script>
        const socket = io();
        const eventsContainer = document.getElementById('events');
        const connectionStatus = document.getElementById('connectionStatus');
        
        socket.on('connect', () => {{
            connectionStatus.textContent = '🟢 Connected';
            connectionStatus.className = 'connection-status';
        }});
        
        socket.on('disconnect', () => {{
            connectionStatus.textContent = '🔴 Disconnected';
            connectionStatus.className = 'connection-status disconnected pulse';
        }});
        
        socket.on('status_update', (stats) => {{
            document.getElementById('uptime').textContent = stats.uptime_formatted;
            document.getElementById('totalActions').textContent = stats.total_actions;
            document.getElementById('successRate').textContent = Math.round(stats.success_rate) + '%';
            document.getElementById('totalEvents').textContent = stats.total_events;
            document.getElementById('currentStatus').textContent = stats.current_status;
        }});
        
        socket.on('recent_events', (events) => {{
            eventsContainer.innerHTML = '';
            events.reverse().forEach(event => addEvent(event));
        }});
        
        socket.on('new_event', (event) => {{
            addEvent(event, true);
        }});
        
        function addEvent(event, prepend = false) {{
            const eventElement = document.createElement('div');
            eventElement.className = `event-item ${{event.status}}`;
            
            const timestamp = new Date(event.timestamp * 1000).toLocaleTimeString();
            
            eventElement.innerHTML = `
                <div class="event-title">${{event.title}}</div>
                <div class="event-description">${{event.description}}</div>
                <div class="event-meta">
                    <span>${{event.category}}</span>
                    <span>${{timestamp}}</span>
                </div>
            `;
            
            if (prepend) {{
                eventsContainer.insertBefore(eventElement, eventsContainer.firstChild);
            }} else {{
                eventsContainer.appendChild(eventElement);
            }}
            
            // Keep only last 50 events
            while (eventsContainer.children.length > 50) {{
                eventsContainer.removeChild(eventsContainer.lastChild);
            }}
        }}
    </script>
</body>
</html>
        '''
    
    def generate_simple_dashboard_html(self) -> str:
        """Generate simple HTML dashboard without Socket.IO"""
        return f'''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🤖 Autonomous Agent Dashboard</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', system-ui, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: #333;
            min-height: 100vh;
        }}
        
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }}
        
        .header {{
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(10px);
            border-radius: 20px;
            padding: 30px;
            margin-bottom: 30px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
        }}
        
        .status-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        
        .status-card {{
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(10px);
            border-radius: 15px;
            padding: 25px;
            box-shadow: 0 15px 30px rgba(0,0,0,0.1);
        }}
        
        .status-value {{
            font-size: 2.2em;
            font-weight: bold;
            color: #4CAF50;
            margin-bottom: 10px;
        }}
        
        .status-label {{
            color: #666;
            font-size: 0.9em;
            text-transform: uppercase;
            letter-spacing: 1px;
        }}
        
        .events-container {{
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(10px);
            border-radius: 20px;
            padding: 30px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
        }}
        
        .refresh-btn {{
            background: #4CAF50;
            color: white;
            border: none;
            padding: 10px 20px;
            border-radius: 5px;
            cursor: pointer;
            margin-bottom: 20px;
        }}
        
        .event-item {{
            background: #f8f9fa;
            border-left: 4px solid #4CAF50;
            border-radius: 8px;
            padding: 20px;
            margin-bottom: 15px;
        }}
        
        .event-title {{
            font-weight: bold;
            font-size: 1.1em;
            margin-bottom: 8px;
            color: #333;
        }}
        
        .event-description {{
            color: #666;
            margin-bottom: 10px;
            line-height: 1.5;
        }}
        
        .event-meta {{
            font-size: 0.85em;
            color: #999;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🤖 Autonomous Agent Dashboard</h1>
            <p>Monitoring interface (auto-refreshing every 5 seconds)</p>
            <p id="currentStatus">Loading...</p>
        </div>
        
        <div class="status-grid">
            <div class="status-card">
                <div class="status-value" id="uptime">--</div>
                <div class="status-label">Uptime</div>
            </div>
            
            <div class="status-card">
                <div class="status-value" id="totalActions">--</div>
                <div class="status-label">Total Actions</div>
            </div>
            
            <div class="status-card">
                <div class="status-value" id="successRate">--%</div>
                <div class="status-label">Success Rate</div>
            </div>
            
            <div class="status-card">
                <div class="status-value" id="totalEvents">--</div>
                <div class="status-label">Total Events</div>
            </div>
        </div>
        
        <div class="events-container">
            <h2>📋 Recent Events</h2>
            <button class="refresh-btn" onclick="loadData()">🔄 Refresh Now</button>
            <div id="events"></div>
        </div>
    </div>
    
    <script>
        async function loadData() {{
            try {{
                // Load stats
                const statsResponse = await fetch('/api/stats');
                const stats = await statsResponse.json();
                
                document.getElementById('uptime').textContent = stats.uptime_formatted;
                document.getElementById('totalActions').textContent = stats.total_actions;
                document.getElementById('successRate').textContent = Math.round(stats.success_rate) + '%';
                document.getElementById('totalEvents').textContent = stats.total_events;
                document.getElementById('currentStatus').textContent = stats.current_status;
                
                // Load events
                const eventsResponse = await fetch('/api/events');
                const events = await eventsResponse.json();
                
                const eventsContainer = document.getElementById('events');
                eventsContainer.innerHTML = '';
                
                events.reverse().forEach(event => {{
                    const eventElement = document.createElement('div');
                    eventElement.className = 'event-item';
                    
                    const timestamp = new Date(event.timestamp * 1000).toLocaleTimeString();
                    
                    eventElement.innerHTML = `
                        <div class="event-title">${{event.title}}</div>
                        <div class="event-description">${{event.description}}</div>
                        <div class="event-meta">${{event.category}} - ${{timestamp}}</div>
                    `;
                    
                    eventsContainer.appendChild(eventElement);
                }});
                
            }} catch (error) {{
                console.error('Failed to load data:', error);
                document.getElementById('currentStatus').textContent = 'Failed to connect to agent';
            }}
        }}
        
        // Load data immediately and then every 5 seconds
        loadData();
        setInterval(loadData, 5000);
    </script>
</body>
</html>
        '''

class MenuBarApp:
    """macOS menu bar integration for always-visible status"""
    
    def __init__(self, monitor: EnhancedMonitoringSystem):
        self.monitor = monitor
        self.app = None
        
    def start(self):
        """Start the menu bar application"""
        if not RUMPS_AVAILABLE:
            self.monitor.logger.info("rumps not available - menu bar integration disabled")
            return
        
        try:
            self.app = rumps.App("🤖", quit_button=None)
            
            # Add menu items
            self.app.menu = [
                "Show Dashboard",
                "Show Terminal",
                rumps.separator,
                "Agent Status",
                "Recent Activity", 
                rumps.separator,
                "Pause Agent",
                "Resume Agent",
                rumps.separator,
                "Quit"
            ]
            
            # Menu handlers
            @self.app.clicked("Show Dashboard")
            def show_dashboard(_):
                import subprocess
                subprocess.run(["open", "http://localhost:8080"])
            
            @self.app.clicked("Show Terminal")
            def show_terminal(_):
                self.monitor.show_terminal_dashboard()
            
            @self.app.clicked("Agent Status")
            def show_status(_):
                stats = self.monitor.get_stats()
                rumps.alert(
                    title="Agent Status",
                    message=f"Status: {stats['current_status']}\\nUptime: {stats['uptime_formatted']}\\nActions: {stats['total_actions']}\\nSuccess Rate: {stats['success_rate']:.1f}%"
                )
            
            @self.app.clicked("Quit")
            def quit_app(_):
                rumps.quit_application()
            
            # Start the app
            self.app.run()
            
        except Exception as e:
            self.monitor.logger.error(f"Failed to start menu bar app: {e}")
    
    def update_status(self, event: AgentEvent):
        """Update menu bar status"""
        if not self.app:
            return
        
        # Update title with current activity
        if event.type in [EventType.ACTION_START, EventType.STATUS_CHANGE]:
            short_title = event.title[:15] + "..." if len(event.title) > 15 else event.title
            self.app.title = f"🤖 {short_title}"
        
        # Show notification for important events
        if event.importance >= 8:
            rumps.notification(
                title="Agent Update",
                subtitle=event.title,
                message=event.description,
                sound=False
            )

class TerminalDashboard:
    """Rich terminal dashboard for developers"""
    
    def __init__(self, monitor: EnhancedMonitoringSystem):
        self.monitor = monitor
        self.is_running = False
        self.recent_events = []
        
        if RICH_AVAILABLE:
            self.console = Console()
        
    def show(self):
        """Show the live terminal dashboard"""
        if not RICH_AVAILABLE:
            print("Terminal dashboard requires 'rich' package. Install with: pip install rich")
            return
        
        self.is_running = True
        
        try:
            with Live(self.generate_layout(), refresh_per_second=2, screen=True) as live:
                while self.is_running:
                    live.update(self.generate_layout())
                    time.sleep(0.5)
        except KeyboardInterrupt:
            self.is_running = False
    
    def generate_layout(self) -> Layout:
        """Generate the terminal layout"""
        layout = Layout()
        
        layout.split_column(
            Layout(self.generate_header(), size=8),
            Layout(self.generate_stats(), size=6), 
            Layout(self.generate_events())
        )
        
        return layout
    
    def generate_header(self) -> Panel:
        """Generate header panel"""
        stats = self.monitor.get_stats()
        
        header_text = f"""
🤖 Autonomous Agent Dashboard

Status: {stats['current_status']}
Uptime: {stats['uptime_formatted']}
        """
        
        return Panel(header_text, title="Agent Status", border_style="bright_blue")
    
    def generate_stats(self) -> Table:
        """Generate statistics table"""
        stats = self.monitor.get_stats()
        
        table = Table(title="Performance Metrics")
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="green")
        
        table.add_row("Total Actions", str(stats['total_actions']))
        table.add_row("Successful Actions", str(stats['successful_actions']))
        table.add_row("Success Rate", f"{stats['success_rate']:.1f}%")
        table.add_row("Total Events", str(stats['total_events']))
        table.add_row("Errors", str(stats['errors']))
        
        return table
    
    def generate_events(self) -> Panel:
        """Generate recent events panel"""
        events_text = ""
        
        for event in self.recent_events[-10:]:
            timestamp = datetime.fromtimestamp(event.timestamp).strftime("%H:%M:%S")
            events_text += f"[{timestamp}] {event.title}\\n"
        
        return Panel(events_text or "No recent events", title="Recent Events", border_style="green")
    
    def add_event(self, event: AgentEvent):
        """Add event to recent events"""
        self.recent_events.append(event)
        if len(self.recent_events) > 50:
            self.recent_events.pop(0)

# Convenience functions for easy integration
def create_enhanced_monitor(config=None) -> EnhancedMonitoringSystem:
    """Create and return an enhanced monitoring system"""
    return EnhancedMonitoringSystem(config)

def quick_start_monitoring():
    """Quick start function for immediate monitoring"""
    monitor = create_enhanced_monitor()
    monitor.start_monitoring()
    
    # Log a startup event
    startup_event = AgentEvent(
        id="startup",
        type=EventType.STATUS_CHANGE,
        title="Enhanced Monitoring Started",
        description="Multi-modal monitoring system is now active",
        timestamp=time.time(),
        importance=8,
        category="system",
        data={},
        status="success"
    )
    
    monitor.log_event(startup_event)
    return monitor