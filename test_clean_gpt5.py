#!/usr/bin/env python3
"""Test clean GPT-5 implementation"""

import sys
import os
sys.path.append('/Volumes/FF_One/scrimwiggins_ext/autonomous-macos-agent')

from src.config.config_manager import ConfigManager
from src.core.llm_provider import LLMProvider

def test_gpt5_mini():
    """Test GPT-5-mini with clean configuration"""
    print("🧪 Testing clean GPT-5-mini configuration...")
    
    try:
        # Load config
        config_manager = ConfigManager()
        config = config_manager.get_config()
        
        # Initialize provider
        provider = LLMProvider(config)
        
        # Test simple completion
        messages = [{"role": "user", "content": "What is 5 + 3?"}]
        response = provider.complete(messages, model="openai_gpt5_mini")
        
        print(f"✅ GPT-5-mini Response: {response['content']}")
        print(f"✅ Model Used: {response.get('model', 'unknown')}")
        
        return True
        
    except Exception as e:
        print(f"❌ GPT-5-mini test failed: {e}")
        return False

def test_gpt5_nano():
    """Test GPT-5-nano with clean configuration"""
    print("\n🧪 Testing clean GPT-5-nano configuration...")
    
    try:
        # Load config
        config_manager = ConfigManager()
        config = config_manager.get_config()
        
        # Initialize provider
        provider = LLMProvider(config)
        
        # Test simple completion
        messages = [{"role": "user", "content": "What is 7 + 2?"}]
        response = provider.complete(messages, model="openai_gpt5_nano")
        
        print(f"✅ GPT-5-nano Response: {response['content']}")
        print(f"✅ Model Used: {response.get('model', 'unknown')}")
        
        return True
        
    except Exception as e:
        print(f"❌ GPT-5-nano test failed: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Testing Clean GPT-5 Implementation\n")
    
    mini_success = test_gpt5_mini()
    nano_success = test_gpt5_nano()
    
    if mini_success and nano_success:
        print("\n🎉 SUCCESS: Both GPT-5-mini and GPT-5-nano working correctly!")
    else:
        print("\n❌ Some tests failed")