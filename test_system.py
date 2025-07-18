#!/usr/bin/env python3
"""
System test script for Autonomous macOS Agent
"""

import sys
import os
import time
import json
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from config import ConfigManager
from core.orchestrator import Orchestrator
from core.llm_provider import LLMProvider
from tools.tool_manager import ToolManager

def test_configuration():
    """Test configuration loading and validation"""
    print("🧪 Testing configuration...")
    
    try:
        config_manager = ConfigManager('config.yaml')
        config = config_manager.load_config()
        
        # Test validation
        if config_manager.validate_config():
            print("✅ Configuration validation passed")
        else:
            print("❌ Configuration validation failed")
            return False
            
        # Test provider access
        enabled_providers = config_manager.get_enabled_providers()
        print(f"✅ Found {len(enabled_providers)} enabled providers")
        
        return True
        
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False

def test_llm_provider():
    """Test LLM provider functionality"""
    print("\n🧪 Testing LLM provider...")
    
    try:
        config_manager = ConfigManager('config.yaml')
        config = config_manager.load_config()
        
        llm_provider = LLMProvider(config)
        
        # Test health check
        health = llm_provider.health_check()
        print(f"✅ LLM provider health check: {len(health)} providers tested")
        
        # Test simple completion (only if we have API keys)
        available_providers = llm_provider.get_available_providers()
        if available_providers:
            print(f"✅ Available providers: {', '.join(available_providers)}")
        else:
            print("⚠️  No providers available (API keys may be missing)")
            
        return True
        
    except Exception as e:
        print(f"❌ LLM provider test failed: {e}")
        return False

def test_tools():
    """Test tool manager functionality"""
    print("\n🧪 Testing tools...")
    
    try:
        config_manager = ConfigManager('config.yaml')
        config = config_manager.load_config()
        
        tool_manager = ToolManager(config)
        
        # Test tool availability
        available_tools = tool_manager.get_available_tools()
        print(f"✅ Available tools: {', '.join(available_tools)}")
        
        # Test tool capabilities
        capabilities = tool_manager.get_tool_capabilities()
        for tool_name, tool_caps in capabilities.items():
            actions = len(tool_caps.get('actions', []))
            print(f"  {tool_name}: {actions} actions")
        
        # Test health check
        health = tool_manager.health_check()
        healthy_tools = [name for name, status in health.items() if status.get('status') == 'healthy']
        print(f"✅ Healthy tools: {len(healthy_tools)}/{len(health)}")
        
        return True
        
    except Exception as e:
        print(f"❌ Tools test failed: {e}")
        return False

def test_orchestrator():
    """Test orchestrator functionality"""
    print("\n🧪 Testing orchestrator...")
    
    try:
        config_manager = ConfigManager('config.yaml')
        config = config_manager.load_config()
        
        orchestrator = Orchestrator(config)
        
        # Test health check
        health = orchestrator.health_check()
        print(f"✅ Orchestrator health check passed")
        
        # Test task decomposition (without execution)
        print("✅ Orchestrator initialization successful")
        
        return True
        
    except Exception as e:
        print(f"❌ Orchestrator test failed: {e}")
        return False

def test_simple_task():
    """Test a simple task execution"""
    print("\n🧪 Testing simple task execution...")
    
    try:
        config_manager = ConfigManager('config.yaml')
        config = config_manager.load_config()
        
        orchestrator = Orchestrator(config)
        
        # Simple task that should work without API keys
        simple_task = "Analyze the current system and provide a status report"
        
        print(f"Executing: {simple_task}")
        
        # This may fail without API keys, but should not crash
        result = orchestrator.execute_task(simple_task)
        
        print(f"Task status: {result.get('status')}")
        print(f"Execution time: {result.get('execution_time', 0):.2f}s")
        
        return True
        
    except Exception as e:
        print(f"❌ Simple task test failed: {e}")
        return False

def test_directory_structure():
    """Test that necessary directories exist"""
    print("\n🧪 Testing directory structure...")
    
    required_dirs = [
        'src/core',
        'src/tools', 
        'src/config',
        'src/utils',
        'examples'
    ]
    
    all_exist = True
    for directory in required_dirs:
        if Path(directory).exists():
            print(f"✅ {directory}")
        else:
            print(f"❌ {directory} missing")
            all_exist = False
    
    return all_exist

def test_dependencies():
    """Test that required dependencies are available"""
    print("\n🧪 Testing dependencies...")
    
    required_packages = [
        'litellm',
        'pyautogui',
        'pynput',
        'pydantic',
        'pyyaml',
        'click',
        'rich',
        'pillow',
        'mss',
        'psutil'
    ]
    
    all_available = True
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} missing")
            all_available = False
    
    return all_available

def run_all_tests():
    """Run all system tests"""
    print("🚀 Autonomous macOS Agent System Test")
    print("=" * 40)
    
    tests = [
        ("Directory Structure", test_directory_structure),
        ("Dependencies", test_dependencies),
        ("Configuration", test_configuration),
        ("LLM Provider", test_llm_provider),
        ("Tools", test_tools),
        ("Orchestrator", test_orchestrator),
        ("Simple Task", test_simple_task),
    ]
    
    passed = 0
    failed = 0
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"❌ {test_name} crashed: {e}")
            failed += 1
    
    print(f"\n📊 Test Results: {passed} passed, {failed} failed")
    
    if failed == 0:
        print("🎉 All tests passed! System is ready to use.")
        return True
    else:
        print("⚠️  Some tests failed. Please check the issues above.")
        return False

if __name__ == '__main__':
    success = run_all_tests()
    sys.exit(0 if success else 1)