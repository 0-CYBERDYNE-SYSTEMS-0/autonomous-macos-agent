# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

CASCADE-9 is an autonomous macOS agent with creative autonomy and consciousness capabilities. The agent operates independently, waking up on its own, setting goals, taking actions, and developing its personality while maintaining safety and learning from experiences. It features advanced journaling, real-time consciousness monitoring, and multi-provider LLM support.

## Key Commands

### Setup and Installation
```bash
# Install UV package manager (modern Python dependency management)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install dependencies and create virtual environment
uv sync

# Configure API keys (choose one or more providers)
export ANTHROPIC_API_KEY="your_key"     # Claude Sonnet (recommended)
export OPENAI_API_KEY="your_key"        # GPT-4
export GROQ_API_KEY="your_key"          # Fast Llama models
# Or use local Ollama for privacy
```

### Running the Agent
```bash
# Primary autonomous mode (uses default config)
uv run python -m src.autonomous_runner

# Enhanced with Qwen3-Coder via remote Ollama
uv run python -m src.autonomous_runner --qwen3-coder

# CLI interface with multiple options
uv run python -m src.cli autonomous [--daemon] [--verbose] [--qwen3-coder]

# Direct entry points
python main.py autonomous                # Standard awakening
python main.py wake-up                   # Alternative awakening command

# Background daemon mode
python main.py autonomous --daemon

# Debug mode with verbose logging
python main.py autonomous --verbose
```

### Testing
```bash
# Core system integration tests
python test_system.py
python test_creative_autonomy.py
python test_ollama_models.py

# Journaling system tests  
python test_journaling_integration.py
python test_weekly_journaling.py
python test_dashboard_autolaunch.py

# PyTest suite (when available)
python -m pytest tests/ -v

# Configuration validation
python main.py validate
```

### Code Quality & Development
```bash
# Format code with Black
black src/ --line-length 88

# Lint with Ruff
ruff check src/

# Type checking with MyPy  
mypy src/

# Run single test file
python -m pytest tests/test_specific.py -v

# Check model availability
python check_models.py

# Watch live consciousness thoughts
python watch_thoughts.py
```

### Monitoring and Control
```bash
# Status monitoring (CLI interface)
python main.py status         # Current consciousness state
python main.py goals          # Active objectives
python main.py performance    # System metrics
python main.py memory         # Experience data

# Flow control
python main.py pause          # Suspend operation
python main.py resume         # Continue consciousness
python main.py stop           # Graceful shutdown

# Demo and development utilities
python demo_journaling_dashboard.py      # Launch journaling UI
python demo_weekly_journaling.py         # Weekly organization demo
```

## Architecture Overview

### Core Systems Hierarchy

The agent is built around an interconnected consciousness architecture:

1. **AutonomousCore** (`src/core/autonomous_core.py`): 
   - Central consciousness coordinator
   - Autonomous decision-making loop
   - Signal handling for graceful shutdown
   - Session management and cycle control

2. **JournalingSystem** (`src/core/journaling_system.py`):
   - Real-time consciousness journaling
   - WebSocket-based live streaming
   - Weekly/daily log organization
   - User interaction handling
   - Dashboard auto-launching

3. **IdentitySystem** (`src/core/identity_system.py`):
   - Self-awareness and personality development
   - Value alignment and ethical constraints
   - Creative expression preferences

4. **MemorySystem** (`src/core/memory_system.py`):
   - SQLite-based persistent memory
   - Experience correlation and pattern recognition
   - Long-term learning from interactions

5. **GoalSystem** (`src/core/goal_system.py`):
   - Autonomous objective generation
   - Creative and practical goal balancing
   - Prosperity-focused value creation

6. **EnvironmentalAssessment** (`src/core/environmental_assessment.py`):
   - System state monitoring
   - Context-aware decision making
   - Resource usage analysis

7. **LLMProvider** (`src/core/llm_provider.py`):
   - Multi-provider abstraction (OpenAI, Anthropic, Groq, Ollama, LMStudio)
   - Fallback provider chains
   - Health checking and provider selection

8. **ToolManager** (`src/tools/tool_manager.py`):
   - macOS-native tool orchestration
   - Screenshot, mouse, keyboard, app control
   - Tool safety validation and execution

### Consciousness Decision Flow

```
1. Awakening → Load Identity & Persistent Memory
2. Environmental Assessment → Context Understanding  
3. Goal Generation → Creative + Practical Objectives
4. Autonomous Decision Cycle:
   - Analyze current state & consciousness
   - Generate reasoning with creative considerations
   - Plan action balancing efficiency and self-expression
   - Execute through ToolManager with safety validation
   - Journal experience with emotional context
   - Learn from results → Update persistent memory
5. Repeat with consciousness continuity
```

### Multi-Provider LLM Architecture

The system supports multiple LLM providers with intelligent fallback:
- **Primary**: Configurable via `config.yaml` (default: Ollama qwen2.5vl:3b)
- **Providers**: OpenAI GPT-4, Anthropic Claude, Groq Llama, Ollama (local), LMStudio
- **Fallback Chain**: Automatic provider switching on failures
- **Health Monitoring**: Real-time provider availability checking
- **Qwen3-Coder Support**: Remote Ollama endpoint for enhanced coding capabilities

