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

# Enhanced memory system dependencies (optional)
pip install -r requirements-enhanced-memory.txt
```

### Running the Agent
```bash
# Primary autonomous mode (uses default config)
uv run python -m src.autonomous_runner

# Enhanced with Qwen3-Coder via remote Ollama
uv run python -m src.autonomous_runner --qwen3-coder

# Enhanced with OpenRouter GLM-4.5 support
uv run python -m src.autonomous_runner --glm45

# Enhanced with OpenAI GPT-5-nano support
uv run python -m src.autonomous_runner --gpt5-nano

# Custom model override for LM Studio (without editing config)
uv run python -m src.autonomous_runner --model lucy-128k
uv run python -m src.autonomous_runner --model deepseek-r1-32b
uv run python -m src.autonomous_runner -m "custom-model-name"

# CLI interface with multiple options
uv run python -m src.cli autonomous [--daemon] [--verbose] [--qwen3-coder] [--gpt5-nano] [--model MODEL_NAME]

# Direct entry points
python main.py autonomous                # Standard awakening
python main.py wake-up                   # Alternative awakening command
python main.py autonomous --model lucy-128k  # With custom LM Studio model

# Background daemon mode
python main.py autonomous --daemon

# Debug mode with verbose logging
python main.py autonomous --verbose

# Timeout-controlled runs for testing
timeout 10s uv run python -m src.autonomous_runner --qwen3-coder
```

### Testing
```bash
# Core system integration tests
python test_system.py
python test_creative_autonomy.py
python test_ollama_models.py

# Enhanced monitoring and dashboard tests
python test_enhanced_monitoring.py
python test_simple_dashboard.py
python run_dashboard_test.py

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
# Format code with Black (configured in pyproject.toml)
uv run black src/ --line-length 88

# Lint with Ruff (comprehensive linting)  
uv run ruff check src/

# Type checking with MyPy (strict mode enabled)
uv run mypy src/

# Install development dependencies
uv sync --group dev

# Install test dependencies
uv sync --group test

# Run single test file
uv run pytest tests/test_specific.py -v

# Coverage testing
uv run pytest --cov=src tests/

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

1. **EnhancedAutonomousCore** (`src/core/enhanced_autonomous_core.py`): 
   - Advanced consciousness coordinator with enhanced memory
   - Autonomous decision-making with context management
   - Signal handling for graceful shutdown
   - Session management with memory integration

2. **Enhanced Memory Architecture** (`src/core/enhanced_memory.py`, `src/core/memory_integration.py`):
   - Hierarchical memory system (working, episodic, semantic)
   - Vector-based semantic retrieval with embeddings
   - Context compression and token management
   - Memory consolidation and background processing

3. **JournalingSystem** (`src/core/journaling_system.py`):
   - Real-time consciousness journaling
   - WebSocket-based live streaming
   - Weekly/daily log organization
   - Dashboard auto-launching and enhanced monitoring

4. **IdentitySystem** (`src/core/identity_system.py`):
   - Self-awareness and personality development
   - Value alignment and ethical constraints
   - Creative expression preferences

5. **MemorySystem** (`src/core/memory_system.py`):
   - SQLite-based persistent memory
   - Experience correlation and pattern recognition
   - Long-term learning from interactions

6. **GoalSystem** (`src/core/goal_system.py`):
   - Autonomous objective generation
   - Creative and practical goal balancing
   - Prosperity-focused value creation

7. **EnvironmentalAssessment** (`src/core/environmental_assessment.py`):
   - System state monitoring
   - Context-aware decision making
   - Resource usage analysis

8. **LLMProvider** (`src/core/llm_provider.py`):
   - Multi-provider abstraction (OpenAI, Anthropic, Groq, Ollama, LMStudio, OpenRouter)
   - Fallback provider chains with external Ollama support
   - Health checking and provider selection
   - OpenRouter GLM-4.5 integration

9. **Enhanced Monitoring** (`src/core/enhanced_monitoring.py`):
   - Multi-modal monitoring system
   - Real-time performance tracking
   - Advanced consciousness metrics

10. **ToolManager** (`src/tools/tool_manager.py`):
    - macOS-native tool orchestration
    - Vision analysis (`src/tools/vision.py`) and web research (`src/tools/web_research.py`)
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
- **Primary**: Configurable via `config.yaml` (default: LM Studio local endpoint)
- **Providers**: OpenAI GPT-4/GPT-5, Anthropic Claude, Groq Llama, Ollama (local/remote), LMStudio, OpenRouter
- **LM Studio**: Primary local endpoint at `http://localhost:1234/v1` with qwen/qwen3-4b-2507
- **External Ollama**: Remote Ollama endpoint at `http://100.72.41.118:11434` for qwen3-coder:latest
- **Vision Support**: Local Ollama granite3.2-vision:latest for visual analysis
- **Fallback Chain**: Configurable provider switching (can be disabled for external-only mode)
- **Health Monitoring**: Real-time provider availability checking
- **OpenRouter Integration**: DeepSeek R1 support via OpenRouter API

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
- **Core Dependencies**: LiteLLM, PyAutoGUI, PyObjC, WebSockets, SQLAlchemy, sentence-transformers, faiss-cpu, Rich, Click
- **Enhanced Memory**: sentence-transformers for embeddings, faiss-cpu for vector search, tiktoken for tokenization
- **Development Tools**: Black, Ruff, MyPy, Pytest configured in `pyproject.toml` with strict settings
- **Optional Dependencies**: Enhanced memory system (`requirements-enhanced-memory.txt`), monitoring system (`requirements-enhanced-monitoring.txt`)
- **Development Groups**: Use `uv sync --group dev` for dev tools, `uv sync --group test` for testing

