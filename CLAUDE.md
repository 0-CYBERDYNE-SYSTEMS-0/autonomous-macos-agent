# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

This is an autonomous macOS agent with creative autonomy capabilities that operates independently. The agent can wake up, set its own goals, take actions, and develop its personality while maintaining safety and learning from experiences.

## Key Commands

### Setup and Installation
```bash
# Install dependencies with UV (required)
uv sync

# Activate virtual environment created by UV
source .venv/bin/activate
```

### Running the Agent
```bash
# Run the autonomous agent (main entry point)
uv run python -m src.autonomous_runner

# Or directly with Python after activating venv
python -m src.autonomous_runner

# Run with specific config
python -m src.autonomous_runner --config custom-config.yaml

# Run in daemon mode
python main.py autonomous --daemon

# Enable verbose logging
python main.py autonomous --verbose
```

### Testing
```bash
# Run all tests
python -m pytest tests/

# Run system tests
python test_system.py

# Test creative autonomy features
python test_creative_autonomy.py

# Test Ollama models
python test_ollama_models.py

# Validate configuration
python main.py validate
```

### Code Quality
```bash
# Format code with Black
black src/

# Lint with Ruff
ruff check src/

# Type checking with MyPy
mypy src/
```

### Monitoring and Control
```bash
# Check agent status
python main.py status

# View current goals
python main.py goals

# Monitor performance
python main.py performance

# Pause/resume/stop agent
python main.py pause
python main.py resume
python main.py stop
```

## Architecture Overview

### Core Systems

The agent is built around several interconnected systems:

1. **AutonomousCore** (`src/core/autonomous_core.py`): Main decision-making and action loop that coordinates all other systems

2. **IdentitySystem** (`src/core/identity_system.py`): Manages agent's self-awareness, values, and personality traits

3. **MemorySystem** (`src/core/memory_system.py`): SQLite-based persistent memory for learning from experiences

4. **GoalSystem** (`src/core/goal_system.py`): Generates and manages autonomous objectives with creative and practical goals

5. **EnvironmentalAssessment** (`src/core/environmental_assessment.py`): Provides situational awareness by monitoring system state

6. **LLMProvider** (`src/core/llm_provider.py`): Unified interface for multiple LLM providers (OpenAI, Anthropic, Groq, Ollama, etc.)

7. **ToolManager** (`src/tools/tool_manager.py`): Manages macOS-specific tools (screenshot, mouse, keyboard, app control)

### Decision Flow

```
1. Wake Up → Load Identity & Memory
2. Assess Environment → Generate Goals
3. Decision Cycle:
   - Analyze current state
   - Generate reasoning with creative considerations
   - Plan action balancing efficiency and self-expression
   - Execute action through tools
   - Learn from results → Update memory
4. Repeat until session limit or manual stop
```

### Safety Architecture

- Multi-layer validation before any action
- Identity-based value alignment check
- Environmental context consideration
- Resource monitoring and limits
- Action safety scoring
- Emergency stop mechanisms

## Configuration

Main configuration is in `config.yaml`:
- Agent settings: cycle intervals, max cycles, safety mode
- LLM providers: Multiple providers with fallback support
- Tool settings: Enable/disable specific macOS tools
- Safety limits: Max task duration, daily limits, restricted apps

## Key Design Principles

1. **Creative Autonomy**: The agent balances practical tasks with creative self-expression
2. **True Autonomy**: Operates independently without human input after startup
3. **Safety First**: Multiple validation layers prevent harmful actions
4. **Continuous Learning**: Every action updates persistent memory
5. **macOS Native**: Built specifically for macOS with native tool integration

## Development Notes

- The agent uses UV for dependency management (modern Python packaging)
- All LLM interactions go through LiteLLM for provider abstraction
- Memory uses SQLite for persistence across sessions
- Tools use PyAutoGUI, PyObjC, and other macOS-specific libraries
- Extensive logging throughout for debugging and monitoring

## Testing Approach

- Unit tests for individual components (when implemented)
- Integration tests for system interactions
- Mock LLM providers for testing without API keys
- Safety validation tests
- Creative autonomy behavior tests