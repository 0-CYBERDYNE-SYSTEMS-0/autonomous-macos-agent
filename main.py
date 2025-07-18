#!/usr/bin/env python3
"""
Autonomous macOS Agent - Main Entry Point
Advanced AI-powered automation system for macOS

This is the main entry point for the autonomous macOS agent system.
The agent can run in two modes:
1. Autonomous Mode (default): The agent wakes up and operates independently
2. Legacy Mode: Task-based execution with human input
"""

import sys
import os
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

def main():
    """Main entry point"""
    
    # Check if we should run in autonomous mode by default
    if len(sys.argv) == 1 or (len(sys.argv) == 2 and sys.argv[1] in ['--help', '-h']):
        # Show help or run autonomous mode
        from src.cli import cli
        cli()
    elif sys.argv[1] == 'autonomous' or sys.argv[1] == 'wake-up':
        # Run autonomous mode directly
        from src.autonomous_runner import main as autonomous_main
        # Remove the first argument and pass the rest
        sys.argv = ['autonomous-runner'] + sys.argv[2:]
        autonomous_main()
    else:
        # Use CLI interface
        from src.cli import cli
        cli()

if __name__ == '__main__':
    main()