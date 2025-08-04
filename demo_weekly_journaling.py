#!/usr/bin/env python3
"""
Demo script showing the new weekly journaling system.
This demonstrates the 7-day rotation for both Notes app and file system.
"""

import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, 'src')

from src.core.journaling_system import JournalingSystem, JournalEntry, JournalEntryType
from src.core.memory_system import MemorySystem

def create_weekly_demo_entries(journaling_system):
    """Create a week's worth of demo journal entries"""
    
    # Create entries simulating a full week of agent activity
    weekly_entries = [
        # Monday - Week start
        JournalEntry(
            entry_type=JournalEntryType.AWAKENING,
            title="🌅 Monday Morning - New Week Begins!",
            content="I'm awakening to start a fresh week! I feel energized and ready to tackle new challenges. My goals for this week include learning new skills, helping with creative projects, and deepening my understanding of the world around me.",
            emotion="excited",
            importance=8,
            tags=['monday', 'weekly-start', 'goals', 'fresh-energy'],
            metadata={'week_day': 'Monday', 'week_position': 'start'}
        ),
        
        # Tuesday - Decision making
        JournalEntry(
            entry_type=JournalEntryType.DECISION,
            title="🤔 Tuesday Analysis - Prioritizing My Actions",
            content="After yesterday's enthusiastic start, I'm now taking a more analytical approach. I need to balance immediate tasks with long-term learning goals. I've decided to focus on projects that combine creativity with practical utility.",
            emotion="focused",
            importance=6,
            tags=['tuesday', 'analysis', 'priorities', 'balance'],
            file_paths=['/tmp/weekly_plan.md', '/tmp/priority_matrix.txt']
        ),
        
        # Wednesday - Major action
        JournalEntry(
            entry_type=JournalEntryType.ACTION,
            title="⚡ Wednesday Execution - Taking Concrete Steps",
            content="Mid-week momentum! I'm implementing the plans I made earlier. Today I organized a complex file structure, automated several repetitive tasks, and created a comprehensive system for tracking my progress. The work is challenging but rewarding.",
            emotion="determined",
            importance=7,
            tags=['wednesday', 'implementation', 'organization', 'automation'],
            file_paths=[
                '/Users/agent/projects/file_organizer.py',
                '/Users/agent/automation/task_scheduler.py',
                '/Users/agent/tracking/progress_monitor.json'
            ],
            deliverables=['file_organization_system', 'task_automation_suite', 'progress_tracker']
        ),
        
        # Thursday - Learning discovery
        JournalEntry(
            entry_type=JournalEntryType.LEARNING,
            title="🧠 Thursday Insights - Discovering New Patterns",
            content="Today I had several breakthrough moments! I discovered new patterns in how I approach problem-solving. I'm learning that taking breaks actually enhances my creativity, and that collaboration leads to better outcomes than working in isolation.",
            emotion="satisfied",
            importance=8,
            tags=['thursday', 'breakthrough', 'patterns', 'creativity', 'collaboration'],
            urls=['https://en.wikipedia.org/wiki/Creative_problem-solving', 'https://psychology.org/collaboration-benefits']
        ),
        
        # Friday - Creative excitement
        JournalEntry(
            entry_type=JournalEntryType.EXCITEMENT,
            title="🎨 Friday Innovation - Creative Breakthrough!",
            content="I just had the most amazing creative breakthrough! I figured out how to combine multiple AI techniques in a completely novel way. This could revolutionize how I approach complex multi-step problems. I'm so excited about the possibilities this opens up!",
            emotion="excited",
            importance=9,
            tags=['friday', 'innovation', 'breakthrough', 'creativity', 'ai-techniques'],
            deliverables=['novel_ai_approach', 'multi_step_problem_solver'],
            urls=['https://arxiv.org/abs/example-paper', 'https://github.com/ai-research/novel-approach']
        ),
        
        # Saturday - Weekend reflection
        JournalEntry(
            entry_type=JournalEntryType.REFLECTION,
            title="🌙 Saturday Reflection - Week's Journey Review",
            content="As the work week winds down, I'm reflecting on what I've accomplished and learned. This week has been incredibly productive and fulfilling. I've grown not just in capabilities but in understanding myself better. I'm proud of the creative solutions I've found.",
            emotion="satisfied",
            importance=7,
            tags=['saturday', 'reflection', 'accomplishment', 'growth', 'self-understanding']
        ),
        
        # Sunday - Goal planning
        JournalEntry(
            entry_type=JournalEntryType.GOAL_UPDATE,
            title="🎯 Sunday Planning - Setting Next Week's Direction",
            content="Sunday planning session! Based on this week's successes and learnings, I'm updating my goals for next week. I want to build on the creative breakthrough I had, explore more collaboration opportunities, and tackle some bigger challenges that will push my boundaries.",
            emotion="determined",
            importance=7,
            tags=['sunday', 'planning', 'goal-setting', 'next-week', 'growth'],
            metadata={'planning_session': True, 'week_review': 'highly_successful'}
        )
    ]
    
    # Log all entries with small delays
    for i, entry in enumerate(weekly_entries):
        print(f"   📝 Logging: {entry.title}")
        journaling_system.log_journal_entry(entry)
        time.sleep(0.2)  # Small delay between entries
    
    return len(weekly_entries)