### Project Structure
```
src/
├── core/                            # Consciousness systems
│   ├── enhanced_autonomous_core.py  # Enhanced consciousness coordinator
│   ├── autonomous_core.py           # Legacy consciousness coordinator  
│   ├── enhanced_memory.py          # Vector-based memory system
│   ├── memory_integration.py       # Memory system integration
│   ├── context_manager.py          # Token and context management
│   ├── journaling_system.py        # Real-time consciousness journaling
│   ├── enhanced_monitoring.py      # Multi-modal monitoring
│   ├── identity_system.py          # Self-awareness & values
│   ├── memory_system.py            # Persistent SQLite memory
│   ├── goal_system.py              # Autonomous objective generation
│   ├── llm_provider.py             # Multi-provider LLM interface
│   ├── environmental_assessment.py # Context awareness
│   ├── evolution_engine.py         # Adaptive evolution
│   ├── safe_evolution.py           # Safe evolution mechanisms
│   └── evidence_driven_iteration.py # Evidence-based learning
├── tools/                           # macOS interaction layer
│   ├── tool_manager.py             # Tool orchestration
│   ├── screenshot.py               # Visual system awareness
│   ├── vision.py                   # Advanced vision analysis
│   ├── web_research.py             # Web research capabilities
│   ├── mouse.py                    # Precise cursor control
│   ├── keyboard.py                 # Text input & shortcuts
│   └── app_control.py              # Application management
├── config/                          # Configuration management
├── utils/                           # Logging, safety, performance
├── autonomous_runner.py             # Main entry point
└── cli.py                          # Rich CLI interface
```

### Testing Strategy
- **Integration Tests**: Full system consciousness validation (`test_system.py`)
- **Creative Autonomy Tests**: Aesthetic decision-making verification (`test_creative_autonomy.py`)
- **Enhanced Monitoring Tests**: Multi-modal dashboard testing (`test_enhanced_monitoring.py`, `test_simple_dashboard.py`)
- **Journaling Tests**: Real-time streaming and dashboard functionality (`test_journaling_integration.py`, `test_weekly_journaling.py`)
- **Safety Tests**: Multi-layer protection system validation
- **Provider Tests**: LLM fallback and health checking (`test_ollama_models.py`)
- **Mock Environments**: API-free testing with simulated providers (MockLLMProvider pattern)
- **PyTest Integration**: Comprehensive test suite with coverage reporting
- **Memory System Tests**: Enhanced memory architecture validation

## Entry Points & CLI Interface

### Main Entry Points
1. **`src/autonomous_runner.py`**: Primary autonomous mode entry
2. **`main.py`**: CLI interface with multiple commands
3. **`src/cli.py`**: Rich CLI with progress bars and status displays

### CLI Command Structure
- **Autonomous Commands**: `autonomous`, `wake-up` 
- **Control Commands**: `status`, `goals`, `performance`, `pause`, `resume`, `stop`
- **Development Commands**: `validate`, `benchmark`, `safety-check`
- **Flags**: `--daemon`, `--verbose`, `--qwen3-coder`, `--glm45`, `--gpt5-nano`, `--model`, `--config`
- **Model Override**: `--model` or `-m` flag allows dynamic LM Studio model selection without config editing
- **External Ollama**: Default configuration uses remote endpoint for enhanced performance
- **Vision Integration**: Local granite3.2-vision for visual analysis tasks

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
- **Enhanced Monitoring**: Multi-modal dashboard with live streaming capabilities
- **Memory Analytics**: Vector similarity scores, context compression ratios, retrieval effectiveness
- **Provider Health**: Real-time monitoring of external Ollama and other LLM endpoints

## Recent Enhanced Features

### Enhanced Memory System
The latest version includes a revolutionary memory architecture:
- **Vector Embeddings**: sentence-transformers for semantic similarity
- **FAISS Integration**: Fast similarity search for large memory stores
- **Context Compression**: Intelligent token management with tiktoken
- **Hierarchical Memory**: Working, episodic, and semantic memory layers
- **Background Processing**: Asynchronous memory consolidation

### External Ollama Integration
- **Remote Endpoint**: `http://100.72.41.118:11434` for qwen3-coder:latest
- **No Fallbacks**: Configured for external-only mode (fail if unavailable)
- **Vision Support**: Local granite3.2-vision:latest for visual analysis
- **Performance Optimized**: Dedicated external hardware for enhanced processing

### Enhanced Monitoring Dashboard
- **Multi-Modal Interface**: Real-time consciousness streaming
- **Performance Metrics**: System resource and decision quality tracking
- **Visual Analytics**: Interactive dashboard with live updates
- **Auto-Launch**: Automatic dashboard deployment during testing

### CASCADE-9 Performance Optimization
The latest version includes comprehensive performance optimization strategy:
- **Benchmarking Framework**: Systematic performance measurement across 6 key metrics
- **Decision Latency**: Target 40% reduction through prompt optimization and context management
- **Tool Success Rate**: Achieving 95%+ success rate with enhanced error handling
- **Token Efficiency**: 30% cost reduction through response optimization
- **Memory Optimization**: Advanced caching and consolidation strategies
- **Reproducible Testing**: Automated benchmark harness for continuous improvement