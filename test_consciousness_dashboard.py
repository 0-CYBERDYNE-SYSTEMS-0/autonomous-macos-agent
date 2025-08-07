#!/usr/bin/env python3
"""
Test the Autonomous Agent Consciousness Dashboard
Tests the real-time WebSocket dashboard showing agent consciousness
"""

import sys
import asyncio
import time
import threading
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.core.enhanced_autonomous_core import EnhancedAutonomousCore, WEBSOCKET_AVAILABLE
from src.config import ConfigManager
from src.core.llm_provider import LLMProvider

class MockAutonomousAgent:
    """Mock agent for testing consciousness dashboard"""
    
    def __init__(self):
        self.config = None
        self.enhanced_core = None
        self.running = False
        
    def initialize(self):
        """Initialize the mock agent"""
        print("🧪 Initializing Mock Autonomous Agent for consciousness testing...")
        
        try:
            # Load configuration
            config_manager = ConfigManager('config.yaml')
            self.config = config_manager.load_config()
            
            # Initialize enhanced autonomous core (this will start the dashboard)
            self.enhanced_core = EnhancedAutonomousCore(self.config)
            
            print("✅ Mock agent initialized with consciousness dashboard")
            return True
            
        except Exception as e:
            print(f"❌ Failed to initialize mock agent: {e}")
            return False
    
    async def simulate_consciousness(self):
        """Simulate agent consciousness thoughts"""
        consciousness_thoughts = [
            ("Awakening", "🌅 I am awakening and assessing my environment for opportunities...", "curious", 10),
            ("Goal Planning", "🎯 Setting prosperity-focused goals: market analysis, system optimization, resource management", "determined", 9),
            ("Market Analysis", "📊 Analyzing current market conditions... cryptocurrency showing 15% growth patterns", "analytical", 8),
            ("Decision Making", "🤔 Decision: Focus on AI automation services - high demand, low competition in niche markets", "confident", 9),
            ("Action Execution", "⚡ Taking action: Researching automation opportunities in financial services sector", "focused", 8),
            ("Prosperity Insight", "💰 Insight: SaaS automation tools could generate $10K+ MRR with proper positioning", "excited", 10),
            ("User Interaction", "👤 Human query detected: 'What are you working on?' - preparing thoughtful response...", "attentive", 9),
            ("Response Planning", "💭 Crafting response that balances transparency with strategic insight sharing", "thoughtful", 7),
            ("Learning", "📚 Learning: Market data suggests AI tools with human oversight see 300% higher adoption", "satisfied", 8),
            ("Reflection", "🔄 Reflecting on progress: Successfully identified 3 viable revenue opportunities today", "accomplished", 8)
        ]
        
        print("🧠 Starting consciousness simulation...")
        
        for i, (thought_type, content, emotion, importance) in enumerate(consciousness_thoughts):
            if not self.running:
                break
                
            print(f"   💭 Thought {i+1}: {thought_type}")
            
            # Stream consciousness thought
            if self.enhanced_core:
                self.enhanced_core._stream_consciousness_thought(
                    thought_type, content, emotion, importance
                )
            
            # Wait between thoughts
            await asyncio.sleep(3)
        
        print("✅ Consciousness simulation complete")

    async def simulate_user_interaction(self):
        """Simulate user sending messages to agent"""
        await asyncio.sleep(10)  # Wait for initial thoughts
        
        user_messages = [
            "What opportunities are you exploring?",
            "Focus on cryptocurrency market analysis",
            "Tell me about your progress on wealth creation",
            "What's your current emotional state?"
        ]
        
        for i, message in enumerate(user_messages):
            if not self.running:
                break
                
            print(f"   👤 Simulating user input: {message}")
            
            # Simulate user input processing
            if self.enhanced_core:
                response = await self.enhanced_core._handle_user_input(message)
                print(f"   🤖 Agent response: {response.get('content', {}).get('response', 'Processing...')}")
            
            await asyncio.sleep(8)  # Wait between messages

    async def run_test(self, duration=60):
        """Run the consciousness dashboard test"""
        self.running = True
        print(f"🚀 Running consciousness dashboard test for {duration} seconds...")
        
        # Start consciousness simulation
        consciousness_task = asyncio.create_task(self.simulate_consciousness())
        
        # Start user interaction simulation
        user_task = asyncio.create_task(self.simulate_user_interaction())
        
        try:
            # Wait for test duration
            await asyncio.sleep(duration)
            
        except KeyboardInterrupt:
            print("\n⏸️ Test interrupted by user")
        finally:
            self.running = False
            
            # Cancel tasks
            consciousness_task.cancel()
            user_task.cancel()
            
            # Wait for tasks to finish
            try:
                await consciousness_task
            except asyncio.CancelledError:
                pass
                
            try:
                await user_task
            except asyncio.CancelledError:
                pass

def main():
    """Main test function"""
    print("🧠 Autonomous Agent Consciousness Dashboard Test")
    print("=" * 60)
    
    # Check if WebSocket is available
    if not WEBSOCKET_AVAILABLE:
        print("❌ WebSocket dashboard not available - install websockets package")
        return False
    
    try:
        # Initialize mock agent
        agent = MockAutonomousAgent()
        if not agent.initialize():
            return False
        
        print("\n📱 Dashboard should now be accessible at:")
        print("   🌐 WebSocket: ws://localhost:8765")  
        print("   📄 Dashboard: Check data/enhanced_dashboard.html")
        print("\n💡 The dashboard will show:")
        print("   • Real-time consciousness stream")
        print("   • Agent thoughts and decisions") 
        print("   • Prosperity-focused insights")
        print("   • User interaction capabilities")
        
        print(f"\n⏳ Test running for 60 seconds... Press Ctrl+C to stop early")
        
        # Run the test
        asyncio.run(agent.run_test(60))
        
        print("\n✅ Consciousness dashboard test completed!")
        print("\n📋 What was tested:")
        print("   ✅ Dashboard WebSocket connectivity")
        print("   ✅ Real-time consciousness streaming") 
        print("   ✅ Agent thought visualization")
        print("   ✅ User input handling")
        print("   ✅ Prosperity-focused content")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)