# Modern Setup Guide - Autonomous macOS Agent

## Recommended: UV (Ultra-fast Python Package Manager)

### Why UV?
- ⚡ **10-100x faster** than pip
- 🔒 **Deterministic builds** with lockfiles  
- 🛡️ **Built-in security** scanning
- 🐍 **Python version management** included
- 📦 **Modern dependency resolution**

### Quick Setup with UV

#### 1. Install UV
```bash
# Install UV (if not already installed)
curl -LsSf https://astral.sh/uv/install.sh | sh
# Or with brew: brew install uv
```

#### 2. Setup Project (One Command!)
```bash
cd autonomous-macos-agent

# This will:
# - Create virtual environment
# - Install all dependencies  
# - Lock versions for reproducibility
uv sync
```

#### 3. Set Environment Variables
```bash
# Activate the environment and set keys
source .venv/bin/activate
export OPENAI_API_KEY="your_key_here"
export ANTHROPIC_API_KEY="your_key_here"
```

#### 4. Run the Agent
```bash
uv run python -m src.autonomous_runner
```

### UV Development Commands

```bash
# Install new dependency
uv add litellm

# Install dev dependencies
uv sync --group dev

# Run with UV (no activation needed)
uv run python -m src.autonomous_runner

# Run tests
uv run pytest

# Format code
uv run black src/
uv run ruff check src/

# Type checking
uv run mypy src/
```

## Alternative: Poetry (Popular Choice)

### Setup with Poetry

#### 1. Install Poetry
```bash
curl -sSL https://install.python-poetry.org | python3 -
```

#### 2. Setup Project
```bash
cd autonomous-macos-agent

# Install dependencies
poetry install

# Install with dev dependencies
poetry install --with dev,test
```

#### 3. Run the Agent
```bash
# Activate shell
poetry shell

# Set environment variables
export OPENAI_API_KEY="your_key_here"
export ANTHROPIC_API_KEY="your_key_here"

# Run agent
poetry run python -m src.autonomous_runner
```

## Legacy: PIP (If you prefer traditional)

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -e .

# Set environment variables
export OPENAI_API_KEY="your_key_here"
export ANTHROPIC_API_KEY="your_key_here"

# Run agent
python -m src.autonomous_runner
```

## Security & Code Quality Features

### With UV/Poetry you get:

✅ **Dependency Locking** - Exact versions locked for reproducibility  
✅ **Security Scanning** - Automatic vulnerability detection  
✅ **Isolated Environments** - No dependency conflicts  
✅ **Dev Dependencies** - Separate tools for development  
✅ **Code Formatting** - Black, Ruff for consistent style  
✅ **Type Checking** - MyPy for better code safety  
✅ **Testing Framework** - Pytest with coverage  

### Development Tools Included

```bash
# Code formatting
uv run black src/           # Format code
uv run ruff check src/      # Lint code  
uv run ruff format src/     # Fast formatting

# Type checking
uv run mypy src/            # Type checking

# Testing
uv run pytest              # Run tests
uv run pytest --cov=src    # With coverage

# Pre-commit hooks (recommended)
uv run pre-commit install   # Setup git hooks
```

## Project Structure (Modern)

```
autonomous-macos-agent/
├── pyproject.toml          # Modern Python project config
├── uv.lock                 # Locked dependencies (UV)
├── .python-version         # Python version specification
├── .venv/                  # Virtual environment (auto-created)
├── src/                    # Source code
├── tests/                  # Test files
├── .env                    # Environment variables
└── README.md              # Documentation
```

## Recommendation: Use UV

**UV is the modern choice** because:
- Much faster installation and updates
- Better security with automatic scanning  
- Simpler workflow with `uv run` commands
- Built-in Python version management
- Excellent lockfile format
- Growing rapidly in adoption

The agent will work identically with any approach, but UV provides the best developer experience and security for 2025! 🚀

## Model Configuration & Validation

### **Verify Your Setup**

After configuration, run the model validator:
```bash
uv run python check_models.py
```

This will show you:
- ✅ Which providers are enabled and healthy
- 🤖 Available models in Ollama and LM Studio  
- 🔑 API key status
- 💡 Model recommendations for different use cases

### **Current Model Configuration:**
- **Groq**: Updated to `llama-3.3-70b-versatile` (fixes deprecated model error)
- **Ollama**: Enabled with `llama3.3` model (local privacy)
- **LM Studio**: Enabled and ready (update model name as needed)
- **Fallback Chain**: Anthropic → OpenAI → Groq → Ollama → LM Studio

### **Local Model Benefits:**
- 🔒 **Privacy**: Run completely offline
- 💰 **Cost**: No API charges 
- ⚡ **Speed**: Local inference
- 🛡️ **Reliability**: No network dependencies
- 🎯 Agent can operate even without internet connection