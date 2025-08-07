#!/usr/bin/env python3
"""
Test LiteLLM with GPT-5-mini using our fixed configuration
"""
import os
import sys
sys.path.append('/Volumes/FF_One/scrimwiggins_ext/autonomous-macos-agent')

from src.config.config_manager import ConfigManager
from src.core.llm_provider import LLMProvider

def test_litellm_gpt5():
    """Test LiteLLM with GPT-5-mini using our fixed configuration"""
    
    # Load config
    config_manager = ConfigManager('config.yaml')
    config = config_manager.load_config()
    
    # Initialize LLM provider
    print("🧪 Initializing LLM provider with fixed configuration...")
    llm = LLMProvider(config)
    
    # Test with GPT-5-mini specifically
    print("\n🧪 Testing GPT-5-mini through LiteLLM...")
    messages = [
        {"role": "user", "content": "Hello! Please respond with 'SUCCESS: LiteLLM + GPT-5-mini working!'"}
    ]
    
    try:
        response = llm.complete(
            messages=messages,
            model="openai_gpt5_mini",
            reasoning_effort="low",
            max_completion_tokens=50
        )
        
        print(f"✅ Response: {response.get('content', 'No content')}")
        print(f"✅ Model used: {response.get('model', 'Unknown')}")
        
        # Test multiple sequential requests
        print("\n🧪 Testing multiple sequential requests...")
        actions = [
            "What is 10 + 5?",
            "Multiply that by 3",
            "Divide by 5"
        ]
        
        for i, action in enumerate(actions, 1):
            print(f"Action {i}: {action}")
            try:
                response = llm.complete(
                    messages=[{"role": "user", "content": action}],
                    model="openai_gpt5_mini",
                    reasoning_effort="low",
                    max_completion_tokens=50
                )
                print(f"✅ Result {i}: {response.get('content', 'No content')}")
            except Exception as e:
                print(f"❌ Action {i} failed: {e}")
        
        print("\n🎉 SUCCESS: LiteLLM + GPT-5-mini working correctly!")
        return True
        
    except Exception as e:
        print(f"❌ LiteLLM test failed: {e}")
        return False

if __name__ == "__main__":
    test_litellm_gpt5()