#!/usr/bin/env python3
"""
Model Configuration Validator
Tests and displays LLM provider configuration and health status
"""

import sys
import json
from pathlib import Path
from typing import Dict, Any

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.config import ConfigManager
from src.core.llm_provider import LLMProvider
from src.utils.logger import setup_logging

def check_model_configuration():
    """Check and display model configuration"""
    print("🔍 Checking Model Configuration...")
    print("=" * 50)
    
    try:
        # Load configuration
        config_manager = ConfigManager("config.yaml")
        config = config_manager.load_config()
        
        # Initialize LLM provider (this will log configuration)
        llm_provider = LLMProvider(config)
        
        # Get model info
        model_info = llm_provider.get_model_info()
        
        print("\n📊 Configuration Summary:")
        print(f"Default Provider: {model_info['default_provider']}")
        print(f"Fallback Chain: {' → '.join(model_info['fallback_providers'])}")
        
        print("\n🤖 Provider Details:")
        for provider_name, details in model_info['providers'].items():
            status = "✅ ENABLED" if details['enabled'] else "❌ DISABLED"
            api_key_status = "🔑 SET" if details['has_api_key'] else "❌ MISSING"
            
            print(f"  {provider_name}: {status}")
            print(f"    Model: {details['model']}")
            if details['api_base']:
                print(f"    API Base: {details['api_base']}")
            if provider_name not in ['ollama', 'lmstudio']:
                print(f"    API Key: {api_key_status}")
            print()
        
        return llm_provider
        
    except Exception as e:
        print(f"❌ Configuration Error: {e}")
        return None

def test_provider_health(llm_provider: LLMProvider):
    """Test health of all enabled providers"""
    print("🏥 Testing Provider Health...")
    print("=" * 50)
    
    try:
        health_results = llm_provider.health_check()
        
        for provider_name, is_healthy in health_results.items():
            status = "✅ HEALTHY" if is_healthy else "❌ FAILED"
            print(f"  {provider_name}: {status}")
        
        healthy_count = sum(health_results.values())
        total_count = len(health_results)
        
        print(f"\n📈 Health Summary: {healthy_count}/{total_count} providers healthy")
        
        if healthy_count == 0:
            print("⚠️  No providers are working! Check your API keys and local services.")
        elif healthy_count < total_count:
            print("⚠️  Some providers are failing. Check logs for details.")
        else:
            print("🎉 All providers are working!")
            
        return health_results
        
    except Exception as e:
        print(f"❌ Health Check Error: {e}")
        return {}

def check_local_services():
    """Check if local services (Ollama, LM Studio) are running"""
    print("\n🔌 Checking Local Services...")
    print("=" * 50)
    
    import requests
    
    # Check Ollama
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json().get('models', [])
            print(f"  Ollama: ✅ RUNNING ({len(models)} models available)")
            for model in models[:3]:  # Show first 3 models
                print(f"    - {model['name']}")
            if len(models) > 3:
                print(f"    ... and {len(models) - 3} more")
        else:
            print(f"  Ollama: ❌ RESPONDING WITH ERROR {response.status_code}")
    except requests.exceptions.RequestException:
        print("  Ollama: ❌ NOT RUNNING (http://localhost:11434)")
    
    # Check LM Studio
    try:
        response = requests.get("http://localhost:1234/v1/models", timeout=5)
        if response.status_code == 200:
            models = response.json().get('data', [])
            print(f"  LM Studio: ✅ RUNNING ({len(models)} models loaded)")
            for model in models[:3]:  # Show first 3 models
                print(f"    - {model.get('id', 'unknown')}")
            if len(models) > 3:
                print(f"    ... and {len(models) - 3} more")
        else:
            print(f"  LM Studio: ❌ RESPONDING WITH ERROR {response.status_code}")
    except requests.exceptions.RequestException:
        print("  LM Studio: ❌ NOT RUNNING (http://localhost:1234)")

def display_recommendations():
    """Display model recommendations"""
    print("\n💡 Model Recommendations:")
    print("=" * 50)
    
    recommendations = {
        "Groq": {
            "Best for Speed": "llama-3.3-70b-versatile",
            "Vision Tasks": "meta-llama/llama-4-scout-17b-16e-instruct",
            "Tool Use": "meta-llama/llama-4-maverick-17b-128e-instruct"
        },
        "Ollama": {
            "Best Overall": "llama3.3",
            "Reasoning": "deepseek-r1",
            "Coding": "qwen3:32b",
            "Lightweight": "phi4"
        },
        "LM Studio": {
            "Agents": "Dolphin 3.0 Llama 3.1 8B",
            "Reasoning": "DeepSeek-R1",
            "Creative": "Mistral 7B",
            "Large Context": "Qwen3 32B"
        }
    }
    
    for provider, models in recommendations.items():
        print(f"\n{provider}:")
        for use_case, model in models.items():
            print(f"  {use_case}: {model}")

def main():
    """Main validation function"""
    print("🤖 Autonomous macOS Agent - Model Configuration Validator")
    print("=" * 60)
    
    # Setup minimal logging
    setup_logging(level="ERROR")  # Suppress logs during check
    
    # Check configuration
    llm_provider = check_model_configuration()
    if not llm_provider:
        sys.exit(1)
    
    # Check local services
    check_local_services()
    
    # Test provider health
    health_results = test_provider_health(llm_provider)
    
    # Display recommendations
    display_recommendations()
    
    # Summary
    print("\n🎯 Quick Setup Tips:")
    print("=" * 50)
    print("1. For Ollama: Run 'ollama pull llama3.3' to get the recommended model")
    print("2. For LM Studio: Download and load a model, then update config.yaml")
    print("3. Check API keys are set in environment variables")
    print("4. Run 'uv run python check_models.py' anytime to validate setup")
    
    # Exit with appropriate code
    healthy_count = sum(health_results.values()) if health_results else 0
    if healthy_count > 0:
        print("\n✅ At least one provider is working - you're ready to go!")
        sys.exit(0)
    else:
        print("\n❌ No providers are working - check your configuration")
        sys.exit(1)

if __name__ == "__main__":
    main()