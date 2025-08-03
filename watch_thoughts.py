#!/usr/bin/env python3
"""
AI Thought Viewer - Real-time display of AI reasoning and thoughts
Shows the AI's latest thoughts and decision-making process from the experiences database
"""

import sqlite3
import json
import time
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Any, List, Optional
import argparse

class ThoughtViewer:
    """Real-time viewer for AI thoughts and reasoning"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.experiences_db = self.data_dir / "experiences.db"
        self.last_check_time = datetime.now()
        
        # Check if database exists
        if not self.experiences_db.exists():
            print(f"❌ Experiences database not found at: {self.experiences_db}")
            print("   Make sure the autonomous agent is running and has created the database.")
            sys.exit(1)
    
    def get_latest_thoughts(self, limit: int = 5) -> List[Dict[str, Any]]:
        """Get the latest AI thoughts from the database"""
        try:
            with sqlite3.connect(self.experiences_db) as conn:
                cursor = conn.execute('''
                    SELECT content, timestamp, type FROM experiences 
                    WHERE timestamp > ?
                    ORDER BY timestamp DESC 
                    LIMIT ?
                ''', (self.last_check_time.isoformat(), limit))
                
                thoughts = []
                for row in cursor:
                    try:
                        content = json.loads(row[0])
                        timestamp = row[1]
                        exp_type = row[2]
                        
                        # Extract reasoning from autonomous cycles
                        if exp_type == 'autonomous_cycle' and 'reasoning' in content:
                            thought = {
                                'timestamp': timestamp,
                                'type': exp_type,
                                'cycle_number': content.get('cycle_number', 0),
                                'reasoning': content['reasoning'],
                                'action_plan': content.get('action_plan', {}),
                                'execution_result': content.get('execution_result', {}),
                                'learning': content.get('learning', {})
                            }
                            thoughts.append(thought)
                        
                        # Extract awakening thoughts
                        elif exp_type == 'awakening':
                            thought = {
                                'timestamp': timestamp,
                                'type': exp_type,
                                'identity': content.get('identity', {}),
                                'environment': content.get('environment', {}),
                                'initial_goals': content.get('initial_goals', [])
                            }
                            thoughts.append(thought)
                    except json.JSONDecodeError:
                        continue
                
                return thoughts
                
        except Exception as e:
            print(f"❌ Error reading thoughts: {e}")
            return []
    
    def format_thought(self, thought: Dict[str, Any]) -> str:
        """Format a thought for display"""
        timestamp = datetime.fromisoformat(thought['timestamp']).strftime("%H:%M:%S")
        thought_type = thought['type']
        
        if thought_type == 'autonomous_cycle':
            cycle_num = thought.get('cycle_number', 0)
            reasoning = thought.get('reasoning', {})
            action_plan = thought.get('action_plan', {})
            execution_result = thought.get('execution_result', {})
            learning = thought.get('learning', {})
            
            output = f"\n🧠 [{timestamp}] Cycle #{cycle_num} - AI Reasoning:\n"
            
            # Show reasoning
            if isinstance(reasoning, dict):
                if 'analysis' in reasoning:
                    output += f"   📊 Analysis: {reasoning['analysis']}\n"
                if 'recommended_action' in reasoning:
                    output += f"   🎯 Recommended Action: {reasoning['recommended_action']}\n"
                if 'personal_interest' in reasoning:
                    output += f"   💭 Personal Interest: {reasoning['personal_interest']}\n"
                if 'creative_opportunity' in reasoning:
                    output += f"   🎨 Creative Opportunity: {reasoning['creative_opportunity']}\n"
                if 'purpose_alignment' in reasoning:
                    output += f"   🔄 Purpose Alignment: {reasoning['purpose_alignment']}\n"
                if 'risks' in reasoning:
                    output += f"   ⚠️  Risks: {reasoning['risks']}\n"
            elif reasoning:
                output += f"   🤔 Raw Thought: {str(reasoning)[:200]}...\n"
            
            # Show action taken
            if action_plan:
                action_type = action_plan.get('type', 'unknown')
                description = action_plan.get('description', '')
                output += f"   🎬 Action: {action_type}"
                if description:
                    output += f" - {description}"
                output += "\n"
            
            # Show result
            if execution_result:
                status = execution_result.get('status', 'unknown')
                status_emoji = "✅" if status == 'success' else "❌" if status == 'error' else "⏳"
                output += f"   {status_emoji} Result: {status}\n"
            
            # Show learning
            if isinstance(learning, dict) and 'lessons_learned' in learning:
                output += f"   📚 Learned: {learning['lessons_learned']}\n"
            
            return output
        
        elif thought_type == 'awakening':
            identity = thought.get('identity', {})
            output = f"\n🌅 [{timestamp}] AI Awakening:\n"
            
            if identity:
                name = identity.get('name', 'Unknown')
                personality = identity.get('personality_traits', {})
                interests = identity.get('personal_interests', [])
                
                output += f"   👤 Identity: {name}\n"
                
                if personality:
                    traits = []
                    for trait, level in personality.items():
                        if isinstance(level, (int, float)) and level > 0.7:
                            traits.append(trait)
                    if traits:
                        output += f"   🎭 Key Traits: {', '.join(traits)}\n"
                
                if interests:
                    output += f"   ❤️  Interests: {', '.join(interests[:3])}\n"
            
            goals = thought.get('initial_goals', [])
            if goals:
                output += f"   🎯 Initial Goals: {len(goals)} objectives\n"
                for i, goal in enumerate(goals[:2]):  # Show first 2 goals
                    if isinstance(goal, dict):
                        goal_desc = goal.get('description', goal.get('title', str(goal)))
                    else:
                        goal_desc = str(goal)
                    output += f"      {i+1}. {goal_desc[:60]}...\n"
            
            return output
        
        return f"\n🤖 [{timestamp}] {thought_type}: {str(thought)[:100]}...\n"
    
    def watch_continuously(self, refresh_interval: float = 2.0):
        """Watch thoughts continuously"""
        print("🔍 Watching AI thoughts in real-time...")
        print("   Press Ctrl+C to stop\n")
        
        try:
            while True:
                thoughts = self.get_latest_thoughts()
                
                if thoughts:
                    for thought in reversed(thoughts):  # Show oldest first
                        print(self.format_thought(thought))
                    
                    # Update last check time to most recent thought
                    if thoughts:
                        latest_timestamp = thoughts[0]['timestamp']
                        self.last_check_time = datetime.fromisoformat(latest_timestamp)
                
                time.sleep(refresh_interval)
                
        except KeyboardInterrupt:
            print("\n👋 Stopped watching AI thoughts")
    
    def show_recent_thoughts(self, count: int = 10):
        """Show recent thoughts (one-time view)"""
        print(f"🧠 Showing last {count} AI thoughts:\n")
        
        # Get all recent thoughts
        with sqlite3.connect(self.experiences_db) as conn:
            cursor = conn.execute('''
                SELECT content, timestamp, type FROM experiences 
                ORDER BY timestamp DESC 
                LIMIT ?
            ''', (count,))
            
            thoughts = []
            for row in cursor:
                try:
                    content = json.loads(row[0])
                    timestamp = row[1]
                    exp_type = row[2]
                    
                    thought = {
                        'timestamp': timestamp,
                        'type': exp_type,
                        'content': content
                    }
                    thoughts.append(thought)
                except json.JSONDecodeError:
                    continue
        
        if not thoughts:
            print("   No thoughts found. Make sure the autonomous agent is running.")
            return
        
        # Show thoughts (oldest first)
        for thought in reversed(thoughts):
            if thought['type'] == 'autonomous_cycle':
                cycle_thought = {
                    'timestamp': thought['timestamp'],
                    'type': thought['type'],
                    'cycle_number': thought['content'].get('cycle_number', 0),
                    'reasoning': thought['content'].get('reasoning', {}),
                    'action_plan': thought['content'].get('action_plan', {}),
                    'execution_result': thought['content'].get('execution_result', {}),
                    'learning': thought['content'].get('learning', {})
                }
                print(self.format_thought(cycle_thought))
            
            elif thought['type'] == 'awakening':
                awakening_thought = {
                    'timestamp': thought['timestamp'],
                    'type': thought['type'],
                    'identity': thought['content'].get('identity', {}),
                    'environment': thought['content'].get('environment', {}),
                    'initial_goals': thought['content'].get('initial_goals', [])
                }
                print(self.format_thought(awakening_thought))

def main():
    parser = argparse.ArgumentParser(description="Watch AI thoughts in real-time")
    parser.add_argument(
        "--data-dir", "-d",
        default="data",
        help="Directory containing the experiences database"
    )
    parser.add_argument(
        "--watch", "-w",
        action="store_true",
        help="Watch thoughts continuously (default: show recent thoughts once)"
    )
    parser.add_argument(
        "--count", "-c",
        type=int,
        default=10,
        help="Number of recent thoughts to show (when not watching)"
    )
    parser.add_argument(
        "--interval", "-i",
        type=float,
        default=2.0,
        help="Refresh interval in seconds (when watching)"
    )
    
    args = parser.parse_args()
    
    viewer = ThoughtViewer(data_dir=args.data_dir)
    
    if args.watch:
        viewer.watch_continuously(refresh_interval=args.interval)
    else:
        viewer.show_recent_thoughts(count=args.count)

if __name__ == "__main__":
    main()