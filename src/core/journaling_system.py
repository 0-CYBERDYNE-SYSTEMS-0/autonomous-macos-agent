import json
import logging
import sqlite3
import asyncio
import threading
import time
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime, timedelta
from pathlib import Path
from dataclasses import dataclass, asdict
from enum import Enum
import yaml
import subprocess

# Optional websockets import
try:
    import websockets
    WEBSOCKETS_AVAILABLE = True
except ImportError:
    WEBSOCKETS_AVAILABLE = False
    websockets = None

from ..config.models import Config
from .memory_system import MemorySystem
from .enhanced_monitoring import EnhancedMonitoringSystem, AgentEvent, EventType
from .enhanced_websocket_dashboard import EnhancedWebSocketDashboard


class JournalEntryType(Enum):
    """Types of journal entries"""
    AWAKENING = "awakening"
    DECISION = "decision"
    ACTION = "action"
    LEARNING = "learning"
    REFLECTION = "reflection"
    EXCITEMENT = "excitement"
    CONCERN = "concern"
    DISCOVERY = "discovery"
    GOAL_UPDATE = "goal_update"
    USER_INTERACTION = "user_interaction"
    PROJECT_START = "project_start"
    PROJECT_PROGRESS = "project_progress"
    TASK_COMPLETION = "task_completion"
    SYSTEM_INTERACTION = "system_interaction"
    CODE_MODIFICATION = "code_modification"
    FILE_OPERATION = "file_operation"
    ERROR_ENCOUNTERED = "error_encountered"
    PROBLEM_SOLVED = "problem_solved"
    SKILL_DEVELOPMENT = "skill_development"
    PERFORMANCE_METRIC = "performance_metric"
    # Enhanced types for better dashboard UX
    RESEARCH = "research"
    ANALYSIS = "analysis" 
    PLANNING = "planning"
    IMPLEMENTATION = "implementation"
    TESTING = "testing"
    OPTIMIZATION = "optimization"
    BREAKTHROUGH = "breakthrough"
    INSIGHT = "insight"


@dataclass
class JournalEntry:
    """A structured journal entry"""
    id: Optional[str] = None
    timestamp: str = ""
    entry_type: JournalEntryType = JournalEntryType.REFLECTION
    title: str = ""
    content: str = ""
    metadata: Dict[str, Any] = None
    emotion: Optional[str] = None
    importance: int = 1  # 1-10 scale
    tags: List[str] = None
    file_paths: List[str] = None
    urls: List[str] = None
    deliverables: List[str] = None
    user_feedback: Optional[str] = None
    # Enhanced progress tracking fields
    project_context: Optional[str] = None
    task_details: Optional[str] = None
    specific_actions: List[str] = None
    measurable_outcomes: Dict[str, Any] = None
    next_steps: List[str] = None
    skills_applied: List[str] = None
    tools_used: List[str] = None
    time_spent: Optional[float] = None
    progress_percentage: Optional[float] = None
    challenges_encountered: List[str] = None
    solutions_implemented: List[str] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}
        if self.tags is None:
            self.tags = []
        if self.file_paths is None:
            self.file_paths = []
        if self.urls is None:
            self.urls = []
        if self.deliverables is None:
            self.deliverables = []
        if self.specific_actions is None:
            self.specific_actions = []
        if self.measurable_outcomes is None:
            self.measurable_outcomes = {}
        if self.next_steps is None:
            self.next_steps = []
        if self.skills_applied is None:
            self.skills_applied = []
        if self.tools_used is None:
            self.tools_used = []
        if self.challenges_encountered is None:
            self.challenges_encountered = []
        if self.solutions_implemented is None:
            self.solutions_implemented = []
        if not self.timestamp:
            self.timestamp = datetime.now().isoformat()
        if not self.id:
            self.id = f"{self.entry_type.value}_{int(datetime.now().timestamp() * 1000)}"


