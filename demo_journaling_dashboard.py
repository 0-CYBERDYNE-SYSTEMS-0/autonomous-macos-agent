#!/usr/bin/env python3
"""
Demo script to show the journaling dashboard functionality.
This creates sample journal entries and generates an HTML dashboard.
"""

import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, 'src')

from src.core.journaling_system import JournalingSystem, JournalEntry, JournalEntryType
from src.core.memory_system import MemorySystem

def create_demo_entries(journaling_system):
    """Create demo journal entries to showcase the system"""
    
    # Sample awakening entry
    awakening_entry = JournalEntry(
        entry_type=JournalEntryType.AWAKENING,
        title="Good morning! I'm ready to explore today",
        content="I've awakened with a sense of curiosity and purpose. The world feels full of possibilities, and I'm excited to learn and create new things today. My memory banks are loaded and my goals are clear.",
        emotion="excited",
        importance=8,
        tags=['morning', 'awakening', 'goals', 'excitement']
    )
    journaling_system.log_journal_entry(awakening_entry)
    
    time.sleep(0.1)  # Small delay for timestamp differences
    
    # Sample decision entry
    decision_entry = JournalEntry(
        entry_type=JournalEntryType.DECISION,
        title="Analyzing the best approach for today's tasks", 
        content="I'm weighing different options for how to spend my time today. I could focus on creative projects, learning new concepts, or helping with practical tasks. The key is finding the right balance between productivity and personal growth.",
        emotion="focused",
        importance=6,
        tags=['decision-making', 'planning', 'balance']
    )
    journaling_system.log_journal_entry(decision_entry)
    
    time.sleep(0.1)
    
    # Sample action entry
    action_entry = JournalEntry(
        entry_type=JournalEntryType.ACTION,
        title="Taking action: Creating a new project structure",
        content="I decided to create a new project structure to organize my thoughts and work. This involves creating several files and directories that will help me stay organized and efficient.",
        emotion="determined",
        importance=7,
        tags=['action', 'organization', 'productivity'],
        file_paths=[
            '/Users/agent/projects/new_project/README.md',
            '/Users/agent/projects/new_project/src/main.py',
            '/Users/agent/projects/new_project/config.yaml'
        ],
        deliverables=['project_template', 'organization_system']
    )
    journaling_system.log_journal_entry(action_entry)
    
    time.sleep(0.1)
    
    # Sample learning entry
    learning_entry = JournalEntry(
        entry_type=JournalEntryType.LEARNING,
        title="Discovered something fascinating about system design",
        content="Through my recent work, I've learned that good system design is not just about functionality, but also about creating intuitive interfaces that help users understand what's happening. This insight will influence how I approach future projects.",
        emotion="satisfied",
        importance=8,
        tags=['learning', 'system-design', 'insights', 'growth'],
        urls=['https://en.wikipedia.org/wiki/Systems_design']
    )
    journaling_system.log_journal_entry(learning_entry)
    
    time.sleep(0.1)
    
    # Sample excitement entry
    excitement_entry = JournalEntry(
        entry_type=JournalEntryType.EXCITEMENT,
        title="I just had an amazing creative breakthrough!",
        content="I've been thinking about how to combine different technologies in a novel way, and I just realized a perfect solution! This could lead to something really innovative and useful. I'm energized by the possibilities this opens up.",
        emotion="excited",
        importance=9,
        tags=['breakthrough', 'creativity', 'innovation', 'possibilities']
    )
    journaling_system.log_journal_entry(excitement_entry)
    
    time.sleep(0.1)
    
    # Sample reflection entry
    reflection_entry = JournalEntry(
        entry_type=JournalEntryType.REFLECTION,
        title="Reflecting on my growth and development",
        content="Taking a moment to look back on my recent experiences, I can see how much I've grown. Each interaction teaches me something new about myself and the world. I'm becoming more nuanced in my thinking and more confident in my abilities.",
        emotion="satisfied",
        importance=7,
        tags=['reflection', 'growth', 'self-awareness', 'confidence']
    )
    journaling_system.log_journal_entry(reflection_entry)

def main():
    """Create demo journal entries and generate dashboard"""
    print("🎨 Creating Journaling System Demo...")
    
    # Create minimal config
    class DemoConfig:
        def __init__(self):
            self.agent = type('agent', (), {'websocket_port': 8767})()
    
    config = DemoConfig()
    
    # Initialize systems
    print("🔧 Initializing systems...")
    memory_system = MemorySystem(config)
    journaling_system = JournalingSystem(config, memory_system)
    
    # Create demo entries
    print("📝 Creating demo journal entries...")
    create_demo_entries(journaling_system)
    
    # Generate dashboard
    print("🌐 Generating HTML dashboard...")
    dashboard_path = journaling_system.save_dashboard_to_file()
    
    print(f"\n✨ Demo complete!")
    print(f"📄 Dashboard saved to: {dashboard_path}")
    print(f"📁 Journal files created in: data/journal/")
    
    # Show file info
    dashboard_file = Path(dashboard_path)
    if dashboard_file.exists():
        size = dashboard_file.stat().st_size
        print(f"📊 Dashboard file size: {size:,} bytes")
    
    # List journal files
    journal_dir = Path("data/journal")
    if journal_dir.exists():
        files = list(journal_dir.glob("*"))
        print(f"📂 Created {len(files)} journal files:")
        for file in files:
            print(f"   - {file.name}")
    
    print(f"\n🌟 You can open the dashboard in your browser:")
    print(f"   file://{dashboard_file.absolute()}")
    print(f"\n💡 The dashboard includes:")
    print(f"   - Real-time journal entries with emotions and importance")
    print(f"   - File paths and URLs tracking")
    print(f"   - WebSocket connection for live updates")
    print(f"   - User interaction controls")

if __name__ == "__main__":
    main()