#!/usr/bin/env python3
"""Test debug fixes"""

import sys
import os

# Set tokenizers parallelism before any imports
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

sys.path.append('/Volumes/FF_One/scrimwiggins_ext/autonomous-macos-agent')

# Test tokenizers environment variable
print(f"✅ TOKENIZERS_PARALLELISM set to: {os.environ.get('TOKENIZERS_PARALLELISM', 'not set')}")

from src.config.config_manager import ConfigManager
from src.core.context_manager import ContextManager

def test_context_manager():
    """Test context manager model detection"""
    print("🧪 Testing context manager model detection...")
    
    try:
        # Test various model names
        test_models = [
            "openai_gpt5_mini",
            "openai_gpt5_nano", 
            "gpt-5-mini",
            "gpt-5-nano"
        ]
        
        config_manager = ConfigManager()
        config = config_manager.get_config()
        
        for model_name in test_models:
            context_manager = ContextManager(model_name)
            print(f"✅ Model '{model_name}' -> Context manager initialized successfully")
            print(f"   Max tokens: {context_manager.max_tokens}")
            print(f"   Available: {context_manager.available_tokens}")
        
        return True
        
    except Exception as e:
        print(f"❌ Context manager test failed: {e}")
        return False

def test_goal_system():
    """Test that goal system can handle dictionary goals"""
    print("\n🧪 Testing goal system structure...")
    
    try:
        from src.core.goal_system import GoalSystem
        from src.core.llm_provider import LLMProvider
        
        config_manager = ConfigManager()
        config = config_manager.get_config()
        llm_provider = LLMProvider(config)
        
        goal_system = GoalSystem(llm_provider)
        
        # Test with proper dictionary structure
        test_goals = [
            {
                'id': 'test-1',
                'title': 'Test Goal',
                'description': 'Testing goal system',
                'status': 'active',
                'progress': 50
            }
        ]
        
        test_situation = {
            'environment': {'performance': 'normal'},
            'timestamp': '2025-01-08T10:00:00'
        }
        
        # This should not crash with "str object has no attribute get"
        result = goal_system.review_goals(test_goals, test_situation)
        print(f"✅ Goal system review completed: {type(result)}")
        print(f"   Keys: {list(result.keys())}")
        
        return True
        
    except Exception as e:
        print(f"❌ Goal system test failed: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Testing Debug Fixes\n")
    
    context_success = test_context_manager()
    goal_success = test_goal_system()
    
    if context_success and goal_success:
        print("\n🎉 SUCCESS: All debug fixes working correctly!")
    else:
        print("\n❌ Some tests failed")