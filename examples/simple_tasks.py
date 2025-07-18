#!/usr/bin/env python3
"""
Simple task examples for the Autonomous macOS Agent
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from config import ConfigManager
from core.orchestrator import Orchestrator

def run_example_tasks():
    """Run a series of example tasks"""
    
    # Load configuration
    config_manager = ConfigManager('../config.yaml')
    config = config_manager.load_config()
    
    # Initialize orchestrator
    orchestrator = Orchestrator(config)
    
    # Example tasks
    tasks = [
        "Take a screenshot of the current screen",
        "Open the Calculator app",
        "Type 'Hello World' in the active text field",
        "Find and click on the Safari icon in the dock",
        "Take a screenshot and save it with timestamp"
    ]
    
    print("🤖 Running example tasks...")
    
    for i, task in enumerate(tasks, 1):
        print(f"\n📋 Task {i}: {task}")
        
        try:
            result = orchestrator.execute_task(task)
            
            if result['status'] == 'success':
                print(f"✅ Completed in {result['execution_time']:.2f}s")
                print(f"📊 Used {result['num_agents']} agents")
            else:
                print(f"❌ Failed: {result.get('message', 'Unknown error')}")
                
        except Exception as e:
            print(f"❌ Error: {e}")
        
        # Wait between tasks
        input("Press Enter to continue to next task...")
    
    print("\n🎉 All example tasks completed!")

if __name__ == '__main__':
    run_example_tasks()