class JournalingSystem:
    """
    Comprehensive journaling and feedback system for the autonomous agent.
    Provides natural language logging, user interface, and interactive feedback.
    """
    
    def __init__(self, config: Config, memory_system: MemorySystem):
        self.config = config
        self.memory_system = memory_system
        self.logger = logging.getLogger(__name__)
        
        # Setup data directories
        self.data_dir = Path("data/journal")
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        # Database for journal entries
        self.journal_db = self.data_dir / "journal.db"
        
        # File-based logging with weekly organization
        self.journal_file = self.data_dir / "agent_journal.yaml"
        self.weekly_log_dir = self.data_dir / "weekly_logs"
        self.weekly_log_dir.mkdir(exist_ok=True)
        self.archived_weeks_dir = self.data_dir / "archived_weeks"
        self.archived_weeks_dir.mkdir(exist_ok=True)
        
        # WebSocket server for real-time communication
        self.websocket_port = getattr(config.agent, 'websocket_port', 8765)
        self.websocket_server = None
        self.connected_clients = set()
        
        # Message queue for user interactions
        self.message_queue = asyncio.Queue()
        self.user_input_handlers: List[Callable] = []
        
        # Initialize systems
        self._initialize_database()
        
        # Initialize enhanced WebSocket dashboard
        self.enhanced_dashboard = None
        try:
            self.enhanced_dashboard = EnhancedWebSocketDashboard(port=8765)
            self.logger.info("✅ Enhanced WebSocket Dashboard initialized")
            self.use_enhanced_dashboard = True
        except Exception as e:
            self.logger.warning(f"Enhanced dashboard failed, trying enhanced monitoring: {e}")
            self.enhanced_dashboard = None
            self.use_enhanced_dashboard = False
        
        # Initialize enhanced monitoring system as backup
        if not self.use_enhanced_dashboard:
            try:
                self.enhanced_monitor = EnhancedMonitoringSystem(config)
                self.enhanced_monitor.start_monitoring()
                self.logger.info("✅ Enhanced monitoring system active")
                self.use_legacy_dashboard = False
            except Exception as e:
                self.logger.warning(f"Enhanced monitoring failed, using legacy: {e}")
                self.enhanced_monitor = None
                self.use_legacy_dashboard = True
        
        # Keep legacy WebSocket for backward compatibility (only if both enhanced systems failed)
        if not self.use_enhanced_dashboard and self.use_legacy_dashboard and WEBSOCKETS_AVAILABLE:
            self._start_websocket_server()
            self._setup_and_launch_dashboard()
        elif not self.use_enhanced_dashboard and self.use_legacy_dashboard:
            self.logger.warning("All dashboard systems unavailable")
        
        dashboard_type = "Enhanced WebSocket Dashboard" if self.use_enhanced_dashboard else "Enhanced Monitoring" if not self.use_legacy_dashboard else "Legacy WebSocket"
        self.logger.info(f"Journaling System initialized with {dashboard_type}")
    
    def _initialize_database(self):
        """Initialize SQLite database for journal entries"""
        try:
            with sqlite3.connect(self.journal_db) as conn:
                conn.execute('''
                    CREATE TABLE IF NOT EXISTS journal_entries (
                        id TEXT PRIMARY KEY,
                        timestamp TEXT NOT NULL,
                        entry_type TEXT NOT NULL,
                        title TEXT NOT NULL,
                        content TEXT NOT NULL,
                        metadata TEXT,
                        emotion TEXT,
                        importance INTEGER DEFAULT 1,
                        tags TEXT,
                        file_paths TEXT,
                        urls TEXT,
                        deliverables TEXT,
                        user_feedback TEXT,
                        created_at TEXT NOT NULL
                    )
                ''')
                
                conn.execute('''
                    CREATE INDEX IF NOT EXISTS idx_journal_timestamp 
                    ON journal_entries(timestamp)
                ''')
                
                conn.execute('''
                    CREATE INDEX IF NOT EXISTS idx_journal_type 
                    ON journal_entries(entry_type)
                ''')
                
                conn.execute('''
                    CREATE INDEX IF NOT EXISTS idx_journal_importance 
                    ON journal_entries(importance)
                ''')
        
        except Exception as e:
            self.logger.error(f"Failed to initialize journal database: {e}")
            raise
    
    def _start_websocket_server(self):
        """Start WebSocket server for real-time communication"""
        if not WEBSOCKETS_AVAILABLE:
            self.logger.debug("Cannot start WebSocket server - websockets module not available")
            return
            
        def run_server():
            try:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                
                async def handle_client(websocket, path=None):
                    self.connected_clients.add(websocket)
                    self.logger.info(f"Client connected: {websocket.remote_address}")
                    
                    try:
                        await websocket.send(json.dumps({
                            'type': 'connection_established',
                            'message': 'Connected to autonomous agent',
                            'timestamp': datetime.now().isoformat()
                        }))
                        
                        async for message in websocket:
                            try:
                                data = json.loads(message)
                                await self._handle_websocket_message(websocket, data)
                            except json.JSONDecodeError:
                                await websocket.send(json.dumps({
                                    'type': 'error',
                                    'message': 'Invalid JSON format'
                                }))
                    
                    except websockets.exceptions.ConnectionClosed:
                        pass
                    finally:
                        self.connected_clients.discard(websocket)
                        self.logger.info(f"Client disconnected: {websocket.remote_address}")
                
                async def start_server():
                    server = await websockets.serve(
                        handle_client, "localhost", self.websocket_port
                    )
                    self.logger.info(f"WebSocket server started on port {self.websocket_port}")
                    await server.wait_closed()
                
                loop.run_until_complete(start_server())
                
            except Exception as e:
                self.logger.debug(f"WebSocket server could not start: {e}")
        
        # Start server in separate thread
        try:
            server_thread = threading.Thread(target=run_server, daemon=True)
            server_thread.start()
        except Exception as e:
            self.logger.debug(f"Could not start WebSocket server thread: {e}")
    
    async def _handle_websocket_message(self, websocket, data: Dict[str, Any]):
        """Handle incoming WebSocket messages"""
        try:
            message_type = data.get('type', 'unknown')
            
            if message_type == 'user_input':
                # Handle user input during autonomous operation
                user_message = data.get('message', '')
                await self.message_queue.put({
                    'type': 'user_input',
                    'message': user_message,
                    'timestamp': datetime.now().isoformat(),
                    'websocket': websocket
                })
                
                # Notify input handlers
                for handler in self.user_input_handlers:
                    try:
                        handler(user_message)
                    except Exception as e:
                        self.logger.error(f"Error in user input handler: {e}")
            
            elif message_type == 'get_recent_entries':
                # Send recent journal entries
                limit = data.get('limit', 20)
                entries = self.get_recent_entries(limit)
                await websocket.send(json.dumps({
                    'type': 'journal_entries',
                    'entries': [asdict(entry) for entry in entries]
                }))
            
            elif message_type == 'pause_agent':
                # Handle pause request
                await self.message_queue.put({
                    'type': 'control',
                    'action': 'pause',
                    'timestamp': datetime.now().isoformat()
                })
            
            elif message_type == 'resume_agent':
                # Handle resume request
                await self.message_queue.put({
                    'type': 'control',
                    'action': 'resume',
                    'timestamp': datetime.now().isoformat()
                })
            
        except Exception as e:
            self.logger.error(f"Error handling WebSocket message: {e}")
            await websocket.send(json.dumps({
                'type': 'error',
                'message': f'Error processing message: {str(e)}'
            }))
    
    def log_journal_entry(self, entry: JournalEntry) -> bool:
        """Log a journal entry to all output channels"""
        try:
            # Save to database
            self._save_to_database(entry)
            
            # Save to YAML file
            self._save_to_yaml_log(entry)
            
            # Send to Notes app (macOS integration)
            self._save_to_notes_app(entry)
            
            # Send to enhanced WebSocket dashboard first (priority)
            if self.enhanced_dashboard:
                self.enhanced_dashboard.process_journal_entry(entry)
            
            # Send to enhanced monitoring system as backup
            elif hasattr(self, 'enhanced_monitor') and self.enhanced_monitor:
                self._send_to_enhanced_monitor(entry)
            
            # Send real-time update to connected clients (legacy WebSocket)
            self._broadcast_to_websockets(entry)
            
            # Show system notification for important entries
            if entry.importance >= 7:
                self._show_system_notification(entry)
            
            # Log to console
            self._log_to_console(entry)
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to log journal entry: {e}")
            return False
    
    def _save_to_database(self, entry: JournalEntry):
        """Save journal entry to SQLite database"""
        with sqlite3.connect(self.journal_db) as conn:
            conn.execute('''
                INSERT OR REPLACE INTO journal_entries
                (id, timestamp, entry_type, title, content, metadata, emotion, importance, 
                 tags, file_paths, urls, deliverables, user_feedback, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                entry.id,
                entry.timestamp,
                entry.entry_type.value,
                entry.title,
                entry.content,
                json.dumps(entry.metadata),
                entry.emotion,
                entry.importance,
                json.dumps(entry.tags),
                json.dumps(entry.file_paths),
                json.dumps(entry.urls),
                json.dumps(entry.deliverables),
                entry.user_feedback,
                datetime.now().isoformat()
            ))
    
    def _save_to_yaml_log(self, entry: JournalEntry):
        """Save journal entry to YAML file with weekly organization"""
        try:
            # Get current week info
            current_date = datetime.now()
            week_start = current_date - timedelta(days=current_date.weekday())  # Monday
            week_end = week_start + timedelta(days=6)  # Sunday
            week_filename = f"week_{week_start.strftime('%Y-%m-%d')}_to_{week_end.strftime('%Y-%m-%d')}.yaml"
            
            # Current weekly file path
            current_weekly_file = self.weekly_log_dir / week_filename
            
            # Load existing weekly entries
            weekly_entries = []
            week_metadata = {
                'week_start': week_start.strftime('%Y-%m-%d'),
                'week_end': week_end.strftime('%Y-%m-%d'),
                'week_number': current_date.isocalendar()[1],
                'year': current_date.year
            }
            
            if current_weekly_file.exists():
                with open(current_weekly_file, 'r') as f:
                    data = yaml.safe_load(f) or {}
                    weekly_entries = data.get('entries', [])
                    week_metadata = data.get('metadata', week_metadata)
            
            # Convert entry to dict with proper enum handling
            entry_dict = asdict(entry)
            entry_dict['entry_type'] = entry.entry_type.value  # Convert enum to string
            weekly_entries.append(entry_dict)
            
            # Save to current weekly file
            weekly_data = {
                'metadata': week_metadata,
                'summary': {
                    'total_entries': len(weekly_entries),
                    'entry_types': self._get_entry_type_counts(weekly_entries),
                    'last_updated': datetime.now().isoformat()
                },
                'entries': weekly_entries
            }
            
            with open(current_weekly_file, 'w') as f:
                yaml.dump(weekly_data, f, default_flow_style=False)
            
            # Also update the main journal file with recent entries (last 50)
            entries = []
            if self.journal_file.exists():
                with open(self.journal_file, 'r') as f:
                    data = yaml.safe_load(f) or {}
                    entries = data.get('entries', [])
            
            entries.append(entry_dict)
            
            # Keep only recent entries in main file (last 50)
            if len(entries) > 50:
                entries = entries[-50:]
            
            # Save to main file
            with open(self.journal_file, 'w') as f:
                yaml.dump({'entries': entries}, f, default_flow_style=False)
            
            # Check if we need to archive old weeks (archive weeks older than 4 weeks)
            self._archive_old_weeks()
                
        except Exception as e:
            self.logger.error(f"Error saving to YAML log: {e}")
    
    def _get_entry_type_counts(self, entries: List[Dict]) -> Dict[str, int]:
        """Get count of each entry type in the entries list"""
        counts = {}
        for entry in entries:
            entry_type = entry.get('entry_type', 'unknown')
            counts[entry_type] = counts.get(entry_type, 0) + 1
        return counts
    
    def _archive_old_weeks(self):
        """Archive weekly log files older than 4 weeks"""
        try:
            current_date = datetime.now()
            cutoff_date = current_date - timedelta(weeks=4)
            
            # Check all weekly log files
            for weekly_file in self.weekly_log_dir.glob("week_*.yaml"):
                try:
                    # Extract date from filename
                    filename = weekly_file.stem
                    date_part = filename.split('_')[1]  # Extract date from "week_YYYY-MM-DD_to_..."
                    file_date = datetime.strptime(date_part, '%Y-%m-%d')
                    
                    # Archive if older than cutoff
                    if file_date < cutoff_date:
                        archive_path = self.archived_weeks_dir / weekly_file.name
                        weekly_file.rename(archive_path)
                        self.logger.info(f"Archived old weekly log: {weekly_file.name}")
                        
                except (ValueError, IndexError) as e:
                    self.logger.debug(f"Could not parse date from {weekly_file.name}: {e}")
                    continue
                    
        except Exception as e:
            self.logger.debug(f"Error archiving old weeks: {e}")
    
    def _setup_and_launch_dashboard(self):
        """Generate dashboard and auto-launch in browser"""
        try:
            # Generate the latest dashboard
            dashboard_path = self.save_dashboard_to_file()
            
            # Add startup message to welcome users
            startup_entry = JournalEntry(
                entry_type=JournalEntryType.AWAKENING,
                title="🌐 Dashboard Ready - Real-time Monitoring Active",
                content=f"My web dashboard is now live and ready for real-time monitoring! You can access it at file://{Path(dashboard_path).absolute()} or it should open automatically in your browser. All my thoughts, decisions, and activities will stream live to this interface.",
                emotion="excited",
                importance=7,
                tags=['dashboard', 'real-time', 'monitoring', 'web-interface'],
                urls=[f"file://{Path(dashboard_path).absolute()}"]
            )
            
            # Use threading to avoid blocking the initialization
            import threading
            def launch_dashboard():
                try:
                    import time
                    time.sleep(2)  # Give WebSocket server time to start
                    
                    # Log the startup entry after dashboard is ready
                    self.log_journal_entry(startup_entry)
                    
                    # Auto-open dashboard in default browser
                    import webbrowser
                    dashboard_url = f"file://{Path(dashboard_path).absolute()}"
                    webbrowser.open(dashboard_url)
                    
                    self.logger.info(f"🌐 Dashboard launched: {dashboard_url}")
                    
                except Exception as e:
                    self.logger.debug(f"Could not auto-launch dashboard: {e}")
            
            # Launch in background thread
            launch_thread = threading.Thread(target=launch_dashboard, daemon=True)
            launch_thread.start()
            
        except Exception as e:
            self.logger.debug(f"Error setting up dashboard: {e}")
    
    def _save_to_notes_app(self, entry: JournalEntry):
        """Save journal entry to macOS Notes app with weekly organization"""
        try:
            # Get current week info
            current_date = datetime.now()
            week_start = current_date - timedelta(days=current_date.weekday())  # Monday
            week_end = week_start + timedelta(days=6)  # Sunday
            week_title = f"Agent Journal - Week {week_start.strftime('%Y-%m-%d')} to {week_end.strftime('%Y-%m-%d')}"
            
            # Format entry for appending
            entry_content = f"""
{'=' * 50}
{entry.timestamp} | {entry.entry_type.value.upper()} | {entry.emotion or 'neutral'} | ⭐{entry.importance}

{entry.title}
{'-' * len(entry.title)}

{entry.content}

{f'🏷️  Tags: {", ".join(entry.tags)}' if entry.tags else ''}
{f'📁 Files: {", ".join(entry.file_paths)}' if entry.file_paths else ''}
{f'🔗 URLs: {", ".join(entry.urls)}' if entry.urls else ''}
{f'📦 Deliverables: {", ".join(entry.deliverables)}' if entry.deliverables else ''}

"""
            
            # Prepare content for AppleScript (handle quotes and newlines)
            safe_content = entry_content.replace('"', "'").replace('\n', ' | ')
            week_start_str = week_start.strftime('%Y-%m-%d')
            week_formatted = f"{week_start.strftime('%B %d, %Y')} - {week_end.strftime('%B %d, %Y')}"
            separator_line = "=" * 60
            
            # Create AppleScript to handle folder creation and note management
            applescript = f'''
            tell application "Notes"
                tell account "iCloud"
                    -- Create "Agent Journals" folder if it doesn't exist
                    try
                        set agentFolder to folder "Agent Journals"
                    on error
                        set agentFolder to make new folder with properties {{name:"Agent Journals"}}
                    end try
                    
                    -- Look for existing weekly note
                    set weeklyNote to missing value
                    repeat with currentNote in notes of agentFolder
                        if name of currentNote starts with "Agent Journal - Week {week_start_str}" then
                            set weeklyNote to currentNote
                            exit repeat
                        end if
                    end repeat
                    
                    -- Create new weekly note if it doesn't exist
                    if weeklyNote is missing value then
                        set weekHeader to "🤖 AUTONOMOUS AGENT WEEKLY JOURNAL" & return
                        set weekHeader to weekHeader & "Week: {week_formatted}" & return
                        set weekHeader to weekHeader & "{separator_line}" & return & return
                        set weeklyNote to make new note at agentFolder with properties {{name:"{week_title}", body:weekHeader}}
                    end if
                    
                    -- Append new entry to weekly note
                    set currentBody to body of weeklyNote
                    set newEntry to "{safe_content}" & return
                    set body of weeklyNote to currentBody & newEntry
                end tell
            end tell
            '''
            
            subprocess.run(['osascript', '-e', applescript], 
                         capture_output=True, text=True, timeout=15)
            
        except Exception as e:
            self.logger.debug(f"Could not save to Notes app: {e}")
    
    def _send_to_enhanced_monitor(self, entry: JournalEntry):
        """Send journal entry to enhanced monitoring system"""
        try:
            # Convert journal entry to agent event
            event_type_mapping = {
                JournalEntryType.AWAKENING: EventType.STATUS_CHANGE,
                JournalEntryType.DECISION: EventType.DECISION_MADE,
                JournalEntryType.ACTION: EventType.ACTION_START,
                JournalEntryType.LEARNING: EventType.LEARNING,
                JournalEntryType.REFLECTION: EventType.LEARNING,
                JournalEntryType.EXCITEMENT: EventType.MILESTONE,
                JournalEntryType.CONCERN: EventType.ERROR,
                JournalEntryType.DISCOVERY: EventType.MILESTONE,
                JournalEntryType.GOAL_UPDATE: EventType.STATUS_CHANGE,
                JournalEntryType.USER_INTERACTION: EventType.USER_INTERACTION,
                JournalEntryType.ERROR_ENCOUNTERED: EventType.ERROR,
                JournalEntryType.PROBLEM_SOLVED: EventType.ACTION_COMPLETE,
                JournalEntryType.TASK_COMPLETION: EventType.ACTION_COMPLETE,
            }
            
            # Determine status based on content
            status = "info"
            if entry.entry_type in [JournalEntryType.ERROR_ENCOUNTERED, JournalEntryType.CONCERN]:
                status = "error"
            elif entry.entry_type in [JournalEntryType.PROBLEM_SOLVED, JournalEntryType.TASK_COMPLETION]:
                status = "success"
            elif entry.entry_type == JournalEntryType.EXCITEMENT:
                status = "success"
            
            # Create agent event
            agent_event = AgentEvent(
                id=entry.id,
                type=event_type_mapping.get(entry.entry_type, EventType.STATUS_CHANGE),
                title=entry.title,
                description=entry.content[:200] + "..." if len(entry.content) > 200 else entry.content,
                timestamp=entry.timestamp.timestamp() if entry.timestamp else time.time(),
                importance=entry.importance,
                category=entry.entry_type.value,
                data={
                    'emotion': entry.emotion,
                    'tags': entry.tags,
                    'file_paths': entry.file_paths,
                    'urls': entry.urls,
                    'metadata': entry.metadata
                },
                status=status
            )
            
            # Send to enhanced monitor
            self.enhanced_monitor.log_event(agent_event)
            
        except Exception as e:
            self.logger.debug(f"Could not send to enhanced monitor: {e}")
    
    def _broadcast_to_websockets(self, entry: JournalEntry):
        """Broadcast journal entry to connected WebSocket clients"""
        if not self.connected_clients:
            return
        
        message = json.dumps({
            'type': 'new_journal_entry',
            'entry': asdict(entry),
            'timestamp': datetime.now().isoformat()
        })
        
        # Send to all connected clients
        if self.connected_clients:
            try:
                # Create tasks for sending to all clients
                async def send_to_clients():
                    disconnected = set()
                    for client in self.connected_clients:
                        try:
                            await client.send(message)
                        except Exception:
                            disconnected.add(client)
                    
                    # Remove disconnected clients
                    self.connected_clients -= disconnected
                
                # Try to get current event loop, create one if none exists
                try:
                    loop = asyncio.get_event_loop()
                    if loop.is_running():
                        asyncio.create_task(send_to_clients())
                    else:
                        loop.run_until_complete(send_to_clients())
                except RuntimeError:
                    # No event loop, skip WebSocket broadcast
                    pass
                    
            except Exception as e:
                self.logger.debug(f"Could not broadcast to WebSocket clients: {e}")
    
    def _show_system_notification(self, entry: JournalEntry):
        """Show macOS system notification for important entries"""
        try:
            applescript = f'''
            display notification "{entry.content[:100]}..." with title "Agent Journal: {entry.title}" subtitle "{entry.entry_type.value.title()}"
            '''
            
            subprocess.run(['osascript', '-e', applescript], 
                         capture_output=True, text=True, timeout=5)
            
        except Exception as e:
            self.logger.debug(f"Could not show system notification: {e}")
    
    def _log_to_console(self, entry: JournalEntry):
        """Log journal entry to console"""
        emotion_emoji = {
            'excited': '🎉',
            'curious': '🤔',
            'focused': '🎯',
            'concerned': '😟',
            'satisfied': '😊',
            'confused': '😕',
            'determined': '💪'
        }.get(entry.emotion, '📝')
        
        importance_indicator = '⭐' * min(entry.importance, 5)
        
        self.logger.info(
            f"{emotion_emoji} {entry.entry_type.value.upper()}: {entry.title} {importance_indicator}"
        )
        self.logger.info(f"   {entry.content}")
        
        if entry.file_paths:
            self.logger.info(f"   📁 Files: {', '.join(entry.file_paths)}")
        if entry.urls:
            self.logger.info(f"   🔗 URLs: {', '.join(entry.urls)}")
        if entry.deliverables:
            self.logger.info(f"   📦 Deliverables: {', '.join(entry.deliverables)}")
    
    def get_recent_entries(self, limit: int = 20, entry_type: Optional[JournalEntryType] = None) -> List[JournalEntry]:
        """Get recent journal entries"""
        try:
            query = '''
                SELECT * FROM journal_entries
                WHERE created_at >= datetime('now', '-7 days')
            '''
            params = []
            
            if entry_type:
                query += ' AND entry_type = ?'
                params.append(entry_type.value)
            
            query += ' ORDER BY timestamp DESC LIMIT ?'
            params.append(limit)
            
            entries = []
            with sqlite3.connect(self.journal_db) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.execute(query, params)
                
                for row in cursor:
                    entry = JournalEntry(
                        id=row['id'],
                        timestamp=row['timestamp'],
                        entry_type=JournalEntryType(row['entry_type']),
                        title=row['title'],
                        content=row['content'],
                        metadata=json.loads(row['metadata'] or '{}'),
                        emotion=row['emotion'],
                        importance=row['importance'],
                        tags=json.loads(row['tags'] or '[]'),
                        file_paths=json.loads(row['file_paths'] or '[]'),
                        urls=json.loads(row['urls'] or '[]'),
                        deliverables=json.loads(row['deliverables'] or '[]'),
                        user_feedback=row['user_feedback']
                    )
                    entries.append(entry)
            
            return entries
            
        except Exception as e:
            self.logger.error(f"Error getting recent entries: {e}")
            return []
    
    def register_user_input_handler(self, handler: Callable[[str], None]):
        """Register a handler for user input"""
        self.user_input_handlers.append(handler)
    
    def generate_html_dashboard(self) -> str:
        """Generate HTML dashboard for viewing journal entries"""
        entries = self.get_recent_entries(limit=50)
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Autonomous Agent Journal</title>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <style>
                body {{ 
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', system-ui, sans-serif;
                    margin: 0; padding: 20px; background: #f5f5f7; 
                }}
                .container {{ max-width: 1200px; margin: 0 auto; }}
                .header {{ 
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white; padding: 20px; border-radius: 12px; margin-bottom: 20px;
                }}
                .controls {{ 
                    display: flex; gap: 10px; margin-bottom: 20px; 
                }}
                .btn {{ 
                    background: #007AFF; color: white; border: none; padding: 10px 20px;
                    border-radius: 8px; cursor: pointer; font-size: 14px;
                }}
                .btn:hover {{ background: #0056b3; }}
                .entry {{ 
                    background: white; border-radius: 12px; padding: 20px; margin-bottom: 15px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.1); transition: transform 0.2s;
                }}
                .entry:hover {{ transform: translateY(-2px); }}
                .entry-header {{ 
                    display: flex; justify-content: between; align-items: center; margin-bottom: 10px;
                }}
                .entry-type {{ 
                    background: #e3f2fd; color: #1976d2; padding: 4px 12px;
                    border-radius: 20px; font-size: 12px; font-weight: 600;
                }}
                .importance {{ 
                    color: #ff9800; font-size: 14px;
                }}
                .timestamp {{ 
                    color: #666; font-size: 14px;
                }}
                .content {{ 
                    line-height: 1.6; margin: 10px 0;
                }}
                .metadata {{ 
                    font-size: 14px; color: #666; margin-top: 10px;
                }}
                .files, .urls, .deliverables {{ 
                    margin: 5px 0;
                }}
                .files a, .urls a {{ 
                    color: #007AFF; text-decoration: none;
                }}
                .emotion {{ 
                    display: inline-block; padding: 4px 8px; background: #f0f0f0;
                    border-radius: 12px; font-size: 12px; margin-left: 10px;
                }}
                #status {{ 
                    padding: 15px; border-radius: 8px; margin-bottom: 20px;
                    display: flex; align-items: center; font-weight: 600;
                }}
                .connected {{ 
                    background: linear-gradient(135deg, #e8f5e8 0%, #c8e6c9 100%); 
                    color: #2e7d32; border: 2px solid #4caf50;
                }}
                .disconnected {{ 
                    background: linear-gradient(135deg, #ffebee 0%, #ffcdd2 100%); 
                    color: #c62828; border: 2px solid #f44336;
                }}
                .pulse {{ 
                    animation: pulse 2s infinite;
                }}
                @keyframes pulse {{
                    0% {{ opacity: 1; }}
                    50% {{ opacity: 0.7; }}
                    100% {{ opacity: 1; }}
                }}
                .status-indicator {{
                    width: 12px; height: 12px; border-radius: 50%;
                    margin-right: 10px; display: inline-block;
                }}
                .live-indicator {{
                    background: #4caf50; animation: pulse 1s infinite;
                }}
                .offline-indicator {{
                    background: #f44336;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🤖 Autonomous Agent Journal</h1>
                    <p>Real-time insights into agent thoughts, actions, and learning</p>
                </div>
                
                <div id="status" class="disconnected">
                    <span id="status-indicator" class="status-indicator offline-indicator"></span>
                    <div>
                        <strong>🔴 LIVE STREAM:</strong> <span id="connection-status">Connecting to agent...</span>
                        <br><small id="connection-details">WebSocket connecting to localhost:{self.websocket_port}</small>
                    </div>
                </div>
                
                <div class="controls">
                    <button class="btn" onclick="pauseAgent()">Pause Agent</button>
                    <button class="btn" onclick="resumeAgent()">Resume Agent</button>
                    <button class="btn" onclick="refreshEntries()">Refresh</button>
                    <input type="text" id="userInput" placeholder="Send message to agent..." style="flex: 1; padding: 10px; border: 1px solid #ccc; border-radius: 8px;">
                    <button class="btn" onclick="sendUserInput()">Send</button>
                </div>
                
                <div id="entries">
        """
        
        for entry in entries:
            importance_stars = "⭐" * min(entry.importance, 5)
            emotion_display = f'<span class="emotion">{entry.emotion}</span>' if entry.emotion else ''
            
            files_html = ""
            if entry.file_paths:
                files_html = f'<div class="files">📁 Files: {", ".join([f"<code>{f}</code>" for f in entry.file_paths])}</div>'
            
            urls_html = ""  
            if entry.urls:
                url_links = [f'<a href="{u}" target="_blank">{u}</a>' for u in entry.urls]
                urls_html = f'<div class="urls">🔗 URLs: {", ".join(url_links)}</div>'
            
            deliverables_html = ""
            if entry.deliverables:
                deliverables_html = f'<div class="deliverables">📦 Deliverables: {", ".join([f"<code>{d}</code>" for d in entry.deliverables])}</div>'
            
            html += f"""
                    <div class="entry">
                        <div class="entry-header">
                            <div>
                                <span class="entry-type">{entry.entry_type.value.upper()}</span>
                                {emotion_display}
                                <span class="importance">{importance_stars}</span>
                            </div>
                            <div class="timestamp">{entry.timestamp}</div>
                        </div>
                        <h3>{entry.title}</h3>
                        <div class="content">{entry.content}</div>
                        <div class="metadata">
                            {files_html}
                            {urls_html}
                            {deliverables_html}
                        </div>
                    </div>
            """
        
        html += f"""
                </div>
            </div>
            
            <script>
                let ws = null;
                let retryCount = 0;
                let heartbeatInterval = null;
                let maxRetries = 10;
                let isConnecting = false;
                
                function connect() {{
                    // Prevent multiple simultaneous connection attempts
                    if (isConnecting) return;
                    isConnecting = true;
                    
                    // Close existing connection if any
                    if (ws && ws.readyState === WebSocket.OPEN) {{
                        ws.close();
                    }}
                    
                    ws = new WebSocket('ws://localhost:{self.websocket_port}');
                    
                    ws.onopen = function() {{
                        console.log('WebSocket connected successfully');
                        document.getElementById('connection-status').innerHTML = '<strong>🟢 LIVE - Real-time streaming active</strong>';
                        document.getElementById('connection-details').textContent = 'Receiving live updates from autonomous agent';
                        document.getElementById('status').className = 'connected pulse';
                        document.getElementById('status-indicator').className = 'status-indicator live-indicator';
                        
                        // Reset retry count on successful connection
                        retryCount = 0;
                        isConnecting = false;
                        
                        // Start heartbeat
                        if (heartbeatInterval) clearInterval(heartbeatInterval);
                        heartbeatInterval = setInterval(() => {{
                            if (ws && ws.readyState === WebSocket.OPEN) {{
                                ws.send(JSON.stringify({{type: 'ping'}}));
                            }}
                        }}, 30000); // Every 30 seconds
                        
                        // Request recent entries on connection
                        ws.send(JSON.stringify({{type: 'get_recent_entries', limit: 20}}));
                    }};
                    
                    ws.onmessage = function(event) {{
                        try {{
                            const data = JSON.parse(event.data);
                            console.log('Received WebSocket message:', data.type);
                            
                            if (data.type === 'new_journal_entry') {{
                                addNewEntry(data.entry);
                            }} else if (data.type === 'journal_entries') {{
                                // Handle batch entries on reconnect
                                refreshEntriesFromData(data.entries);
                            }} else if (data.type === 'pong' || data.type === 'heartbeat') {{
                                // Heartbeat response - connection is alive
                                console.log('Heartbeat received');
                            }}
                        }} catch (error) {{
                            console.error('Error parsing WebSocket message:', error);
                        }}
                    }};
                    
                    ws.onclose = function(event) {{
                        console.log('WebSocket connection closed:', event.code, event.reason);
                        isConnecting = false;
                        
                        // Clear heartbeat
                        if (heartbeatInterval) {{
                            clearInterval(heartbeatInterval);
                            heartbeatInterval = null;
                        }}
                        
                        document.getElementById('connection-status').innerHTML = '<strong>🔴 DISCONNECTED - Attempting to reconnect...</strong>';
                        document.getElementById('status').className = 'disconnected';
                        document.getElementById('status-indicator').className = 'status-indicator offline-indicator';
                        
                        // Exponential backoff reconnection with max retries
                        if (retryCount < maxRetries) {{
                            retryCount++;
                            const delay = Math.min(1000 * Math.pow(2, retryCount), 30000); // Max 30 seconds
                            document.getElementById('connection-details').textContent = `Connection lost. Retry ${{retryCount}}/${{maxRetries}} in ${{Math.round(delay/1000)}}s...`;
                            setTimeout(connect, delay);
                        }} else {{
                            document.getElementById('connection-status').innerHTML = '<strong>❌ CONNECTION FAILED - Manual refresh required</strong>';
                            document.getElementById('connection-details').textContent = 'Max retries exceeded. Please refresh the page.';
                        }}
                    }};
                    
                    ws.onerror = function(error) {{
                        console.error('WebSocket error:', error);
                        isConnecting = false;
                        document.getElementById('connection-status').innerHTML = '<strong>⚠️ ERROR - Connection failed</strong>';
                        document.getElementById('connection-details').textContent = 'WebSocket connection error occurred';
                    }};
                }}
                
                function addNewEntry(entry) {{
                    // Add new entry to top of list
                    const entriesDiv = document.getElementById('entries');
                    const newEntryHTML = createEntryHTML(entry);
                    entriesDiv.insertAdjacentHTML('afterbegin', newEntryHTML);
                }}
                
                function createEntryHTML(entry) {{
                    const importanceStars = '⭐'.repeat(Math.min(entry.importance, 5));
                    const emotionDisplay = entry.emotion ? `<span class="emotion">${{entry.emotion}}</span>` : '';
                    
                    return `
                        <div class="entry">
                            <div class="entry-header">
                                <div>
                                    <span class="entry-type">${{entry.entry_type.toUpperCase()}}</span>
                                    ${{emotionDisplay}}
                                    <span class="importance">${{importanceStars}}</span>
                                </div>
                                <div class="timestamp">${{entry.timestamp}}</div>
                            </div>
                            <h3>${{entry.title}}</h3>
                            <div class="content">${{entry.content}}</div>
                        </div>
                    `;
                }}
                
                function pauseAgent() {{
                    if (ws) {{
                        ws.send(JSON.stringify({{'type': 'pause_agent'}}));
                    }}
                }}
                
                function resumeAgent() {{
                    if (ws) {{
                        ws.send(JSON.stringify({{'type': 'resume_agent'}}));
                    }}
                }}
                
                function refreshEntries() {{
                    if (ws) {{
                        ws.send(JSON.stringify({{'type': 'get_recent_entries', 'limit': 50}}));
                    }}
                }}
                
                function sendUserInput() {{
                    const input = document.getElementById('userInput');
                    const message = input.value.trim();
                    
                    if (message && ws) {{
                        ws.send(JSON.stringify({{'type': 'user_input', 'message': message}}));
                        input.value = '';
                    }}
                }}
                
                // Enter key sends message
                document.getElementById('userInput').addEventListener('keypress', function(event) {{
                    if (event.key === 'Enter') {{
                        sendUserInput();
                    }}
                }});
                
                // Connect on page load
                connect();
            </script>
        </body>
        </html>
        """
        
        return html
    
    def save_dashboard_to_file(self) -> str:
        """Save HTML dashboard to file and return path"""
        dashboard_html = self.generate_html_dashboard()
        dashboard_path = self.data_dir / "dashboard.html"
        
        with open(dashboard_path, 'w') as f:
            f.write(dashboard_html)
        
        return str(dashboard_path)
    
    def log_project_start(self, project_name: str, description: str, goals: List[str], 
                         estimated_duration: Optional[float] = None, **kwargs) -> None:
        """Log the start of a new project with specific details"""
        entry = JournalEntry(
            entry_type=JournalEntryType.PROJECT_START,
            title=f"🚀 Project Started: {project_name}",
            content=f"Beginning work on {project_name}. {description}",
            project_context=project_name,
            task_details=description,
            specific_actions=[f"Initialize project: {project_name}"],
            measurable_outcomes={"project_started": True, "goals_defined": len(goals)},
            next_steps=goals,
            time_spent=0.0,
            progress_percentage=0.0,
            importance=8,
            **kwargs
        )
        
        if estimated_duration:
            entry.metadata['estimated_duration'] = estimated_duration
        entry.metadata['project_goals'] = goals
        
        self.log_journal_entry(entry)
    
    def log_project_progress(self, project_name: str, actions_taken: List[str], 
                           outcomes: Dict[str, Any], next_steps: List[str],
                           progress_percent: float, time_spent: float = None,
                           challenges: List[str] = None, solutions: List[str] = None,
                           **kwargs) -> None:
        """Log meaningful progress on a project with specific metrics"""
        entry = JournalEntry(
            entry_type=JournalEntryType.PROJECT_PROGRESS,
            title=f"⚡ Progress Update: {project_name} ({progress_percent:.1f}% complete)",
            content=f"Made significant progress on {project_name}. Completed {len(actions_taken)} key actions with measurable outcomes.",
            project_context=project_name,
            specific_actions=actions_taken,
            measurable_outcomes=outcomes,
            next_steps=next_steps,
            progress_percentage=progress_percent,
            time_spent=time_spent,
            challenges_encountered=challenges or [],
            solutions_implemented=solutions or [],
            importance=7,
            **kwargs
        )
        
        # Add progress metadata
        entry.metadata.update({
            'progress_milestone': f"{progress_percent:.1f}%",
            'actions_completed': len(actions_taken),
            'outcomes_achieved': len(outcomes)
        })
        
        self.log_journal_entry(entry)
    
    def log_task_completion(self, task_name: str, project_context: str = None,
                          results: Dict[str, Any] = None, skills_used: List[str] = None,
                          tools_used: List[str] = None, time_spent: float = None,
                          **kwargs) -> None:
        """Log completion of a specific task with results and skills applied"""
        entry = JournalEntry(
            entry_type=JournalEntryType.TASK_COMPLETION,
            title=f"✅ Task Completed: {task_name}",
            content=f"Successfully completed {task_name}" + (f" as part of {project_context}" if project_context else ""),
            project_context=project_context,
            task_details=task_name,
            specific_actions=[f"Complete task: {task_name}"],
            measurable_outcomes=results or {"task_completed": True},
            skills_applied=skills_used or [],
            tools_used=tools_used or [],
            time_spent=time_spent,
            progress_percentage=100.0,
            importance=6,
            **kwargs
        )
        
        # Add completion metadata
        entry.metadata.update({
            'completion_status': 'success',
            'task_type': 'completion'
        })
        
        self.log_journal_entry(entry)
    
    def log_system_interaction(self, action: str, target: str, result: str,
                             tools_used: List[str], success: bool = True,
                             **kwargs) -> None:
        """Log specific system interactions with concrete details"""
        entry = JournalEntry(
            entry_type=JournalEntryType.SYSTEM_INTERACTION,
            title=f"🔧 System Interaction: {action} on {target}",
            content=f"Performed {action} on {target}. Result: {result}",
            specific_actions=[f"{action} on {target}"],
            measurable_outcomes={"success": success, "action_performed": action},
            tools_used=tools_used,
            importance=5,
            **kwargs
        )
        
        entry.metadata.update({
            'interaction_type': action,
            'target_system': target,
            'success_status': success
        })
        
        self.log_journal_entry(entry)
    
    def log_problem_solved(self, problem: str, solution: str, approach: List[str],
                          time_spent: float = None, skills_developed: List[str] = None,
                          **kwargs) -> None:
        """Log problem-solving activities with specific approaches and outcomes"""
        entry = JournalEntry(
            entry_type=JournalEntryType.PROBLEM_SOLVED,
            title=f"🧩 Problem Solved: {problem}",
            content=f"Successfully resolved: {problem}. Solution: {solution}",
            specific_actions=approach,
            measurable_outcomes={"problem_solved": True, "solution_found": solution},
            solutions_implemented=[solution],
            time_spent=time_spent,
            skills_applied=skills_developed or [],
            importance=8,
            **kwargs
        )
        
        entry.metadata.update({
            'problem_type': problem,
            'solution_approach': approach,
            'resolution_time': time_spent
        })
        
        self.log_journal_entry(entry)
    
    def log_code_modification(self, file_path: str, modification_type: str,
                            description: str, lines_changed: int = None,
                            functions_modified: List[str] = None, **kwargs) -> None:
        """Log specific code modifications with file details"""
        entry = JournalEntry(
            entry_type=JournalEntryType.CODE_MODIFICATION,
            title=f"💻 Code Modified: {file_path}",
            content=f"Applied {modification_type} to {file_path}. {description}",
            file_paths=[file_path],
            specific_actions=[f"{modification_type} in {file_path}"],
            measurable_outcomes={
                "file_modified": file_path,
                "modification_type": modification_type,
                "lines_changed": lines_changed or 0
            },
            tools_used=["code_editor", "file_system"],
            importance=6,
            **kwargs
        )
        
        if functions_modified:
            entry.metadata['functions_modified'] = functions_modified
        if lines_changed:
            entry.metadata['lines_changed'] = lines_changed
            
        self.log_journal_entry(entry)
    
    def log_performance_metric(self, metric_name: str, value: Any, context: str,
                             improvement: bool = None, benchmark: Any = None,
                             **kwargs) -> None:
        """Log performance metrics and improvements"""
        entry = JournalEntry(
            entry_type=JournalEntryType.PERFORMANCE_METRIC,
            title=f"📊 Performance Metric: {metric_name}",
            content=f"Measured {metric_name}: {value} in context of {context}",
            measurable_outcomes={
                metric_name: value,
                "context": context,
                "improvement": improvement,
                "benchmark": benchmark
            },
            importance=5,
            **kwargs
        )
        
        entry.metadata.update({
            'metric_type': metric_name,
            'measurement_value': value,
            'measurement_context': context
        })
        
        if improvement is not None:
            entry.metadata['performance_improvement'] = improvement
            
        self.log_journal_entry(entry)
    
    def log_research_findings(self, topic: str, findings: List[str], 
                            sources: List[str] = None, methodology: str = None,
                            **kwargs) -> None:
        """Log structured research findings with bullet points"""
        entry = JournalEntry(
            entry_type=JournalEntryType.RESEARCH,
            title=f"🔬 Research Findings: {topic}",
            content=f"Conducted research on {topic}. Key findings documented below.",
            specific_actions=[f"Research {topic}"],
            measurable_outcomes={"findings_count": len(findings), "topic": topic},
            importance=8,
            **kwargs
        )
        
        # Add findings as bullet points in metadata
        entry.metadata.update({
            'research_topic': topic,
            'findings': findings,
            'sources': sources or [],
            'methodology': methodology,
            'research_results': [{"topic": topic, "finding": finding} for finding in findings]
        })
        
        # Format content with bullet points
        bullet_content = f"Research on {topic}:\n\n"
        for finding in findings:
            bullet_content += f"• {finding}\n"
        
        if methodology:
            bullet_content += f"\nMethodology: {methodology}"
        if sources:
            bullet_content += f"\nSources: {', '.join(sources)}"
        
        entry.content = bullet_content
        self.log_journal_entry(entry)
    
    def log_analysis_results(self, subject: str, analysis_type: str,
                           key_insights: List[str], conclusions: List[str] = None,
                           data_points: Dict[str, Any] = None, **kwargs) -> None:
        """Log structured analysis with insights and conclusions"""
        entry = JournalEntry(
            entry_type=JournalEntryType.ANALYSIS,
            title=f"📊 Analysis Complete: {subject}",
            content=f"Completed {analysis_type} analysis of {subject}. Key insights identified.",
            specific_actions=[f"Analyze {subject}"],
            measurable_outcomes={
                "analysis_type": analysis_type,
                "insights_count": len(key_insights),
                "subject": subject
            },
            importance=7,
            **kwargs
        )
        
        # Structure the content with clear sections
        analysis_content = f"Analysis: {analysis_type} of {subject}\n\n"
        
        if key_insights:
            analysis_content += "📋 Key Insights:\n"
            for insight in key_insights:
                analysis_content += f"• {insight}\n"
        
        if conclusions:
            analysis_content += "\n🎯 Conclusions:\n"
            for conclusion in conclusions:
                analysis_content += f"• {conclusion}\n"
        
        if data_points:
            analysis_content += f"\n📊 Data Points:\n"
            for key, value in data_points.items():
                analysis_content += f"• {key}: {value}\n"
        
        entry.content = analysis_content
        entry.metadata.update({
            'analysis_subject': subject,
            'analysis_type': analysis_type,
            'key_insights': key_insights,
            'conclusions': conclusions or [],
            'data_points': data_points or {}
        })
        
        self.log_journal_entry(entry)
    
    def log_decision_with_reasoning(self, decision: str, reasoning: List[str],
                                  alternatives_considered: List[str] = None,
                                  expected_outcomes: List[str] = None,
                                  **kwargs) -> None:
        """Log decision with structured reasoning and alternatives"""
        entry = JournalEntry(
            entry_type=JournalEntryType.DECISION,
            title=f"🎯 Decision Made: {decision}",
            content=f"After careful consideration, decided to: {decision}",
            specific_actions=[f"Make decision: {decision}"],
            measurable_outcomes={"decision_made": decision},
            importance=8,
            **kwargs
        )
        
        # Structure decision content
        decision_content = f"Decision: {decision}\n\n"
        
        if reasoning:
            decision_content += "💭 Reasoning:\n"
            for reason in reasoning:
                decision_content += f"• {reason}\n"
        
        if alternatives_considered:
            decision_content += "\n🤔 Alternatives Considered:\n"
            for alternative in alternatives_considered:
                decision_content += f"• {alternative}\n"
        
        if expected_outcomes:
            decision_content += "\n🎯 Expected Outcomes:\n"
            for outcome in expected_outcomes:
                decision_content += f"• {outcome}\n"
        
        entry.content = decision_content
        entry.metadata.update({
            'decision': decision,
            'reasoning': reasoning,
            'alternatives_considered': alternatives_considered or [],
            'expected_outcomes': expected_outcomes or []
        })
        
        self.log_journal_entry(entry)
    
    def log_implementation_progress(self, feature: str, progress_details: List[str],
                                  current_progress: float, blockers: List[str] = None,
                                  next_actions: List[str] = None, **kwargs) -> None:
        """Log implementation progress with structured details"""
        entry = JournalEntry(
            entry_type=JournalEntryType.IMPLEMENTATION,
            title=f"⚙️ Implementation Progress: {feature} ({current_progress:.1f}%)",
            content=f"Making progress on {feature}. Current completion: {current_progress:.1f}%",
            progress_percentage=current_progress,
            specific_actions=[f"Implement {feature}"],
            next_steps=next_actions or [],
            challenges_encountered=blockers or [],
            measurable_outcomes={
                "feature": feature,
                "progress_percentage": current_progress,
                "details_count": len(progress_details)
            },
            importance=7,
            **kwargs
        )
        
        # Structure implementation content
        impl_content = f"Implementation: {feature} ({current_progress:.1f}% complete)\n\n"
        
        if progress_details:
            impl_content += "✅ Progress Details:\n"
            for detail in progress_details:
                impl_content += f"• {detail}\n"
        
        if blockers:
            impl_content += "\n🚫 Blockers:\n"
            for blocker in blockers:
                impl_content += f"• {blocker}\n"
        
        if next_actions:
            impl_content += "\n➡️ Next Actions:\n"
            for action in next_actions:
                impl_content += f"• {action}\n"
        
        entry.content = impl_content
        entry.metadata.update({
            'feature': feature,
            'progress_details': progress_details,
            'current_progress': current_progress,
            'blockers': blockers or [],
            'implementation_phase': 'in_progress'
        })
        
        self.log_journal_entry(entry)
    
    def log_breakthrough(self, breakthrough: str, impact: str, 
                        insights_gained: List[str], applications: List[str] = None,
                        **kwargs) -> None:
        """Log major breakthroughs and insights"""
        entry = JournalEntry(
            entry_type=JournalEntryType.BREAKTHROUGH,
            title=f"💡 Breakthrough: {breakthrough}",
            content=f"Major breakthrough achieved: {breakthrough}. Impact: {impact}",
            specific_actions=[f"Achieve breakthrough: {breakthrough}"],
            measurable_outcomes={
                "breakthrough": breakthrough,
                "impact": impact,
                "insights_count": len(insights_gained)
            },
            importance=9,
            emotion="excited",
            **kwargs
        )
        
        # Structure breakthrough content
        breakthrough_content = f"🚀 BREAKTHROUGH: {breakthrough}\n\n"
        breakthrough_content += f"💥 Impact: {impact}\n\n"
        
        if insights_gained:
            breakthrough_content += "🧠 Insights Gained:\n"
            for insight in insights_gained:
                breakthrough_content += f"• {insight}\n"
        
        if applications:
            breakthrough_content += "\n🎯 Potential Applications:\n"
            for application in applications:
                breakthrough_content += f"• {application}\n"
        
        entry.content = breakthrough_content
        entry.metadata.update({
            'breakthrough': breakthrough,
            'impact': impact,
            'insights_gained': insights_gained,
            'applications': applications or [],
            'significance_level': 'high'
        })
        
        self.log_journal_entry(entry)
    
    def cleanup(self):
        """Clean up resources"""
        try:
            # Close WebSocket server
            if self.websocket_server:
                self.websocket_server.close()
            
            # Close enhanced dashboard
            if self.enhanced_dashboard:
                self.enhanced_dashboard.shutdown()
            
            # Clean up old journal entries
            cutoff_date = datetime.now() - timedelta(days=30)
            
            with sqlite3.connect(self.journal_db) as conn:
                conn.execute('''
                    DELETE FROM journal_entries
                    WHERE created_at < ? AND importance < 5
                ''', (cutoff_date.isoformat(),))
            
            self.logger.info("Journaling system cleanup completed")
            
        except Exception as e:
            self.logger.error(f"Error during journaling system cleanup: {e}")