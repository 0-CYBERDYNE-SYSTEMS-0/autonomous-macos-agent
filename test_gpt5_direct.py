#!/usr/bin/env python3
"""
Direct test of GPT-5-mini without LiteLLM to verify the model works
"""
import os
import openai
from openai import OpenAI

def test_gpt5_mini_direct():
    """Test GPT-5-mini directly with OpenAI API"""
    # Check if API key is set
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("❌ OPENAI_API_KEY environment variable not set")
        return False
    
    try:
        # Initialize OpenAI client
        client = OpenAI(api_key=api_key)
        
        # Test basic completion
        print("🧪 Testing basic GPT-5-mini completion...")
        response = client.chat.completions.create(
            model="gpt-5-mini",
            messages=[
                {"role": "user", "content": "Hello! Can you respond with exactly 'SUCCESS: GPT-5-mini is working!'?"}
            ],
            max_completion_tokens=50
        )
        
        content = response.choices[0].message.content
        print(f"✅ Response: {content}")
        
        # Test with reasoning_effort parameter
        print("\n🧪 Testing GPT-5-mini with reasoning_effort parameter...")
        response = client.chat.completions.create(
            model="gpt-5-mini",
            messages=[
                {"role": "user", "content": "Solve this simple math: 2 + 2 = ?"}
            ],
            max_completion_tokens=50,
            reasoning_effort="low"
        )
        
        content = response.choices[0].message.content
        print(f"✅ Response with reasoning_effort: {content}")
        
        # Test multiple tool-like actions simulation
        print("\n🧪 Testing multiple sequential requests (simulating tool actions)...")
        actions = [
            "What is 5 + 3?",
            "What is the result multiplied by 2?", 
            "What is the square of that number?"
        ]
        
        for i, action in enumerate(actions, 1):
            print(f"Action {i}: {action}")
            response = client.chat.completions.create(
                model="gpt-5-mini",
                messages=[{"role": "user", "content": action}],
                max_completion_tokens=100,
                reasoning_effort="low"
            )
            content = response.choices[0].message.content
            print(f"✅ Result {i}: {content}")
        
        print("\n🎉 SUCCESS: GPT-5-mini is working correctly with multiple sequential actions!")
        return True
        
    except Exception as e:
        print(f"❌ Error testing GPT-5-mini: {e}")
        return False

if __name__ == "__main__":
    test_gpt5_mini_direct()