# Dual Ollama Configuration

## Configuration Overview
- **External Ollama** (100.72.41.118): qwen3-coder:latest for main LLM
- **Local Ollama** (localhost): granite3.2-vision:latest for vision tool

## Current Configuration

### Main LLM Providers (in config.yaml)
```yaml
llm:
  providers:
    external_ollama:
      model: "qwen3-coder:latest"
      api_base: "http://100.72.41.118:11434"
      enabled: true  # External Ollama for main LLM
    
    ollama:
      model: "qwen2.5-coder:7b"
      api_base: "http://localhost:11434"
      enabled: true  # Local Ollama as fallback
    
    lmstudio:
      model: "lucy-128k"
      api_base: "http://localhost:1234/v1"
      enabled: true  # LM Studio as fallback
  
  default_provider: "external_ollama"
  fallback_providers: ["external_ollama", "lmstudio", "ollama"]
```

### Vision Tool Configuration
```yaml
tools:
  vision:
    enabled: true
    model: "granite3.2-vision:latest"
    api_base: "http://localhost:11434"  # Always uses local Ollama
    prompt_prefix: "You are the macOS vision assistant. Analyse the screenshot and answer:"
```

## Commands to Run

### 1. Test External Ollama Connection
```bash
# Test if external server is accessible
curl http://100.72.41.118:11434/api/tags

# If accessible, test the qwen3-coder model
curl -X POST http://100.72.41.118:11434/api/generate \
  -H "Content-Type: application/json" \
  -d '{"model": "qwen3-coder:latest", "prompt": "Hello", "stream": false}'
```

### 2. Ensure Local Vision Model is Available
```bash
# Check if granite3.2-vision is available locally
curl http://localhost:11434/api/tags | grep granite

# If not available, pull it
ollama pull granite3.2-vision:latest
```

### 3. Run the Agent with Dual Configuration
```bash
# Start the autonomous agent
python -m src.autonomous_runner --config config.yaml
```

## How It Works

1. **Main LLM Tasks**: The agent will use external qwen3-coder:latest for:
   - Goal generation
   - Decision making
   - Task planning
   - General reasoning

2. **Vision Tasks**: The vision tool will use local granite3.2-vision:latest for:
   - Screenshot analysis
   - Visual understanding
   - UI element recognition

3. **Fallback Chain**: If external Ollama fails:
   - Falls back to LM Studio (lucy-128k)
   - Then to local Ollama (qwen2.5-coder:7b)
   - Vision tool always uses local Ollama

## Troubleshooting

### If External Ollama is Not Accessible
The system will automatically fall back to local providers while vision continues working.

### If Local Ollama Vision Model is Missing
```bash
# Pull the vision model
ollama pull granite3.2-vision:latest

# Verify it's available
ollama list | grep granite
```

### Test Individual Components
```bash
# Test external Ollama
curl http://100.72.41.118:11434/api/tags

# Test local Ollama
curl http://localhost:11434/api/tags

# Test LM Studio
curl http://localhost:1234/v1/models
```

## Benefits of This Setup
- **Performance**: External qwen3-coder for heavy reasoning
- **Reliability**: Local vision model always available
- **Fallback**: Multiple backup options
- **Specialization**: Different models for different tasks