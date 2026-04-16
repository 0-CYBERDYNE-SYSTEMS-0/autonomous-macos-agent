# autonomous-macos-agent

[![Python](https://img.shields.io/badge/Python-3.12+-3776AB?style=flat&logo=python&logoColor=white)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![macOS](https://img.shields.io/badge/macOS-Native-000000?style=flat&logo=apple&logoColor=white)](https://www.apple.com/macos)

A goal-directed AI agent that operates your Mac. It sees the screen, reasons about what to do, and takes action — mouse clicks, keyboard input, app navigation — all autonomously.

Built for long-running tasks where you need the machine to figure it out on its own.

## How it works

The agent loop:

1. **See** — Takes a screenshot and analyzes the current state of the desktop
2. **Think** — Sends the observation to an LLM (via LiteLLM, any provider) which decides the next action
3. **Act** — Executes mouse/keyboard commands through native macOS APIs (Quartz, Accessibility)
4. **Remember** — Stores observations and outcomes in a persistent memory system
5. **Repeat** — Continues until the goal is met or you intervene

## Architecture

```
src/
  core/
    agent.py              # Main agent loop
    autonomous_core.py    # Self-directed operation mode
    goal_system.py        # Goal decomposition and tracking
    identity_system.py    # Agent identity and preferences
    llm_provider.py       # LiteLLM-backed multi-provider support
    memory_system.py      # Persistent memory and context
    orchestrator.py       # Task orchestration
  tools/
    screenshot.py         # Screen capture via MSS
    mouse.py              # Mouse control via PyAutoGUI
    keyboard.py           # Keyboard input
    app_control.py        # Application management
    tool_manager.py       # Tool registration and dispatch
  config/                 # Configuration profiles
  utils/                  # Helpers
```

## Installation

```bash
git clone https://github.com/0-CYBERDYNE-SYSTEMS-0/autonomous-macos-agent.git
cd autonomous-macos-agent
pip install -r requirements.txt
```

Requires macOS with Accessibility permissions granted to Terminal (or your IDE).

## Usage

```bash
# Interactive mode — give it tasks
python main.py

# Autonomous mode — it wakes up and works
python main.py autonomous
```

Set your LLM provider via environment variables (OpenAI, Anthropic, local models — anything LiteLLM supports).

## Requirements

- macOS 13+
- Python 3.12+
- LiteLLM (supports OpenAI, Anthropic, Ollama, LM Studio, and 100+ providers)

## License

MIT
