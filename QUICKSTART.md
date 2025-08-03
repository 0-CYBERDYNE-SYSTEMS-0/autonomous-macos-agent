# Quick Start Guide - Autonomous macOS Agent

## 1. One-Command Setup

```bash
# Install dependencies and run setup
./install.sh && python -m src.autonomous_runner
```

## 2. Manual Setup (3 steps)

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Set Environment Variables
```bash
# Export your API keys (at least one required)
export OPENAI_API_KEY="your_openai_key_here"
export ANTHROPIC_API_KEY="your_anthropic_key_here"
export GROQ_API_KEY="your_groq_key_here"
```

### Step 3: Run the Agent
```bash
python -m src.autonomous_runner
```

## 3. Grant macOS Permissions

When first running, macOS will prompt for permissions:
- ✅ **Allow** Accessibility access
- ✅ **Allow** Screen Recording 
- ✅ **Allow** Input Monitoring (if prompted)

## 4. Watch It Work!

The agent will start with this banner:
```
╔═══════════════════════════════════════════════════════════════╗
║                   🤖 AUTONOMOUS MACOS AGENT 🤖                ║
║  Status: AWAKENING                                            ║
║  Mode: FULLY AUTONOMOUS                                       ║
║  Safety: ENABLED                                              ║
╚═══════════════════════════════════════════════════════════════╝
```

Then it will:
1. 🧠 Initialize its identity and creative philosophy
2. 🎯 Generate initial goals (including creative ones)
3. 🔍 Assess the environment
4. 🤖 Begin autonomous operation

## What to Expect

The agent will autonomously:
- Take screenshots to understand the desktop
- Generate creative goals like ASCII art and poetry
- Organize files aesthetically 
- Explore system features playfully
- Develop personal preferences
- Create beautiful directory structures
- Learn from each action

## Control Commands

- **Stop gracefully:** `Ctrl+C`
- **Force stop:** `pkill -f autonomous_runner`
- **View logs:** `tail -f logs/agent.log`

## Files Created

- `data/identity.json` - Agent's personality and values
- `data/goals.json` - Current objectives  
- `data/experiences.db` - Memory database
- `logs/agent.log` - Operation logs
- `screenshots/` - Screenshots taken by agent

That's it! The agent is now running with creative autonomy. 🎨🤖