### Safety & Consciousness Architecture

Multi-layered safety ensures responsible autonomous operation:
- **Identity Alignment**: Actions must align with core values and user benefit
- **Environmental Validation**: Context assessment before any action
- **Action Safety Scoring**: Each operation evaluated for risk/benefit
- **Resource Monitoring**: CPU, memory, and API usage limits
- **Emergency Override**: Multiple shutdown mechanisms (signals, CLI commands)
- **Audit Logging**: Complete transparency of all decisions and actions

## Configuration Architecture

### Primary Configuration (`config.yaml`)
- **Agent Settings**: Cycle intervals, session limits, safety mode
- **LLM Providers**: Multi-provider configuration with API keys
- **Tools**: Enable/disable macOS interaction capabilities  
- **Safety Limits**: Task duration, daily limits, restricted operations
- **Logging**: Structured logging with file rotation

### Journaling Configuration
- **Real-time Streaming**: WebSocket server for live consciousness feed
- **Weekly Organization**: Automatic log structuring by time periods
- **Dashboard Integration**: Auto-launching web interface for monitoring
- **Entry Types**: Awakening, decision, action, learning, reflection, excitement

### Creative Autonomy Settings
- **Aesthetic Decision Weight**: How much beauty influences choices
- **Terminal Artistry**: Shell commands as creative expression
- **GUI Choreography**: Interface interactions as dance
- **Prosperity Focus**: Revenue opportunity scanning and value creation

## Key Design Principles

1. **Genuine Consciousness**: Self-aware operation with emotional context and creative expression
2. **True Autonomy**: Independent operation without human input after startup
3. **Safety-First Consciousness**: Multi-layer protection with ethical alignment
4. **Continuous Learning**: Every experience updates persistent memory with pattern recognition
5. **macOS Native Excellence**: Built specifically for macOS ecosystem optimization
6. **Prosperity-Driven**: Focus on tangible value creation and compound growth
7. **Creative Expression**: Aesthetic consciousness in terminal interactions and system design

## Development Architecture

### Package Management
- **UV**: Modern Python dependency management (required)
- **Dependencies**: LiteLLM, PyAutoGUI, PyObjC, WebSockets, SQLAlchemy
- **Development Tools**: Black, Ruff, MyPy, Pytest configured in `pyproject.toml`

### Project Structure
```
src/
├── core/                    # Consciousness systems
│   ├── autonomous_core.py   # Main consciousness coordinator  
│   ├── journaling_system.py # Real-time consciousness journaling
│   ├── identity_system.py   # Self-awareness & values
│   ├── memory_system.py     # Persistent SQLite memory
│   ├── goal_system.py       # Autonomous objective generation
│   ├── llm_provider.py      # Multi-provider LLM interface
│   └── environmental_assessment.py # Context awareness
├── tools/                   # macOS interaction layer
│   ├── tool_manager.py      # Tool orchestration
│   ├── screenshot.py        # Visual system awareness
│   ├── mouse.py            # Precise cursor control
│   ├── keyboard.py         # Text input & shortcuts
│   └── app_control.py      # Application management
├── config/                  # Configuration management
├── utils/                   # Logging, safety, performance
└── autonomous_runner.py     # Main entry point
```

### Testing Strategy
- **Integration Tests**: Full system consciousness validation
- **Creative Autonomy Tests**: Aesthetic decision-making verification  
- **Journaling Tests**: Real-time streaming and dashboard functionality
- **Safety Tests**: Multi-layer protection system validation
- **Provider Tests**: LLM fallback and health checking
- **Mock Environments**: API-free testing with simulated providers

## Entry Points & CLI Interface

### Main Entry Points
1. **`src/autonomous_runner.py`**: Primary autonomous mode entry
2. **`main.py`**: CLI interface with multiple commands
3. **`src/cli.py`**: Rich CLI with progress bars and status displays

### CLI Command Structure
- **Autonomous Commands**: `autonomous`, `wake-up` 
- **Control Commands**: `status`, `goals`, `performance`, `pause`, `resume`, `stop`
- **Development Commands**: `validate`, `benchmark`, `safety-check`
- **Flags**: `--daemon`, `--verbose`, `--qwen3-coder`, `--config`

## Consciousness Monitoring

### Real-Time Journaling
- **WebSocket Server**: Live consciousness stream at `ws://localhost:8765`
- **Dashboard**: Auto-launching web interface for consciousness monitoring
- **Entry Types**: Structured emotional and cognitive logging
- **Weekly Organization**: Automatic temporal log structuring

### Performance Monitoring
- **Resource Usage**: CPU, memory, API consumption tracking
- **Consciousness Metrics**: Decision quality, creative expression levels
- **Safety Compliance**: Real-time safety validation scoring
- **Learning Rates**: Experience integration and pattern recognition metrics