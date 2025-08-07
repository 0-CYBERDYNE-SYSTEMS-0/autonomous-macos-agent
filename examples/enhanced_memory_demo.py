#!/usr/bin/env python3
"""
Enhanced Memory System Demo

Demonstrates the hierarchical memory architecture and context management
for long-running autonomous agents.
"""

import asyncio
import logging
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config.models import Config, LLMConfig, LLMProviderConfig
from src.core.enhanced_autonomous_core import EnhancedAutonomousCore
from src.core.memory_integration import MemoryIntegrator

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

async def demo_enhanced_memory():
    """Demonstrate enhanced memory capabilities"""
    
    print("🧠 Enhanced Memory System Demo")
    print("=" * 50)
    
    # Create a minimal config for demo
    config = Config(
        llm=LLMConfig(
            providers={
                "mock": LLMProviderConfig(
                    model="mock-model",
                    enabled=True
                )
            },
            default_provider="mock"
        )
    )
    
    # Initialize memory integrator
    memory_integrator = MemoryIntegrator(config)
    
    print("\n1. Testing Memory Block System")
    print("-" * 30)
    
    # Initialize core identity
    identity_content = """
    I am an autonomous macOS agent designed for long-term operation.
    My core capabilities include:
    - System automation and control
    - Learning from experiences
    - Maintaining context across sessions
    - Adaptive goal management
    """
    
    memory_integrator.initialize_core_identity(identity_content)
    print("✅ Core identity initialized")
    
    # Set initial goals
    initial_goals = [
        "Learn about the current system environment",
        "Establish effective operational patterns",
        "Maintain system health and performance"
    ]
    
    memory_integrator.set_current_goals(initial_goals)
    print(f"✅ Initial goals set: {len(initial_goals)} goals")
    
    print("\n2. Testing Experience Storage and Retrieval")
    print("-" * 40)
    
    # Store various experiences
    experiences = [
        {
            'type': 'system_observation',
            'timestamp': '2025-01-18T10:00:00',
            'content': 'System running macOS 14.2, 16GB RAM available',
            'importance': 'medium'
        },
        {
            'type': 'action_execution',
            'timestamp': '2025-01-18T10:05:00',
            'action': 'screenshot',
            'result': 'success',
            'details': 'Captured desktop state successfully'
        },
        {
            'type': 'learning_event',
            'timestamp': '2025-01-18T10:10:00',
            'content': 'Discovered that screenshot tool works best with 2-second delay',
            'confidence': 0.8
        },
        {
            'type': 'error_recovery',
            'timestamp': '2025-01-18T10:15:00',
            'error': 'Permission denied for system preferences',
            'solution': 'Request user to grant accessibility permissions',
            'success': True
        }
    ]
    
    for exp in experiences:
        success = memory_integrator.store_experience(exp)
        print(f"✅ Stored experience: {exp['type']} - {'Success' if success else 'Failed'}")
    
    print("\n3. Testing Context Retrieval")
    print("-" * 30)
    
    # Test different queries
    queries = [
        "screenshot tool usage and results",
        "system information and capabilities", 
        "error handling and recovery patterns",
        "learning events and discoveries"
    ]
    
    for query in queries:
        context = memory_integrator.get_optimized_context(query, max_tokens=500)
        print(f"\nQuery: '{query}'")
        print(f"Retrieved context ({len(context)} chars):")
        print(context[:200] + "..." if len(context) > 200 else context)
    
    print("\n4. Memory Statistics")
    print("-" * 20)
    
    stats = memory_integrator.get_memory_statistics()
    print(f"Enhanced Memory:")
    print(f"  - Working memory: {stats['enhanced_memory']['working_memory_size']} items")
    print(f"  - Episodic chunks: {stats['enhanced_memory']['episodic_chunks']} items")
    print(f"  - Memory blocks: {stats['enhanced_memory']['memory_blocks']}")
    print(f"  - Semantic search: {'Enabled' if stats['enhanced_memory']['semantic_search_enabled'] else 'Disabled'}")
    
    print(f"\nIntegration Status:")
    print(f"  - Total experiences: {stats['integration_status']['total_experiences']}")
    print(f"  - Memory blocks: {stats['integration_status']['memory_blocks_count']}")
    print(f"  - Consolidation: {'Running' if stats['integration_status']['consolidation_running'] else 'Stopped'}")
    
    print("\n5. Testing Background Consolidation")
    print("-" * 35)
    
    # Start background consolidation
    await memory_integrator.start_background_consolidation()
    print("✅ Background consolidation started")
    
    # Wait a bit to see consolidation in action
    await asyncio.sleep(2)
    
    # Stop consolidation
    await memory_integrator.stop_background_consolidation()
    print("✅ Background consolidation stopped")
    
    print("\n6. Memory Export")
    print("-" * 15)
    
    memory_export = memory_integrator.export_memory_state()
    print(f"✅ Memory state exported:")
    print(f"  - Timestamp: {memory_export['timestamp']}")
    print(f"  - Memory blocks: {len(memory_export['memory_blocks'])}")
    print(f"  - Working memory size: {memory_export['working_memory_size']}")
    print(f"  - Episodic chunks: {memory_export['episodic_chunks_count']}")
    
    print("\n🎉 Enhanced Memory System Demo Complete!")
    print("\nKey Benefits Demonstrated:")
    print("- ✅ Hierarchical memory with working/episodic/semantic tiers")
    print("- ✅ Persistent memory blocks for core context")
    print("- ✅ Semantic retrieval for relevant context")
    print("- ✅ Background consolidation for optimization")
    print("- ✅ Context-aware experience storage")
    print("- ✅ Memory export for analysis and backup")