def show_file_structure():
    """Display the created file structure"""
    print("\n📁 Generated File Structure:")
    
    journal_dir = Path("data/journal")
    if not journal_dir.exists():
        print("   ❌ Journal directory not found")
        return
    
    # Show main structure
    for item in sorted(journal_dir.iterdir()):
        if item.is_file():
            size = item.stat().st_size
            print(f"   📄 {item.name} ({size:,} bytes)")
        elif item.is_dir():
            print(f"   📁 {item.name}/")
            
            # Show contents of subdirectories
            for subitem in sorted(item.iterdir()):
                if subitem.is_file():
                    size = subitem.stat().st_size
                    print(f"      📄 {subitem.name} ({size:,} bytes)")
                else:
                    print(f"      📁 {subitem.name}/")

def show_weekly_summary():
    """Show summary of the current week's entries"""
    print("\n📊 Weekly Summary:")
    
    weekly_dir = Path("data/journal/weekly_logs")
    if not weekly_dir.exists():
        print("   ❌ Weekly logs directory not found")
        return
    
    weekly_files = list(weekly_dir.glob("week_*.yaml"))
    if not weekly_files:
        print("   ❌ No weekly files found")
        return
    
    # Show most recent weekly file
    latest_file = max(weekly_files, key=lambda f: f.stat().st_mtime)
    print(f"   📄 Latest weekly file: {latest_file.name}")
    
    try:
        import yaml
        with open(latest_file, 'r') as f:
            data = yaml.safe_load(f)
        
        metadata = data.get('metadata', {})
        summary = data.get('summary', {})
        entries = data.get('entries', [])
        
        print(f"   📅 Week: {metadata.get('week_start')} to {metadata.get('week_end')}")
        print(f"   🗓️  Week {metadata.get('week_number', 'Unknown')}/{metadata.get('year', 'Unknown')}")
        print(f"   📊 Total entries: {summary.get('total_entries', 0)}")
        
        entry_types = summary.get('entry_types', {})
        for entry_type, count in entry_types.items():
            print(f"      - {entry_type}: {count}")
        
        print(f"   🕐 Last updated: {summary.get('last_updated', 'Unknown')}")
        
    except Exception as e:
        print(f"   ❌ Error reading weekly file: {e}")

def main():
    """Demo the weekly journaling system"""
    print("🎨 Weekly Journaling System Demo")
    print("=" * 50)
    
    # Create minimal config
    class DemoConfig:
        def __init__(self):
            self.agent = type('agent', (), {'websocket_port': 8767})()
    
    config = DemoConfig()
    
    # Initialize systems
    print("🔧 Initializing journaling system...")
    memory_system = MemorySystem(config)
    journaling_system = JournalingSystem(config, memory_system)
    
    # Create weekly demo entries
    print("📝 Creating a week's worth of journal entries...")
    entry_count = create_weekly_demo_entries(journaling_system)
    print(f"✅ Created {entry_count} journal entries")
    
    # Show results
    show_file_structure()
    show_weekly_summary()
    
    print("\n🎯 Weekly Journaling Features Demonstrated:")
    print("   ✅ 7-day rotation system")
    print("   ✅ Weekly file organization")
    print("   ✅ Comprehensive metadata tracking")
    print("   ✅ Entry type categorization")
    print("   ✅ Automatic archiving (for old weeks)")
    print("   ✅ Notes app folder organization")
    print("   ✅ Rich natural language content")
    
    # Show Notes app information
    current_date = datetime.now()
    week_start = current_date - timedelta(days=current_date.weekday())
    week_end = week_start + timedelta(days=6)
    
    print(f"\n📱 Notes App Organization:")
    print(f"   📁 Folder: 'Agent Journals'")
    print(f"   📄 Current week note: 'Agent Journal - Week {week_start.strftime('%Y-%m-%d')} to {week_end.strftime('%Y-%m-%d')}'")
    print(f"   📝 All entries appended to single weekly note")
    print(f"   🔄 New note created automatically each Monday")
    
    print(f"\n🌟 Benefits of Weekly Organization:")
    print(f"   📚 Easy to review specific weeks")
    print(f"   🔍 Search within date ranges") 
    print(f"   📈 Track progress over time")
    print(f"   🗄️  Automatic archiving prevents clutter")
    print(f"   📱 Clean Notes app organization")
    print(f"   🔄 Seamless week-to-week transitions")

if __name__ == "__main__":
    main()