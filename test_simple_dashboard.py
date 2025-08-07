#!/usr/bin/env python3
"""
Simple test for the dashboard without complex imports
"""

import json
import time
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from datetime import datetime
import webbrowser
import signal
import sys
import sqlite3
from pathlib import Path

# Event storage connected to real agent data
events = []
stats = {
    'total_actions': 0,
    'successful_actions': 0,
    'errors': 0,
    'uptime_start': time.time(),
    'current_status': 'Connecting to Agent Data...'
}

# Database connections
journaling_db_path = Path("data/journaling.db")
memory_db_path = Path("data/memory.db")
evolution_db_path = Path("data/evolution.db")

class DashboardHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path in ['/', '/dashboard']:
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            html = self.generate_dashboard_html()
            self.wfile.write(html.encode())
        elif self.path == '/api/stats':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            current_stats = self.get_current_stats()
            self.wfile.write(json.dumps(current_stats).encode())
        elif self.path.startswith('/api/events'):
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            # Get real events from agent journals
            real_events = self.get_real_agent_events()
            all_events = events + real_events
            recent_events = all_events[-20:] if all_events else []
            self.wfile.write(json.dumps(recent_events).encode())
        else:
            self.send_response(404)
            self.end_headers()
    
    def get_real_agent_events(self):
        """Get real agent events from journaling database"""
        real_events = []
        
        try:
            if journaling_db_path.exists():
                with sqlite3.connect(journaling_db_path) as conn:
                    cursor = conn.execute("""
                        SELECT title, content, emotion, entry_type, timestamp, importance
                        FROM journal_entries 
                        ORDER BY timestamp DESC 
                        LIMIT 15
                    """)
                    
                    for row in cursor.fetchall():
                        title, content, emotion, entry_type, timestamp, importance = row
                        
                        # Convert to event format
                        event = {
                            'id': f'agent_{timestamp}',
                            'title': f"🤖 {title}",
                            'description': content[:200] + ('...' if len(content) > 200 else ''),
                            'timestamp': timestamp,
                            'category': entry_type,
                            'status': 'success' if emotion in ['excited', 'satisfied', 'curious'] else 'info',
                            'emotion': emotion,
                            'importance': importance
                        }
                        real_events.append(event)
        
        except Exception as e:
            print(f"Error getting real events: {e}")
        
        return real_events
    
    def get_current_stats(self):
        uptime = time.time() - stats['uptime_start']
        
        # Get real agent stats if available
        real_stats = self.get_real_agent_stats()
        
        return {
            **stats,
            **real_stats,
            'uptime_seconds': uptime,
            'uptime_formatted': self.format_duration(uptime),
            'total_events': len(events),
            'success_rate': (stats['successful_actions'] / max(1, stats['total_actions'])) * 100
        }
    
    def get_real_agent_stats(self):
        """Get real agent statistics from databases"""
        real_stats = {}
        
        try:
            # Get journaling data
            if journaling_db_path.exists():
                with sqlite3.connect(journaling_db_path) as conn:
                    cursor = conn.execute("SELECT COUNT(*) FROM journal_entries")
                    journal_count = cursor.fetchone()[0]
                    real_stats['total_journal_entries'] = journal_count
                    
                    # Get recent emotion
                    cursor = conn.execute(
                        "SELECT emotion FROM journal_entries ORDER BY timestamp DESC LIMIT 1"
                    )
                    result = cursor.fetchone()
                    if result:
                        real_stats['current_emotion'] = result[0]
            
            # Get memory data
            if memory_db_path.exists():
                with sqlite3.connect(memory_db_path) as conn:
                    cursor = conn.execute("SELECT COUNT(*) FROM experiences")
                    experience_count = cursor.fetchone()[0]
                    real_stats['total_experiences'] = experience_count
            
            # Get evolution data
            if evolution_db_path.exists():
                with sqlite3.connect(evolution_db_path) as conn:
                    cursor = conn.execute(
                        "SELECT generation, fitness_score FROM generations ORDER BY generation DESC LIMIT 1"
                    )
                    result = cursor.fetchone()
                    if result:
                        real_stats['current_generation'] = result[0]
                        real_stats['fitness_score'] = result[1]
            
            # Update status based on real data
            if real_stats:
                stats['current_status'] = f"Agent Active - Gen {real_stats.get('current_generation', 0)} - Fitness {real_stats.get('fitness_score', 0):.1f}"
            
        except Exception as e:
            print(f"Error getting real stats: {e}")
        
        return real_stats
    
    def format_duration(self, seconds):
        if seconds < 60:
            return f"{int(seconds)}s"
        elif seconds < 3600:
            return f"{int(seconds/60)}m {int(seconds%60)}s"
        else:
            hours = int(seconds / 3600)
            minutes = int((seconds % 3600) / 60)
            return f"{hours}h {minutes}m"
    
    def generate_dashboard_html(self):
        return '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🤖 Agent Dashboard - Test</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', system-ui, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: #333;
            min-height: 100vh;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }
        
        .header {
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(10px);
            border-radius: 20px;
            padding: 30px;
            margin-bottom: 30px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
            text-align: center;
        }
        
        .status-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        
        .status-card {
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(10px);
            border-radius: 15px;
            padding: 25px;
            box-shadow: 0 15px 30px rgba(0,0,0,0.1);
            text-align: center;
            transition: transform 0.3s ease;
        }
        
        .status-card:hover {
            transform: translateY(-5px);
        }
        
        .status-value {
            font-size: 2.2em;
            font-weight: bold;
            color: #4CAF50;
            margin-bottom: 10px;
        }
        
        .status-label {
            color: #666;
            font-size: 0.9em;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        
        .events-container {
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(10px);
            border-radius: 20px;
            padding: 30px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
        }
        
        .refresh-btn {
            background: #4CAF50;
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 8px;
            cursor: pointer;
            margin-bottom: 20px;
            font-size: 1em;
            transition: background 0.3s ease;
        }
        
        .refresh-btn:hover {
            background: #45a049;
        }
        
        .event-item {
            background: #f8f9fa;
            border-left: 4px solid #4CAF50;
            border-radius: 8px;
            padding: 20px;
            margin-bottom: 15px;
            transition: all 0.3s ease;
        }
        
        .event-item:hover {
            background: #e9ecef;
            transform: translateX(5px);
        }
        
        .event-item.error {
            border-left-color: #f44336;
        }
        
        .event-item.success {
            border-left-color: #4CAF50;
        }
        
        .event-title {
            font-weight: bold;
            font-size: 1.1em;
            margin-bottom: 8px;
            color: #333;
        }
        
        .event-description {
            color: #666;
            margin-bottom: 10px;
            line-height: 1.5;
        }
        
        .event-meta {
            font-size: 0.85em;
            color: #999;
        }
        
        .connection-status {
            position: fixed;
            top: 20px;
            right: 20px;
            background: #4CAF50;
            color: white;
            padding: 10px 20px;
            border-radius: 25px;
            font-weight: bold;
            z-index: 1000;
        }
        
        .pulse {
            animation: pulse 2s infinite;
        }
        
        @keyframes pulse {
            0% { opacity: 1; }
            50% { opacity: 0.7; }
            100% { opacity: 1; }
        }
        
        .test-message {
            background: linear-gradient(45deg, #ff9800, #f44336);
            color: white;
            padding: 15px;
            border-radius: 10px;
            margin-bottom: 20px;
            text-align: center;
            font-weight: bold;
        }
    </style>
</head>
<body>
    <div class="connection-status pulse">
        🟢 Dashboard Active
    </div>
    
    <div class="container">
        <div class="header">
            <h1>🤖 Agent Dashboard - Test Mode</h1>
            <p>Enhanced monitoring system is working!</p>
            <div class="test-message" id="connectionMessage">
                🔄 Connecting to agent data...
            </div>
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
            
            <div class="status-card">
                <div class="status-value" id="currentEmotion">--</div>
                <div class="status-label">Current Emotion</div>
            </div>
            
            <div class="status-card">
                <div class="status-value" id="fitnessScore">--</div>
                <div class="status-label">Fitness Score</div>
            </div>
        </div>
        
        <div class="events-container">
            <h2>📋 Recent Events</h2>
            <button class="refresh-btn" onclick="loadData()">🔄 Refresh Now</button>
            <div id="events"></div>
        </div>
    </div>
    
    <script>
        async function loadData() {
            try {
                // Load stats
                const statsResponse = await fetch('/api/stats');
                const stats = await statsResponse.json();
                
                document.getElementById('uptime').textContent = stats.uptime_formatted;
                document.getElementById('totalActions').textContent = stats.total_actions;
                document.getElementById('successRate').textContent = Math.round(stats.success_rate) + '%';
                document.getElementById('totalEvents').textContent = stats.total_events;
                document.getElementById('currentStatus').textContent = stats.current_status;
                
                // Update new fields if available
                if (stats.current_emotion) {
                    document.getElementById('currentEmotion').textContent = stats.current_emotion;
                }
                if (stats.fitness_score !== undefined) {
                    document.getElementById('fitnessScore').textContent = stats.fitness_score.toFixed(1);
                }
                
                // Load events
                const eventsResponse = await fetch('/api/events');
                const events = await eventsResponse.json();
                
                const eventsContainer = document.getElementById('events');
                eventsContainer.innerHTML = '';
                
                if (events.length === 0) {
                    eventsContainer.innerHTML = '<p style="text-align: center; color: #666; padding: 40px;">No real agent data found. Start the autonomous agent to see live consciousness updates!</p>';
                } else {
                    events.reverse().forEach(event => {
                        const eventElement = document.createElement('div');
                        eventElement.className = `event-item ${event.status || 'info'}`;
                        
                        const timestamp = typeof event.timestamp === 'string' ? 
                            new Date(event.timestamp).toLocaleTimeString() :
                            new Date(event.timestamp * 1000).toLocaleTimeString();
                        
                        const emotionEmoji = {
                            'excited': '🎉', 'satisfied': '😊', 'curious': '🤔', 
                            'focused': '🎯', 'concerned': '😟', 'determined': '💪',
                            'happy': '😄', 'calm': '😌'
                        }[event.emotion] || '🤖';
                        
                        eventElement.innerHTML = `
                            <div class="event-title">${event.title} ${event.emotion ? emotionEmoji : ''}</div>
                            <div class="event-description">${event.description}</div>
                            <div class="event-meta">${event.category} - ${timestamp}${event.importance ? ` - Importance: ${event.importance}/10` : ''}</div>
                        `;
                        
                        eventsContainer.appendChild(eventElement);
                    });
                }
                
            } catch (error) {
                console.error('Failed to load data:', error);
                document.getElementById('currentStatus').textContent = 'Dashboard connected, waiting for agent...';
            }
        }
        
        // Load data immediately and then every 3 seconds
        loadData();
        setInterval(loadData, 3000);
        
        // Update connection message based on data availability
        setTimeout(() => {
            const messageEl = document.getElementById('connectionMessage');
            const statsEl = document.getElementById('currentStatus');
            
            if (statsEl && statsEl.textContent.includes('Agent Active')) {
                messageEl.innerHTML = '✅ SUCCESS! Connected to live agent consciousness data!';
                messageEl.style.background = 'linear-gradient(45deg, #4CAF50, #45a049)';
            } else {
                messageEl.innerHTML = '⚠️ Dashboard ready - Start autonomous agent to see live data';
                messageEl.style.background = 'linear-gradient(45deg, #ff9800, #f57c00)';
            }
        }, 3000);
    </script>
</body>
</html>
        '''
    
    def log_message(self, format, *args):
        pass  # Suppress HTTP logs

def add_test_event(title, description, status="success"):
    """Add a test event"""
    event = {
        'id': f'test_{len(events)}',
        'title': title,
        'description': description,
        'timestamp': time.time(),
        'category': 'test',
        'status': status
    }
    events.append(event)
    stats['total_actions'] += 1
    if status == 'success':
        stats['successful_actions'] += 1
    elif status == 'error':
        stats['errors'] += 1

def run_test_dashboard():
    """Run the test dashboard with real agent data connection"""
    print("🚀 Starting Real Agent Dashboard...")
    
    # Check for existing agent data
    if journaling_db_path.exists():
        print("📊 Found existing agent journal data")
        stats['current_status'] = 'Connected to Agent Data'
    else:
        print("⚠️  No journal data found - start autonomous agent for live updates")
        add_test_event("Dashboard Started", "Waiting for agent consciousness data...", "info")
    
    # Start HTTP server
    port = 8080
    server = HTTPServer(('localhost', port), DashboardHandler)
    print(f"✅ Dashboard server started on http://localhost:{port}")
    
    # Open browser
    try:
        webbrowser.open(f'http://localhost:{port}')
        print("🌐 Opening dashboard in your browser...")
    except:
        print(f"🌐 Please open http://localhost:{port} in your browser")
    
    # Monitor for new agent data periodically
    def monitor_agent_data():
        last_journal_count = 0
        while True:
            try:
                if journaling_db_path.exists():
                    with sqlite3.connect(journaling_db_path) as conn:
                        cursor = conn.execute("SELECT COUNT(*) FROM journal_entries")
                        current_count = cursor.fetchone()[0]
                        
                        if current_count > last_journal_count:
                            print(f"📝 New journal entries detected: {current_count - last_journal_count}")
                            last_journal_count = current_count
                            stats['current_status'] = f'Agent Active - {current_count} journal entries'
                
                time.sleep(10)
            except Exception as e:
                print(f"Error monitoring agent data: {e}")
                time.sleep(30)
    
    monitor_thread = threading.Thread(target=monitor_agent_data, daemon=True)
    monitor_thread.start()
    
    # Handle graceful shutdown
    def signal_handler(sig, frame):
        print("\n👋 Shutting down dashboard...")
        server.shutdown()
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    
    print("📊 Dashboard is running and connected to agent data!")
    print("🤖 Start the autonomous agent with: uv run python -m src.autonomous_runner")
    print("🔄 Dashboard auto-refreshes every 3 seconds")
    print("⏳ Press Ctrl+C to stop")
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.shutdown()
        print("✅ Dashboard stopped")

if __name__ == "__main__":
    run_test_dashboard()