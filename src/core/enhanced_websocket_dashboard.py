#!/usr/bin/env python3
"""
Enhanced WebSocket Dashboard for Real-time Agent Monitoring
Provides comprehensive visibility into agent research, decisions, and activities
"""

import json
import asyncio
import threading
import time
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional, Set
from datetime import datetime
from dataclasses import dataclass, asdict
import webbrowser

try:
    import websockets
    WEBSOCKETS_AVAILABLE = True
except ImportError:
    WEBSOCKETS_AVAILABLE = False

# Import types dynamically to avoid circular imports
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .journaling_system import JournalEntry, JournalEntryType


@dataclass
class EnhancedAgentUpdate:
    """Structured update for comprehensive agent monitoring"""
    id: str
    timestamp: str
    type: str  # "research", "decision", "action", "reflection", "discovery"
    title: str
    content: str
    
    # Structured data fields
    bullet_points: List[str] = None
    research_findings: List[Dict[str, str]] = None  # [{"topic": "X", "finding": "Y"}]
    action_steps: List[str] = None
    decisions_made: List[str] = None
    next_steps: List[str] = None
    files_modified: List[str] = None
    tools_used: List[str] = None
    challenges: List[str] = None
    solutions: List[str] = None
    
    # Progress tracking
    progress_percentage: Optional[float] = None
    time_spent: Optional[float] = None
    importance: int = 5  # 1-10
    
    # Context
    project_context: Optional[str] = None
    tags: List[str] = None
    emotion: Optional[str] = None
    
    # Metadata
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.bullet_points is None:
            self.bullet_points = []
        if self.research_findings is None:
            self.research_findings = []
        if self.action_steps is None:
            self.action_steps = []
        if self.decisions_made is None:
            self.decisions_made = []
        if self.next_steps is None:
            self.next_steps = []
        if self.files_modified is None:
            self.files_modified = []
        if self.tools_used is None:
            self.tools_used = []
        if self.challenges is None:
            self.challenges = []
        if self.solutions is None:
            self.solutions = []
        if self.tags is None:
            self.tags = []
        if self.metadata is None:
            self.metadata = {}


