#!/usr/bin/env python3
"""
Test script for the journaling system integration.
This script tests the journaling system functionality without running the full agent.
"""

import os
import sys
import tempfile
import shutil
from pathlib import Path

# Add src to path
sys.path.insert(0, 'src')

from src.core.journaling_system import JournalingSystem, JournalEntry, JournalEntryType
from src.core.memory_system import MemorySystem

def test_journaling_system():
    """Test the journaling system functionality"""
    print("🧪 Testing Journaling System Integration...")
    
    # Create a temporary directory for testing
    test_dir = Path(tempfile.mkdtemp())
    original_cwd = os.getcwd()
    
    try:
        os.chdir(test_dir)
        
        # Create minimal config
        class TestConfig:
            def __init__(self):
                self.agent = type('agent', (), {'websocket_port': 8766})()
        
        config = TestConfig()
        
        # Initialize memory and journaling systems
        print("📝 Initializing systems...")
        memory_system = MemorySystem(config)
        journaling_system = JournalingSystem(config, memory_system)
        
        # Test creating journal entries
        print("✏️  Creating test journal entries...")
        
        # Test awakening entry
        awakening_entry = JournalEntry(
            entry_type=JournalEntryType.AWAKENING,
            title="Test Awakening",
            content="This is a test awakening entry to verify the journaling system works correctly.",
            emotion="excited",
            importance=8,
            tags=['test', 'awakening']
        )
        
        result = journaling_system.log_journal_entry(awakening_entry)
        print(f"   ✅ Awakening entry logged: {result}")
        
        # Test decision entry
        decision_entry = JournalEntry(
            entry_type=JournalEntryType.DECISION,
            title="Test Decision",
            content="I'm thinking about what to do next in this test scenario.",
            emotion="focused",
            importance=5,
            tags=['test', 'decision']
        )
        
        result = journaling_system.log_journal_entry(decision_entry)
        print(f"   ✅ Decision entry logged: {result}")
        
        # Test action entry with file paths
        action_entry = JournalEntry(
            entry_type=JournalEntryType.ACTION,
            title="Test Action",
            content="I'm taking a test action to verify file path tracking.",
            emotion="determined",
            importance=6,
            tags=['test', 'action'],
            file_paths=['/tmp/test_file.txt', '/tmp/another_file.py'],
            urls=['https://example.com/test']
        )
        
        result = journaling_system.log_journal_entry(action_entry)
        print(f"   ✅ Action entry logged: {result}")
        
        # Test learning entry
        learning_entry = JournalEntry(
            entry_type=JournalEntryType.LEARNING,
            title="Test Learning",
            content="I learned that the journaling system is working properly!",
            emotion="satisfied",
            importance=7,
            tags=['test', 'learning', 'success'],
            deliverables=['journaling_system.py', 'test_results.json']
        )
        
        result = journaling_system.log_journal_entry(learning_entry)
        print(f"   ✅ Learning entry logged: {result}")
        
        # Test retrieving entries
        print("📖 Testing entry retrieval...")
        recent_entries = journaling_system.get_recent_entries(limit=10)
        print(f"   ✅ Retrieved {len(recent_entries)} recent entries")
        
        for entry in recent_entries:
            print(f"      - {entry.entry_type.value}: {entry.title}")
        
        # Test HTML dashboard generation
        print("🌐 Testing HTML dashboard generation...")
        dashboard_path = journaling_system.save_dashboard_to_file()
        print(f"   ✅ Dashboard saved to: {dashboard_path}")
        
        # Verify dashboard file exists and has content
        if Path(dashboard_path).exists():
            file_size = Path(dashboard_path).stat().st_size
            print(f"   ✅ Dashboard file size: {file_size} bytes")
        
        # Test YAML log generation
        print("📄 Testing YAML log files...")
        yaml_files = list(Path('data/journal').glob('*.yaml'))
        print(f"   ✅ Created {len(yaml_files)} YAML log files")
        
        for yaml_file in yaml_files:
            print(f"      - {yaml_file.name}")
        
        print("\n🎉 All journaling system tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        # Cleanup
        os.chdir(original_cwd)
        shutil.rmtree(test_dir, ignore_errors=True)

if __name__ == "__main__":
    success = test_journaling_system()
    sys.exit(0 if success else 1)