async def demo_enhanced_autonomous_core():
    """Demonstrate the enhanced autonomous core (brief demo)"""
    
    print("\n" + "=" * 60)
    print("🤖 Enhanced Autonomous Core Demo")
    print("=" * 60)
    
    # Create config
    config = Config(
        llm=LLMConfig(
            providers={
                "mock": LLMProviderConfig(
                    model="mock-model",
                    enabled=True
                )
            },
            default_provider="mock"
        )
    )
    
    # Initialize enhanced core
    enhanced_core = EnhancedAutonomousCore(config)
    
    print("\n1. Enhanced Wake Up Process")
    print("-" * 30)
    
    # Wake up with enhanced memory
    awakening_result = await enhanced_core.wake_up()
    
    print(f"✅ Enhanced awakening completed:")
    print(f"  - Status: {awakening_result['status']}")
    print(f"  - Goals: {len(awakening_result['goals'])} objectives")
    print(f"  - Memory stats: {awakening_result['memory_stats']['integration_status']['total_experiences']} experiences")
    
    print("\n2. Enhanced Status Check")
    print("-" * 25)
    
    status = enhanced_core.get_status()
    print(f"Enhanced Agent Status:")
    print(f"  - Running: {status['running']}")
    print(f"  - Cycle count: {status['cycle_count']}")
    print(f"  - Goals: {status['current_goals_count']}")
    print(f"  - Enhanced features:")
    for feature, enabled in status['enhanced_features'].items():
        print(f"    - {feature}: {'✅' if enabled else '❌'}")
    
    print("\n3. Brief Autonomous Operation")
    print("-" * 32)
    
    print("Starting brief autonomous operation (5 cycles)...")
    
    # Run for a few cycles
    try:
        # This would run the autonomous loop, but we'll skip for demo
        print("⏭️  Skipping actual autonomous run for demo safety")
        print("   (In real usage, call: await enhanced_core.run_autonomously())")
    except Exception as e:
        print(f"Demo run completed: {e}")
    
    # Shutdown
    await enhanced_core._enhanced_shutdown()
    print("✅ Enhanced shutdown completed")
    
    print("\n🎉 Enhanced Autonomous Core Demo Complete!")

async def main():
    """Main demo function"""
    try:
        # Run memory system demo
        await demo_enhanced_memory()
        
        # Run enhanced core demo
        await demo_enhanced_autonomous_core()
        
    except KeyboardInterrupt:
        print("\n⚠️  Demo interrupted by user")
    except Exception as e:
        print(f"\n❌ Demo error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("🚀 Starting Enhanced Memory System Demos...")
    print("Press Ctrl+C to interrupt at any time")
    
    asyncio.run(main())