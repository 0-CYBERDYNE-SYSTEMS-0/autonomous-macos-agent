#!/usr/bin/env python3
"""Test simple debug fixes"""

import sys
import os

# Set tokenizers parallelism before any imports
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

sys.path.append('/Volumes/FF_One/scrimwiggins_ext/autonomous-macos-agent')

def test_context_manager():
    """Test context manager model detection"""
    print("🧪 Testing context manager model detection...")
    
    try:
        from src.core.context_manager import ContextManager
        
        # Test model detection for GPT-5 variants
        context_manager = ContextManager("openai_gpt5_mini")
        print(f"✅ Model 'openai_gpt5_mini' -> Context manager initialized")
        
        return True
        
    except Exception as e:
        print(f"❌ Context manager test failed: {e}")
        return False

def test_tool_manager_method():
    """Test that tool manager has execute_tool method"""
    print("\n🧪 Testing tool manager method...")
    
    try:
        from src.tools.tool_manager import ToolManager
        from src.config.config_manager import ConfigManager
        
        config_manager = ConfigManager()
        config = config_manager.get_config()
        
        tool_manager = ToolManager(config)
        
        # Check if execute_tool method exists
        if hasattr(tool_manager, 'execute_tool'):
            print("✅ ToolManager.execute_tool method exists")
        else:
            print("❌ ToolManager.execute_tool method missing")
            return False
            
        if hasattr(tool_manager, 'execute_action'):
            print("❌ Old execute_action method still exists (should be removed)")
            return False
        else:
            print("✅ Old execute_action method correctly not found")
        
        return True
        
    except Exception as e:
        print(f"❌ Tool manager test failed: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Testing Simple Debug Fixes")
    print(f"✅ TOKENIZERS_PARALLELISM set to: {os.environ.get('TOKENIZERS_PARALLELISM')}\n")
    
    context_success = test_context_manager()
    tool_success = test_tool_manager_method()
    
    if context_success and tool_success:
        print("\n🎉 SUCCESS: Critical debug fixes verified!")
    else:
        print("\n❌ Some tests failed")