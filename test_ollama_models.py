#!/usr/bin/env python3
"""
Test Ollama Models
Quick script to test your specific Ollama models
"""

import sys
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.config import ConfigManager
from src.core.llm_provider import LLMProvider

def test_ollama_model(model_name: str):
    """Test a specific Ollama model"""
    print(f"\n🧪 Testing Ollama model: {model_name}")
    print("=" * 50)
    
    try:
        # Create temporary config with this model
        config_manager = ConfigManager("config.yaml")
        config = config_manager.load_config()
        
        # Update the ollama model
        config.llm.providers['ollama'].model = model_name
        
        # Create LLM provider
        llm_provider = LLMProvider(config)
        
        # Test message
        test_message = [{"role": "user", "content": "Hello! Can you tell me about yourself in one sentence?"}]
        
        # Try completion
        response = llm_provider.complete(test_message, model="ollama")
        
        print(f"✅ SUCCESS: {model_name}")
        print(f"Response: {response.get('content', 'No content')[:100]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ FAILED: {model_name}")
        print(f"Error: {e}")
        return False

def main():
    """Test your available Ollama models"""
    print("🤖 Testing Your Ollama Models")
    print("=" * 60)
    
    # Your available models
    models_to_test = [
        "granite3.2-vision:latest",
        "qwen2.5vl:latest", 
        "deepseek-r1:latest"  # This one was in your model list
    ]
    
    results = {}
    
    for model in models_to_test:
        results[model] = test_ollama_model(model)
    
    # Summary
    print("\n📊 Test Results Summary:")
    print("=" * 50)
    
    working_models = []
    failed_models = []
    
    for model, success in results.items():
        if success:
            working_models.append(model)
            print(f"✅ {model}")
        else:
            failed_models.append(model)
            print(f"❌ {model}")
    
    print(f"\n🎯 Recommendation:")
    if working_models:
        best_model = working_models[0]  # Use first working model
        print(f"Update config.yaml to use: {best_model}")
        print(f"\nollama:")
        print(f'  model: "{best_model}"')
        print(f"  api_base: \"http://localhost:11434\"")
        print(f"  enabled: true")
    else:
        print("No models working. Check Ollama installation.")

if __name__ == "__main__":
    main()