class EnhancedWebSocketDashboard:
    """Real-time WebSocket dashboard with enhanced agent visibility"""
    
    def __init__(self, port: int = 8765):
        self.port = port
        self.logger = logging.getLogger(__name__)
        self.connected_clients: Set = set()
        self.server = None
        
        # User input handling
        self.user_input_handler = None
        
        # Dashboard data
        self.recent_updates: List[EnhancedAgentUpdate] = []
        self.agent_stats = {
            'status': 'Initializing...',
            'uptime_start': time.time(),
            'total_actions': 0,
            'total_decisions': 0,
            'total_research': 0,
            'current_projects': [],
            'recent_emotion': None,
            'active_tools': [],
            'success_rate': 0.0
        }
        
        # Start WebSocket server if available
        if WEBSOCKETS_AVAILABLE:
            self._start_websocket_server()
        
    def _start_websocket_server(self):
        """Start the WebSocket server in a separate thread"""
        def run_server():
            try:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                
                async def handle_client(websocket, path=None):
                    """Handle WebSocket client connections"""
                    self.connected_clients.add(websocket)
                    client_addr = websocket.remote_address if hasattr(websocket, 'remote_address') else 'unknown'
                    self.logger.info(f"🌐 Dashboard client connected: {client_addr}")
                    
                    try:
                        # Send welcome message with current data
                        await self._send_welcome_message(websocket)
                        
                        # Handle incoming messages
                        async for message in websocket:
                            try:
                                data = json.loads(message)
                                await self._handle_client_message(websocket, data)
                            except json.JSONDecodeError:
                                await websocket.send(json.dumps({
                                    'type': 'error',
                                    'message': 'Invalid JSON format'
                                }))
                    
                    except websockets.exceptions.ConnectionClosed:
                        pass
                    except Exception as e:
                        self.logger.error(f"WebSocket client error: {e}")
                    finally:
                        self.connected_clients.discard(websocket)
                        self.logger.info(f"🌐 Dashboard client disconnected: {client_addr}")
                
                async def start_server():
                    """Start the WebSocket server"""
                    try:
                        self.server = await websockets.serve(
                            handle_client, "localhost", self.port
                        )
                        self.logger.info(f"🌐 Enhanced WebSocket Dashboard started on port {self.port}")
                        await self.server.wait_closed()
                    except OSError as e:
                        if e.errno == 48:  # Address already in use
                            self.logger.warning(f"Port {self.port} already in use, WebSocket dashboard may already be running")
                        else:
                            raise
                
                loop.run_until_complete(start_server())
                
            except Exception as e:
                self.logger.error(f"WebSocket server error: {e}")
        
        # Start server in daemon thread
        server_thread = threading.Thread(target=run_server, daemon=True)
        server_thread.start()
        
        # Launch dashboard in browser after brief delay
        def launch_dashboard():
            time.sleep(2)  # Allow server to start
            try:
                dashboard_path = self.generate_dashboard_file()
                webbrowser.open(f"file://{dashboard_path}")
                self.logger.info(f"🌐 Dashboard opened in browser: {dashboard_path}")
            except Exception as e:
                self.logger.debug(f"Could not auto-launch dashboard: {e}")
        
        launch_thread = threading.Thread(target=launch_dashboard, daemon=True)
        launch_thread.start()
    
    async def _send_welcome_message(self, websocket):
        """Send welcome message with current data to new clients"""
        welcome_data = {
            'type': 'welcome',
            'message': 'Connected to Enhanced Agent Dashboard',
            'timestamp': datetime.now().isoformat(),
            'stats': self.agent_stats,
            'recent_updates': [asdict(update) for update in self.recent_updates[-20:]]
        }
        await websocket.send(json.dumps(welcome_data, default=str))
    
    async def _handle_client_message(self, websocket, data: Dict[str, Any]):
        """Handle messages from dashboard clients"""
        message_type = data.get('type', 'unknown')
        
        if message_type == 'get_updates':
            # Send recent updates
            limit = data.get('limit', 20)
            updates = self.recent_updates[-limit:] if self.recent_updates else []
            await websocket.send(json.dumps({
                'type': 'updates_response',
                'updates': [asdict(update) for update in updates],
                'timestamp': datetime.now().isoformat()
            }, default=str))
        
        elif message_type == 'get_stats':
            # Send current stats
            await websocket.send(json.dumps({
                'type': 'stats_response',
                'stats': self.agent_stats,
                'timestamp': datetime.now().isoformat()
            }, default=str))
        
        elif message_type == 'user_input':
            # Handle user input to send to agent
            user_message = data.get('message', '')
            if user_message and self.user_input_handler:
                # Forward to agent's user input handler
                try:
                    response = await self.user_input_handler(user_message)
                    
                    # Send acknowledgment to dashboard
                    await websocket.send(json.dumps({
                        'type': 'user_input_received',
                        'message': f"Message sent to agent: {user_message}",
                        'timestamp': datetime.now().isoformat()
                    }, default=str))
                    
                except Exception as e:
                    await websocket.send(json.dumps({
                        'type': 'error',
                        'message': f"Failed to send message to agent: {str(e)}",
                        'timestamp': datetime.now().isoformat()
                    }, default=str))
            else:
                await websocket.send(json.dumps({
                    'type': 'error',
                    'message': 'No user input handler available or empty message',
                    'timestamp': datetime.now().isoformat()
                }, default=str))
        
        elif message_type == 'ping':
            # Heartbeat response
            await websocket.send(json.dumps({
                'type': 'pong',
                'timestamp': datetime.now().isoformat()
            }))
    
    def process_journal_entry(self, entry):
        """Convert journal entry to enhanced update and broadcast"""
        try:
            # Create enhanced update from journal entry
            enhanced_update = self._create_enhanced_update_from_entry(entry)
            
            # Add to recent updates
            self.recent_updates.append(enhanced_update)
            
            # Keep only recent updates (last 100)
            if len(self.recent_updates) > 100:
                self.recent_updates = self.recent_updates[-100:]
            
            # Update stats
            self._update_stats(enhanced_update)
            
            # Broadcast to all connected clients
            if self.connected_clients:
                try:
                    # Try to get current event loop, create one if none exists
                    loop = asyncio.get_running_loop()
                    asyncio.create_task(self._broadcast_update(enhanced_update))
                except RuntimeError:
                    # No running event loop, create one
                    try:
                        asyncio.run(self._broadcast_update(enhanced_update))
                    except Exception as e:
                        self.logger.debug(f"Could not broadcast update: {e}")
            
        except Exception as e:
            self.logger.error(f"Error processing journal entry for dashboard: {e}")
    
    def _create_enhanced_update_from_entry(self, entry) -> EnhancedAgentUpdate:
        """Create enhanced update with structured data from journal entry"""
        
        # Determine update type from entry type
        entry_type_str = entry.entry_type.value if hasattr(entry.entry_type, 'value') else str(entry.entry_type)
        
        type_mapping = {
            "decision": "decision",
            "action": "action", 
            "learning": "research",
            "reflection": "reflection",
            "discovery": "discovery",
            "research": "research",
            "problem_solved": "solution",
            "project_start": "project",
            "project_progress": "progress",
            "task_completion": "completion",
            "analysis": "analysis",
            "planning": "planning",
            "implementation": "implementation", 
            "testing": "testing",
            "optimization": "optimization",
            "breakthrough": "breakthrough",
            "insight": "insight"
        }
        
        update_type = type_mapping.get(entry_type_str, "update")
        
        # Extract structured data from content and metadata
        try:
            bullet_points = self._extract_bullet_points(entry.content or "")
            research_findings = self._extract_research_findings(entry)
            action_steps = getattr(entry, 'specific_actions', []) or []
            decisions_made = self._extract_decisions(entry.content or "")
            
            # Create enhanced update
            enhanced_update = EnhancedAgentUpdate(
                id=entry.id or f"update_{int(time.time() * 1000)}",
                timestamp=entry.timestamp,
                type=update_type,
                title=entry.title or "Untitled Update",
                content=entry.content or "",
                bullet_points=bullet_points,
                research_findings=research_findings,
                action_steps=action_steps,
                decisions_made=decisions_made,
                next_steps=getattr(entry, 'next_steps', []) or [],
                files_modified=getattr(entry, 'file_paths', []) or [],
                tools_used=getattr(entry, 'tools_used', []) or [],
                challenges=getattr(entry, 'challenges_encountered', []) or [],
                solutions=getattr(entry, 'solutions_implemented', []) or [],
                progress_percentage=getattr(entry, 'progress_percentage', None),
                time_spent=getattr(entry, 'time_spent', None),
                importance=getattr(entry, 'importance', 5),
                project_context=getattr(entry, 'project_context', None),
                tags=getattr(entry, 'tags', []) or [],
                emotion=getattr(entry, 'emotion', None),
                metadata=getattr(entry, 'metadata', {}) or {}
            )
        except Exception as e:
            self.logger.error(f"Error creating enhanced update: {e}")
            # Create minimal update
            enhanced_update = EnhancedAgentUpdate(
                id=f"update_{int(time.time() * 1000)}",
                timestamp=datetime.now().isoformat(),
                type="update",
                title="System Update",
                content=str(entry)
            )
        
        return enhanced_update
    
    def _extract_bullet_points(self, content: str) -> List[str]:
        """Extract bullet points from content"""
        bullet_points = []
        lines = content.split('\n')
        
        for line in lines:
            line = line.strip()
            if (line.startswith('•') or line.startswith('-') or 
                line.startswith('*') or line.startswith('◦')):
                # Clean the bullet point
                clean_point = line[1:].strip()
                if clean_point:
                    bullet_points.append(clean_point)
        
        return bullet_points
    
    def _extract_research_findings(self, entry) -> List[Dict[str, str]]:
        """Extract research findings from entry"""
        findings = []
        
        # Check for research-related content
        entry_type_str = entry.entry_type.value if hasattr(entry.entry_type, 'value') else str(entry.entry_type)
        if entry_type_str in ["learning", "discovery", "research", "analysis"]:
            # Look for key insights
            content = entry.content.lower()
            
            # Common research patterns
            research_patterns = [
                "found that", "discovered", "learned", "realized", "observed",
                "research shows", "analysis reveals", "data indicates"
            ]
            
            for pattern in research_patterns:
                if pattern in content:
                    # Extract the finding
                    parts = entry.content.split(pattern, 1)
                    if len(parts) > 1:
                        finding = parts[1].split('.')[0].strip()
                        findings.append({
                            "topic": entry.project_context or "General Research",
                            "finding": finding
                        })
                    break
        
        # Add metadata findings if available
        if entry.metadata and 'research_results' in entry.metadata:
            research_results = entry.metadata['research_results']
            if isinstance(research_results, list):
                for result in research_results:
                    if isinstance(result, dict):
                        findings.append(result)
        
        return findings
    
    def _extract_decisions(self, content: str) -> List[str]:
        """Extract decisions from content"""
        decisions = []
        
        decision_patterns = [
            "decided to", "chose to", "will", "going to", "plan to"
        ]
        
        for pattern in decision_patterns:
            if pattern in content.lower():
                # Extract the decision
                parts = content.split(pattern, 1)
                if len(parts) > 1:
                    decision = parts[1].split('.')[0].strip()
                    decisions.append(f"Decided to {decision}")
                break
        
        return decisions
    
    def _update_stats(self, update: EnhancedAgentUpdate):
        """Update agent statistics"""
        self.agent_stats['total_actions'] += 1
        
        if update.type == "decision":
            self.agent_stats['total_decisions'] += 1
        elif update.type == "research":
            self.agent_stats['total_research'] += 1
        
        if update.emotion:
            self.agent_stats['recent_emotion'] = update.emotion
        
        if update.tools_used:
            self.agent_stats['active_tools'] = list(set(
                self.agent_stats['active_tools'] + update.tools_used
            ))
        
        if update.project_context and update.project_context not in self.agent_stats['current_projects']:
            self.agent_stats['current_projects'].append(update.project_context)
        
        # Update success rate based on importance and completion
        if update.importance >= 7:
            current_success = self.agent_stats.get('success_rate', 0.0)
            self.agent_stats['success_rate'] = min(100.0, current_success + 2.0)
    
    async def _broadcast_update(self, update: EnhancedAgentUpdate):
        """Broadcast update to all connected clients"""
        if not self.connected_clients:
            return
        
        message = {
            'type': 'new_update',
            'update': asdict(update),
            'stats': self.agent_stats,
            'timestamp': datetime.now().isoformat()
        }
        
        # Send to all clients
        disconnected = set()
        for client in self.connected_clients:
            try:
                await client.send(json.dumps(message, default=str))
            except Exception:
                disconnected.add(client)
        
        # Remove disconnected clients
        self.connected_clients -= disconnected
    
    def generate_dashboard_file(self) -> str:
        """Generate HTML dashboard file"""
        dashboard_path = Path("data/enhanced_dashboard.html")
        dashboard_path.parent.mkdir(parents=True, exist_ok=True)
        
        html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🧠 Autonomous Agent Consciousness Monitor</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', system-ui, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: #333;
            min-height: 100vh;
        }}
        
        .container {{
            max-width: 1400px;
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
            text-align: center;
        }}
        
        .status-indicator {{
            position: fixed;
            top: 20px;
            right: 20px;
            background: #4CAF50;
            color: white;
            padding: 12px 20px;
            border-radius: 25px;
            font-weight: bold;
            z-index: 1000;
            box-shadow: 0 4px 15px rgba(76, 175, 80, 0.3);
        }}
        
        .status-indicator.disconnected {{
            background: #f44336;
            animation: pulse 2s infinite;
        }}
        
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        
        .stat-card {{
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(10px);
            border-radius: 15px;
            padding: 25px;
            text-align: center;
            box-shadow: 0 10px 30px rgba(0,0,0,0.1);
            transition: transform 0.3s ease;
        }}
        
        .stat-card:hover {{
            transform: translateY(-5px);
        }}
        
        .stat-value {{
            font-size: 2em;
            font-weight: bold;
            color: #4CAF50;
            margin-bottom: 5px;
        }}
        
        .stat-label {{
            color: #666;
            font-size: 0.9em;
            text-transform: uppercase;
            letter-spacing: 1px;
        }}
        
        .interaction-panel {{
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(10px);
            border-radius: 20px;
            padding: 25px;
            margin-bottom: 30px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
        }}
        
        .input-section {{
            display: flex;
            gap: 10px;
            margin-top: 15px;
        }}
        
        #userInput {{
            flex: 1;
            padding: 12px 16px;
            border: 2px solid #e0e0e0;
            border-radius: 25px;
            font-size: 16px;
            outline: none;
            transition: border-color 0.3s ease;
        }}
        
        #userInput:focus {{
            border-color: #4CAF50;
        }}
        
        #sendButton {{
            background: #4CAF50;
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 25px;
            cursor: pointer;
            font-weight: bold;
            transition: background 0.3s ease;
        }}
        
        #sendButton:hover {{
            background: #45a049;
        }}
        
        #sendButton:disabled {{
            background: #ccc;
            cursor: not-allowed;
        }}
        
        .input-status {{
            margin-top: 10px;
            padding: 8px 16px;
            border-radius: 15px;
            font-size: 14px;
            transition: all 0.3s ease;
        }}
        
        .input-status.success {{
            background: rgba(76, 175, 80, 0.1);
            color: #4CAF50;
            border: 1px solid rgba(76, 175, 80, 0.3);
        }}
        
        .input-status.error {{
            background: rgba(244, 67, 54, 0.1);
            color: #f44336;
            border: 1px solid rgba(244, 67, 54, 0.3);
        }}

        .main-content {{
            display: grid;
            grid-template-columns: 1fr 400px;
            gap: 30px;
        }}
        
        .updates-container {{
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(10px);
            border-radius: 20px;
            padding: 30px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
            max-height: 80vh;
            overflow-y: auto;
        }}
        
        .sidebar {{
            display: flex;
            flex-direction: column;
            gap: 20px;
        }}
        
        .sidebar-panel {{
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(10px);
            border-radius: 15px;
            padding: 20px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.1);
        }}
        
        .update-item {{
            background: #f8f9fa;
            border-radius: 12px;
            padding: 20px;
            margin-bottom: 20px;
            border-left: 4px solid #4CAF50;
            transition: all 0.3s ease;
            position: relative;
        }}
        
        .update-item:hover {{
            background: #e9ecef;
            transform: translateX(5px);
        }}
        
        .update-item.research {{
            border-left-color: #2196F3;
        }}
        
        .update-item.decision {{
            border-left-color: #ff9800;
        }}
        
        .update-item.action {{
            border-left-color: #9c27b0;
        }}
        
        .update-item.reflection {{
            border-left-color: #607d8b;
        }}
        
        .update-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 15px;
        }}
        
        .update-type {{
            background: #e3f2fd;
            color: #1976d2;
            padding: 6px 12px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: 600;
            text-transform: uppercase;
        }}
        
        .update-time {{
            color: #666;
            font-size: 14px;
        }}
        
        .update-title {{
            font-weight: bold;
            font-size: 1.2em;
            margin-bottom: 10px;
            color: #333;
        }}
        
        .update-content {{
            color: #666;
            line-height: 1.6;
            margin-bottom: 15px;
        }}
        
        .structured-data {{
            margin-top: 15px;
        }}
        
        .bullet-points {{
            background: #f0f8ff;
            padding: 15px;
            border-radius: 8px;
            margin: 10px 0;
        }}
        
        .bullet-points h4 {{
            color: #1976d2;
            margin-bottom: 8px;
            font-size: 14px;
        }}
        
        .bullet-points ul {{
            list-style-type: none;
            padding-left: 0;
        }}
        
        .bullet-points li {{
            padding: 4px 0;
            padding-left: 20px;
            position: relative;
        }}
        
        .bullet-points li::before {{
            content: "•";
            color: #2196F3;
            font-weight: bold;
            position: absolute;
            left: 0;
        }}
        
        .research-findings {{
            background: #f0f8ff;
            padding: 15px;
            border-radius: 8px;
            margin: 10px 0;
        }}
        
        .research-findings h4 {{
            color: #1976d2;
            margin-bottom: 8px;
            font-size: 14px;
        }}
        
        .finding-item {{
            background: white;
            padding: 10px;
            border-radius: 6px;
            margin: 8px 0;
            border-left: 3px solid #2196F3;
        }}
        
        .finding-topic {{
            font-weight: bold;
            color: #333;
            margin-bottom: 5px;
        }}
        
        .action-steps {{
            background: #f3e5f5;
            padding: 15px;
            border-radius: 8px;
            margin: 10px 0;
        }}
        
        .action-steps h4 {{
            color: #7b1fa2;
            margin-bottom: 8px;
            font-size: 14px;
        }}
        
        .meta-info {{
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
            margin-top: 15px;
            padding-top: 15px;
            border-top: 1px solid #eee;
        }}
        
        .meta-tag {{
            background: #e0e0e0;
            padding: 4px 8px;
            border-radius: 12px;
            font-size: 12px;
            color: #666;
        }}
        
        .importance-indicator {{
            position: absolute;
            top: 15px;
            right: 15px;
            color: #ff9800;
        }}
        
        .pulse {{
            animation: pulse 2s infinite;
        }}
        
        @keyframes pulse {{
            0% {{ opacity: 1; }}
            50% {{ opacity: 0.7; }}
            100% {{ opacity: 1; }}
        }}
        
        .live-indicator {{
            background: linear-gradient(45deg, #4CAF50, #45a049);
            color: white;
            padding: 8px 16px;
            border-radius: 20px;
            font-size: 14px;
            margin-bottom: 20px;
            text-align: center;
            animation: pulse 2s infinite;
        }}
        
        .no-data {{
            text-align: center;
            color: #666;
            padding: 40px;
            background: #f8f9fa;
            border-radius: 12px;
            margin: 20px 0;
        }}
    </style>
</head>
<body>
    <div class="status-indicator" id="connectionStatus">
        🔄 Connecting...
    </div>
    
    <div class="container">
        <div class="header">
            <h1>🧠 Autonomous Agent Consciousness</h1>
            <p>Live stream of agent thoughts, decisions, and prosperity-focused actions</p>
            <div class="live-indicator" id="liveIndicator">
                🔴 Connecting to agent consciousness...
            </div>
        </div>
        
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-value" id="totalActions">0</div>
                <div class="stat-label">Total Actions</div>
            </div>
            
            <div class="stat-card">
                <div class="stat-value" id="totalDecisions">0</div>
                <div class="stat-label">Decisions Made</div>
            </div>
            
            <div class="stat-card">
                <div class="stat-value" id="totalResearch">0</div>
                <div class="stat-label">Research Items</div>
            </div>
            
            <div class="stat-card">
                <div class="stat-value" id="successRate">0%</div>
                <div class="stat-label">Success Rate</div>
            </div>
            
            <div class="stat-card">
                <div class="stat-value" id="currentEmotion">😐</div>
                <div class="stat-label">Current Mood</div>
            </div>
        </div>
        
        <!-- User Interaction Panel -->
        <div class="interaction-panel">
            <h2>💬 Communicate with Agent</h2>
            <div class="input-section">
                <input type="text" id="userInput" placeholder="Send a message to the agent..." maxlength="500">
                <button id="sendButton" onclick="sendUserMessage()">Send</button>
            </div>
            <div id="inputStatus" class="input-status"></div>
        </div>

        <div class="main-content">
            <div class="updates-container">
                <h2>🧠 Live Consciousness Stream</h2>
                <div id="updatesContainer"></div>
            </div>
            
            <div class="sidebar">
                <div class="sidebar-panel">
                    <h3>🎯 Active Projects</h3>
                    <div id="activeProjects"></div>
                </div>
                
                <div class="sidebar-panel">
                    <h3>🛠️ Tools in Use</h3>
                    <div id="activeTools"></div>
                </div>
                
                <div class="sidebar-panel">
                    <h3>📈 Performance</h3>
                    <div id="performanceMetrics"></div>
                </div>
            </div>
        </div>
    </div>
    
    <script>
        let ws = null;
        let reconnectAttempts = 0;
        let maxReconnectAttempts = 10;
        let heartbeatInterval = null;
        
        function connect() {{
            try {{
                ws = new WebSocket('ws://localhost:{self.port}');
                
                ws.onopen = function() {{
                    console.log('✅ Connected to Enhanced Agent Dashboard');
                    reconnectAttempts = 0;
                    updateConnectionStatus('connected');
                    
                    // Start heartbeat
                    heartbeatInterval = setInterval(() => {{
                        if (ws && ws.readyState === WebSocket.OPEN) {{
                            ws.send(JSON.stringify({{type: 'ping'}}));
                        }}
                    }}, 30000);
                    
                    // Request initial data
                    ws.send(JSON.stringify({{type: 'get_updates', limit: 20}}));
                    ws.send(JSON.stringify({{type: 'get_stats'}}));
                }};
                
                ws.onmessage = function(event) {{
                    try {{
                        const data = JSON.parse(event.data);
                        handleMessage(data);
                    }} catch (error) {{
                        console.error('Error parsing WebSocket message:', error);
                    }}
                }};
                
                ws.onclose = function(event) {{
                    console.log('❌ WebSocket connection closed');
                    updateConnectionStatus('disconnected');
                    
                    if (heartbeatInterval) {{
                        clearInterval(heartbeatInterval);
                        heartbeatInterval = null;
                    }}
                    
                    // Attempt reconnection
                    if (reconnectAttempts < maxReconnectAttempts) {{
                        reconnectAttempts++;
                        const delay = Math.min(1000 * Math.pow(2, reconnectAttempts), 30000);
                        console.log(`Reconnecting in ${{delay/1000}}s... (attempt ${{reconnectAttempts}}/${{maxReconnectAttempts}})`);
                        setTimeout(connect, delay);
                    }}
                }};
                
                ws.onerror = function(error) {{
                    console.error('WebSocket error:', error);
                    updateConnectionStatus('error');
                }};
                
            }} catch (error) {{
                console.error('Failed to connect:', error);
                updateConnectionStatus('error');
            }}
        }}
        
        function updateConnectionStatus(status) {{
            const statusEl = document.getElementById('connectionStatus');
            const liveEl = document.getElementById('liveIndicator');
            
            switch(status) {{
                case 'connected':
                    statusEl.innerHTML = '🟢 Live';
                    statusEl.className = 'status-indicator';
                    liveEl.innerHTML = '🟢 LIVE - Agent consciousness streaming';
                    liveEl.style.background = 'linear-gradient(45deg, #4CAF50, #45a049)';
                    break;
                case 'disconnected':
                    statusEl.innerHTML = '🔴 Reconnecting...';
                    statusEl.className = 'status-indicator disconnected';
                    liveEl.innerHTML = '🔄 Reconnecting to agent...';
                    liveEl.style.background = 'linear-gradient(45deg, #ff9800, #f57c00)';
                    break;
                case 'error':
                    statusEl.innerHTML = '❌ Error';
                    statusEl.className = 'status-indicator disconnected';
                    liveEl.innerHTML = '❌ Connection failed - Check agent status';
                    liveEl.style.background = 'linear-gradient(45deg, #f44336, #d32f2f)';
                    break;
            }}
        }}
        
        function handleMessage(data) {{
            switch(data.type) {{
                case 'welcome':
                    console.log('Welcome message received');
                    if (data.stats) updateStats(data.stats);
                    if (data.recent_updates) displayUpdates(data.recent_updates);
                    break;
                    
                case 'new_update':
                    console.log('New update received:', data.update);
                    addNewUpdate(data.update);
                    if (data.stats) updateStats(data.stats);
                    break;
                    
                case 'stats_response':
                    updateStats(data.stats);
                    break;
                    
                case 'updates_response':
                    displayUpdates(data.updates);
                    break;
                    
                case 'user_input_received':
                case 'error':
                    handleUserInputResponse(data);
                    break;
                    
                case 'pong':
                    console.log('Heartbeat received');
                    break;
            }}
        }}
        
        function updateStats(stats) {{
            document.getElementById('totalActions').textContent = stats.total_actions || 0;
            document.getElementById('totalDecisions').textContent = stats.total_decisions || 0;
            document.getElementById('totalResearch').textContent = stats.total_research || 0;
            document.getElementById('successRate').textContent = Math.round(stats.success_rate || 0) + '%';
            
            // Update emotion with emoji
            const emotionEmojis = {{
                'excited': '🎉', 'satisfied': '😊', 'curious': '🤔',
                'focused': '🎯', 'concerned': '😟', 'determined': '💪',
                'happy': '😄', 'calm': '😌', 'confident': '💪'
            }};
            
            const emotion = stats.recent_emotion;
            document.getElementById('currentEmotion').textContent = 
                emotionEmojis[emotion] || '🤖';
            
            // Update sidebar
            updateSidebar(stats);
        }}
        
        function updateSidebar(stats) {{
            // Active projects
            const projectsEl = document.getElementById('activeProjects');
            if (stats.current_projects && stats.current_projects.length > 0) {{
                projectsEl.innerHTML = stats.current_projects.map(project => 
                    `<div class="meta-tag">${{project}}</div>`
                ).join('');
            }} else {{
                projectsEl.innerHTML = '<div style="color: #666; font-style: italic;">No active projects</div>';
            }}
            
            // Active tools
            const toolsEl = document.getElementById('activeTools');
            if (stats.active_tools && stats.active_tools.length > 0) {{
                toolsEl.innerHTML = stats.active_tools.slice(0, 8).map(tool => 
                    `<div class="meta-tag">${{tool}}</div>`
                ).join('');
            }} else {{
                toolsEl.innerHTML = '<div style="color: #666; font-style: italic;">No tools active</div>';
            }}
            
            // Performance metrics
            const perfEl = document.getElementById('performanceMetrics');
            const uptime = stats.uptime_start ? Math.floor((Date.now() / 1000) - stats.uptime_start) : 0;
            const uptimeFormatted = formatDuration(uptime);
            
            perfEl.innerHTML = `
                <div style="margin-bottom: 10px;">
                    <strong>Uptime:</strong> ${{uptimeFormatted}}
                </div>
                <div style="margin-bottom: 10px;">
                    <strong>Status:</strong> ${{stats.status || 'Active'}}
                </div>
            `;
        }}
        
        function displayUpdates(updates) {{
            const container = document.getElementById('updatesContainer');
            
            if (updates.length === 0) {{
                container.innerHTML = '<div class="no-data">No agent updates yet. Start the autonomous agent to see live consciousness data!</div>';
                return;
            }}
            
            container.innerHTML = updates.reverse().map(update => createUpdateHTML(update)).join('');
        }}
        
        function addNewUpdate(update) {{
            const container = document.getElementById('updatesContainer');
            const updateHTML = createUpdateHTML(update);
            container.insertAdjacentHTML('afterbegin', updateHTML);
            
            // Remove old updates if too many
            const updates = container.children;
            if (updates.length > 50) {{
                for (let i = updates.length - 1; i >= 50; i--) {{
                    updates[i].remove();
                }}
            }}
        }}
        
        function createUpdateHTML(update) {{
            const timestamp = new Date(update.timestamp).toLocaleTimeString();
            const importance = '⭐'.repeat(Math.min(update.importance || 5, 5));
            
            let structuredDataHTML = '';
            
            // Bullet points
            if (update.bullet_points && update.bullet_points.length > 0) {{
                structuredDataHTML += `
                    <div class="bullet-points">
                        <h4>📝 Key Points</h4>
                        <ul>
                            ${{update.bullet_points.map(point => `<li>${{point}}</li>`).join('')}}
                        </ul>
                    </div>
                `;
            }}
            
            // Research findings
            if (update.research_findings && update.research_findings.length > 0) {{
                structuredDataHTML += `
                    <div class="research-findings">
                        <h4>🔬 Research Findings</h4>
                        ${{update.research_findings.map(finding => `
                            <div class="finding-item">
                                <div class="finding-topic">${{finding.topic}}</div>
                                <div>${{finding.finding}}</div>
                            </div>
                        `).join('')}}
                    </div>
                `;
            }}
            
            // Action steps
            if (update.action_steps && update.action_steps.length > 0) {{
                structuredDataHTML += `
                    <div class="action-steps">
                        <h4>⚡ Actions Taken</h4>
                        <ul>
                            ${{update.action_steps.map(step => `<li>${{step}}</li>`).join('')}}
                        </ul>
                    </div>
                `;
            }}
            
            // Next steps
            if (update.next_steps && update.next_steps.length > 0) {{
                structuredDataHTML += `
                    <div class="action-steps">
                        <h4>🎯 Next Steps</h4>
                        <ul>
                            ${{update.next_steps.map(step => `<li>${{step}}</li>`).join('')}}
                        </ul>
                    </div>
                `;
            }}
            
            // Meta information
            const metaTags = [];
            if (update.project_context) metaTags.push(`🎯 ${{update.project_context}}`);
            if (update.tools_used && update.tools_used.length > 0) {{
                metaTags.push(`🛠️ ${{update.tools_used.join(', ')}}`);
            }}
            if (update.progress_percentage !== null && update.progress_percentage !== undefined) {{
                metaTags.push(`📈 ${{Math.round(update.progress_percentage)}}% complete`);
            }}
            if (update.tags && update.tags.length > 0) {{
                metaTags.push(...update.tags.map(tag => `#${{tag}}`));
            }}
            
            const metaHTML = metaTags.length > 0 ? 
                `<div class="meta-info">${{metaTags.map(tag => `<span class="meta-tag">${{tag}}</span>`).join('')}}</div>` : '';
            
            return `
                <div class="update-item ${{update.type}}">
                    <div class="importance-indicator">${{importance}}</div>
                    <div class="update-header">
                        <span class="update-type">${{update.type}}</span>
                        <span class="update-time">${{timestamp}}</span>
                    </div>
                    <div class="update-title">${{update.title}}</div>
                    <div class="update-content">${{update.content}}</div>
                    ${{structuredDataHTML}}
                    ${{metaHTML}}
                </div>
            `;
        }}
        
        function formatDuration(seconds) {{
            if (seconds < 60) return `${{seconds}}s`;
            if (seconds < 3600) return `${{Math.floor(seconds/60)}}m ${{seconds%60}}s`;
            const hours = Math.floor(seconds / 3600);
            const minutes = Math.floor((seconds % 3600) / 60);
            return `${{hours}}h ${{minutes}}m`;
        }}
        
        // Connect on page load
        connect();
        
        // Auto-refresh stats every 10 seconds
        setInterval(() => {{
            if (ws && ws.readyState === WebSocket.OPEN) {{
                ws.send(JSON.stringify({{type: 'get_stats'}}));
            }}
        }}, 10000);
        
        // User Input Functions
        function sendUserMessage() {{
            const input = document.getElementById('userInput');
            const button = document.getElementById('sendButton');
            const status = document.getElementById('inputStatus');
            const message = input.value.trim();
            
            if (!message) {{
                showInputStatus('Please enter a message', 'error');
                return;
            }}
            
            if (!ws || ws.readyState !== WebSocket.OPEN) {{
                showInputStatus('Not connected to agent. Please wait for connection.', 'error');
                return;
            }}
            
            // Disable input while sending
            button.disabled = true;
            button.textContent = 'Sending...';
            
            // Send message to agent
            ws.send(JSON.stringify({{
                type: 'user_input',
                message: message
            }}));
            
            // Clear input and show status
            input.value = '';
            showInputStatus('Message sent to agent...', 'success');
            
            // Re-enable button
            setTimeout(() => {{
                button.disabled = false;
                button.textContent = 'Send';
            }}, 1000);
        }}
        
        function showInputStatus(message, type) {{
            const status = document.getElementById('inputStatus');
            status.textContent = message;
            status.className = `input-status ${{type}}`;
            
            if (type === 'success') {{
                setTimeout(() => {{
                    status.textContent = '';
                    status.className = 'input-status';
                }}, 3000);
            }}
        }}
        
        // Enable Enter key to send message
        document.getElementById('userInput').addEventListener('keypress', function(e) {{
            if (e.key === 'Enter' && !e.shiftKey) {{
                e.preventDefault();
                sendUserMessage();
            }}
        }});
        
        // Handle user input responses
        function handleUserInputResponse(data) {{
            if (data.type === 'user_input_received') {{
                showInputStatus('✅ Agent received your message', 'success');
            }} else if (data.type === 'error') {{
                showInputStatus(`❌ Error: ${{data.message}}`, 'error');
            }}
        }}
    </script>
</body>
</html>
        """
        
        with open(dashboard_path, 'w') as f:
            f.write(html_content)
        
        return str(dashboard_path.absolute())
    
    def set_user_input_handler(self, handler):
        """Set the user input handler function"""
        self.user_input_handler = handler
        self.logger.info("User input handler connected to dashboard")

    def shutdown(self):
        """Shutdown the WebSocket dashboard"""
        try:
            if self.server:
                self.server.close()
            self.logger.info("Enhanced WebSocket Dashboard shut down")
        except Exception as e:
            self.logger.error(f"Error shutting down dashboard: {e}")