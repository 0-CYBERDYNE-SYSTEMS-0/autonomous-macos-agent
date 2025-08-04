#!/usr/bin/env python3
"""
Test script for the Enhanced Monitoring System

This demonstrates the new multi-modal monitoring capabilities.
"""

import time
import asyncio
from src.core.enhanced_monitoring import (
    EnhancedMonitoringSystem, 
    AgentEvent, 
    EventType,
    quick_start_monitoring
)

def test_enhanced_monitoring():
    """Test the enhanced monitoring system"""
    print("🚀 Starting Enhanced Monitoring System Test...")
    
    # Create monitoring system
    monitor = quick_start_monitoring()
    
    print("✅ Enhanced monitoring started!")
    print("🌐 Web dashboard should open at: http://localhost:8080")
    print("🖥️  You can also run monitor.show_terminal_dashboard() for terminal view")
    print("📱 macOS menu bar app should appear (if rumps is installed)")
    print("\n🔥 Simulating agent events...")
    
    # Simulate various agent events
    events = [
        AgentEvent(
            id="test_1",
            type=EventType.STATUS_CHANGE,
            title="Agent Awakening",
            description="The autonomous agent is starting up and initializing all systems",
            timestamp=time.time(),
            importance=8,
            category="system",
            data={"startup_time": time.time()},
            status="success"
        ),
        AgentEvent(
            id="test_2", 
            type=EventType.DECISION_MADE,
            title="Planning Screenshot Analysis",
            description="Decided to take a screenshot to understand the current desktop state",
            timestamp=time.time() + 1,
            importance=6,
            category="planning",
            data={"tool": "screenshot", "reasoning": "visual assessment needed"},
            status="info"
        ),
        AgentEvent(
            id="test_3",
            type=EventType.ACTION_START,
            title="Taking Screenshot",
            description="Executing screenshot tool to capture current desktop state",
            timestamp=time.time() + 2,
            importance=5,
            category="action",
            data={"tool": "screenshot", "parameters": {"full_screen": True}},
            status="info"
        ),
        AgentEvent(
            id="test_4",
            type=EventType.ACTION_COMPLETE,
            title="Screenshot Captured Successfully",
            description="Successfully captured desktop screenshot (1920x1080, saved to /tmp/screenshot.png)",
            timestamp=time.time() + 3,
            importance=5,
            category="action",
            data={"file_path": "/tmp/screenshot.png", "dimensions": "1920x1080"},
            status="success"
        ),
        AgentEvent(
            id="test_5",
            type=EventType.LEARNING,
            title="Visual Analysis Complete",
            description="Analyzed screenshot and identified 3 application windows, dock at bottom, menu bar at top",
            timestamp=time.time() + 4,
            importance=7,
            category="learning",
            data={"windows_detected": 3, "ui_elements": ["dock", "menu_bar"]},
            status="success"
        ),
        AgentEvent(
            id="test_6",
            type=EventType.ERROR,
            title="Network Connection Failed",
            description="Unable to connect to external API service (timeout after 30s)",
            timestamp=time.time() + 5,
            importance=8,
            category="error",
            data={"error_code": "TIMEOUT", "service": "external_api", "duration": 30},
            status="error"
        ),
        AgentEvent(
            id="test_7",
            type=EventType.MILESTONE,
            title="Goal Achievement: Desktop Analysis",
            description="Successfully completed desktop analysis task with 95% confidence",
            timestamp=time.time() + 6,
            importance=9,
            category="milestone", 
            data={"goal": "desktop_analysis", "confidence": 0.95, "completion_time": 5.2},
            status="success"
        )
    ]
    
    # Send events with delays to simulate real-time activity
    for i, event in enumerate(events):
        print(f"📝 Logging event {i+1}/7: {event.title}")
        monitor.log_event(event)
        time.sleep(2)  # 2 second delay between events
    
    print("\n✨ Test complete! Check your dashboard for real-time updates.")
    print("📊 Current stats:")
    stats = monitor.get_stats()
    for key, value in stats.items():
        print(f"   {key}: {value}")
    
    print("\n🎯 To continue monitoring:")
    print("   - Keep this script running to maintain the web dashboard")
    print("   - Open http://localhost:8080 in your browser")
    print("   - Check your macOS menu bar for agent status")
    print("   - Press Ctrl+C to stop")
    
    try:
        # Keep running to maintain dashboard
        print("\n⏳ Monitoring system running... (Press Ctrl+C to stop)")
        while True:
            time.sleep(10)
            
            # Send periodic heartbeat
            heartbeat = AgentEvent(
                id=f"heartbeat_{int(time.time())}",
                type=EventType.STATUS_CHANGE,
                title="System Heartbeat",
                description=f"Agent monitoring system is running smoothly (uptime: {stats['uptime_formatted']})",
                timestamp=time.time(),
                importance=3,
                category="system",
                data={"uptime": time.time() - stats['uptime_start']},
                status="success"
            )
            monitor.log_event(heartbeat)
            
    except KeyboardInterrupt:
        print("\n👋 Shutting down enhanced monitoring system...")
        return monitor

if __name__ == "__main__":
    monitor = test_enhanced_monitoring()
    print("✅ Enhanced monitoring test completed!")