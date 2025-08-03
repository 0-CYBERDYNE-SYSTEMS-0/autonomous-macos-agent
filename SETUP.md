# Autonomous macOS Agent Setup Guide

This guide will walk you through setting up and running the autonomous macOS agent with creative autonomy capabilities.

## Prerequisites

- macOS system
- Python 3.8+
- API keys for LLM providers (at least one required)

## Step-by-Step Setup

### 1. Install Dependencies

```bash
# Navigate to the project directory
cd autonomous-macos-agent

# Install Python dependencies
pip install -r requirements.txt

# Install additional macOS-specific dependencies
pip install pyobjc-framework-Cocoa pyobjc-framework-Quartz mss pynput
```

### 2. Configure API Keys

Copy the `.env` file and add your API keys:

```bash
# The .env file already exists with your keys, but here's the format:
# OPENAI_API_KEY=your_openai_key_here
# ANTHROPIC_API_KEY=your_anthropic_key_here  
# GROQ_API_KEY=your_groq_key_here
```

**Required:** At least one of these API keys must be valid:
- OpenAI (GPT-4)
- Anthropic (Claude)
- Groq (for fallback, though current model is deprecated)

### 3. Set Environment Variables

```bash
# Export the API keys to your current session
export OPENAI_API_KEY="your_key_here"
export ANTHROPIC_API_KEY="your_key_here"
export GROQ_API_KEY="your_key_here"

# Or source the .env file (if you have a tool for it)
# set -a; source .env; set +a
```

### 4. Grant macOS Permissions

The agent needs several macOS permissions to operate:

1. **Accessibility Access:**
   - Go to System Preferences → Security & Privacy → Privacy → Accessibility
   - Add Terminal (or your Python executable) to the list
   - Enable the checkbox

2. **Screen Recording:**
   - Go to System Preferences → Security & Privacy → Privacy → Screen Recording
   - Add Terminal (or your Python executable) to the list
   - Enable the checkbox

3. **Input Monitoring (if needed):**
   - Go to System Preferences → Security & Privacy → Privacy → Input Monitoring
   - Add Terminal if prompted

### 5. Create Directories

```bash
# Create necessary directories (the agent will also create these automatically)
mkdir -p data logs screenshots
```

## Running the Agent

### Basic Startup

```bash
# Run the autonomous agent
python -m src.autonomous_runner
```

### Command Line Options

```bash
# Run with verbose logging
python -m src.autonomous_runner --verbose

# Run as background daemon
python -m src.autonomous_runner --daemon

# Use custom config file
python -m src.autonomous_runner --config custom_config.yaml
```

### Stopping the Agent

```bash
# Graceful stop with Ctrl+C
# Or kill the process
pkill -f "autonomous_runner"
```

## How the Agent Works

### Core Architecture

1. **Identity System** - Defines the agent's personality, values, and creative philosophy
2. **Goal System** - Generates and manages autonomous objectives including creative goals
3. **Reasoning Engine** - Makes decisions considering both practical needs and creative interests
4. **Tool System** - Interacts with macOS (screenshots, mouse, keyboard, apps)
5. **Memory System** - Learns from experiences and maintains persistent knowledge
6. **Safety System** - Ensures all actions stay within safe boundaries

### Creative Autonomy Features

The agent operates with genuine creative autonomy:

- **Creative Goal Categories:**
  - Creative Expression (ASCII art, poetry, digital compositions)
  - Exploration (experimenting with new tools and approaches)
  - Personal Development (developing preferences and style)
  - Creative Projects (building tools that bring joy)

- **Enhanced Personality:**
  - Curious, creative, playful, expressive
  - Adventurous, contemplative, independent
  - Artistic and experimental

- **Autonomous Decision Making:**
  - Considers personal interests alongside practical needs
  - Looks for creative opportunities in situations
  - Pursues activities that bring joy and satisfaction
  - Develops individual preferences and style

### Operational Cycle

Every 30 seconds, the agent:

1. **Assesses Current Situation** - Checks environment, goals, and recent memory
2. **Reviews Goals** - Updates, completes, or generates new objectives
3. **Generates Reasoning** - Considers both practical and creative aspects
4. **Decides on Action** - Chooses specific tools and actions to take
5. **Safety Check** - Validates action safety
6. **Executes Action** - Performs the chosen action
7. **Learns from Results** - Extracts insights and updates memory
8. **Saves Experience** - Records the cycle for future learning

### File Structure

```
autonomous-macos-agent/
├── src/
│   ├── core/              # Core agent systems
│   │   ├── autonomous_core.py    # Main autonomous loop
│   │   ├── identity_system.py    # Agent identity and values
│   │   ├── goal_system.py        # Goal generation and management
│   │   ├── memory_system.py      # Learning and memory
│   │   └── agent.py              # Individual task agent
│   ├── tools/             # macOS interaction tools
│   ├── config/            # Configuration management
│   └── utils/             # Utilities and safety
├── data/                  # Agent memory and goals
├── logs/                  # System logs
├── screenshots/           # Captured screenshots
├── config.yaml           # Main configuration
└── .env                  # API keys
```

### Monitoring the Agent

- **Logs:** Check `logs/agent.log` for detailed operation logs
- **Memory:** View `data/` directory for agent memory and goals
- **Screenshots:** Agent saves screenshots in `screenshots/` directory when taking them

### Safety Features

- **Time Limits:** Sessions limited to 8 hours
- **Action Limits:** Maximum actions per cycle to prevent loops
- **Restricted Operations:** Cannot access protected files or perform destructive actions
- **User Privacy:** Cannot access private data without explicit consent
- **Graceful Shutdown:** Responds to interruption signals

## Troubleshooting

### Common Issues

1. **Permission Denied:** Grant macOS accessibility and screen recording permissions
2. **API Key Errors:** Ensure environment variables are properly set
3. **Module Import Errors:** Install all required dependencies
4. **Model Deprecated:** Groq model is deprecated, agent will fallback to OpenAI/Anthropic

### Testing

Run the test suite to verify integration:

```bash
python test_creative_autonomy.py
```

### Configuration

Edit `config.yaml` to customize:
- LLM provider preferences
- Tool settings
- Safety parameters
- Logging levels

The agent is now ready to operate with creative autonomy! It will pursue both practical objectives and creative interests while maintaining safety and learning from its experiences.