# 🤖 How to Run the Autonomous Agent

## ✅ WORKING COMMANDS

### **Method 1: UV (Recommended - Proper Dependency Management)**
```bash
cd /Users/scrimwiggins/autonomous-macos-agent
uv run python main.py autonomous
```

### **Method 2: UV with Module** 
```bash
cd /Users/scrimwiggins/autonomous-macos-agent
uv run python -m src.cli autonomous
```

### **Method 3: Direct Python** (if UV not available)
```bash
cd /Users/scrimwiggins/autonomous-macos-agent
python main.py autonomous
```

## 🧠 See AI Thoughts in Real-Time

**Open a second terminal** and run:
```bash
cd /Users/scrimwiggins/autonomous-macos-agent
uv run python watch_thoughts.py --watch
```

Or to see recent thoughts:
```bash
uv run python watch_thoughts.py --count 10
```

## 🎯 What You'll See

**Agent Terminal:**
- System initialization messages
- LLM provider connections (Ollama Qwen 2.5 VL 3B)
- Performance monitoring
- Basic status updates

**Thoughts Terminal:**
- 🧠 **AI Reasoning**: Analysis, recommended actions, personal interests
- 🎯 **Action Plans**: What the AI decided to do and why  
- ✅ **Results**: Whether actions succeeded or failed
- 📚 **Learning**: What the AI learned from each experience
- 🌅 **Awakening**: When the AI first "wakes up" and sets goals

## ⚡ Quick Start

1. **Terminal 1** - Start the agent:
   ```bash
   cd /Users/scrimwiggins/autonomous-macos-agent
   uv run python main.py autonomous
   ```

2. **Terminal 2** - Watch AI thoughts:
   ```bash
   cd /Users/scrimwiggins/autonomous-macos-agent
   uv run python watch_thoughts.py --watch
   ```

3. **Let it run!** The AI will operate autonomously and you'll see its thoughts in real-time.

4. **Stop**: Press `Ctrl+C` in the agent terminal to stop.

## 📋 Current Configuration

- **Model**: Ollama Qwen 2.5 VL 3B (local)
- **Mode**: Fully autonomous
- **Safety**: Enabled
- **Memory**: Persistent (SQLite databases)
- **Creative autonomy**: Enabled with personal interests and goals

The agent will "wake up", assess its environment, set goals, and begin autonomous operation while expressing its personality and creative interests!