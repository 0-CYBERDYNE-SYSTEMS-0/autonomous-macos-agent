# External Ollama Server Setup

## Issue Identified
The external Ollama server at `100.72.41.118` is not currently accessible:
- ✅ Server responds to ping (140-190ms latency)
- ❌ No services responding on ports 11434, 8080, 3000, 8000, 8001
- ❌ Connection refused on all tested ports

## Possible Causes
1. **Ollama not running** - The Ollama service may not be started
2. **Different port** - Ollama might be running on a non-standard port
3. **Firewall blocking** - Server firewall blocking external connections
4. **Network restrictions** - Network policy preventing access

## Configuration Ready
I've added the external Ollama configuration to `config.yaml`:

```yaml
external_ollama:
  model: "qwen3-coder:latest"
  api_base: "http://100.72.41.118:11434"
  enabled: false  # Enable when server is accessible
```

## To Enable External Ollama

### Step 1: Fix Server Access
First, ensure the external server is accessible:

```bash
# Test from your server
ssh user@100.72.41.118

# Check if Ollama is running
systemctl status ollama
# or
ps aux | grep ollama

# Check what ports are listening
netstat -tlnp | grep -E "(ollama|11434)"

# Start Ollama if not running
systemctl start ollama
# or
ollama serve
```

### Step 2: Configure Firewall
If Ollama is running but not accessible:

```bash
# Allow port 11434 through firewall
sudo ufw allow 11434
# or for iptables
sudo iptables -A INPUT -p tcp --dport 11434 -j ACCEPT
```

### Step 3: Verify Model Availability
```bash
# Check available models
curl http://100.72.41.118:11434/api/tags

# Pull qwen3-coder if not available
ollama pull qwen3-coder:latest
```

### Step 4: Update Configuration
Once the server is accessible, update `config.yaml`:

```yaml
external_ollama:
  enabled: true  # Change this to true

# And optionally set as default
default_provider: "external_ollama"
fallback_providers: ["external_ollama", "lmstudio", "ollama"]
```

## Test Command
Once configured, test with:
```bash
python test_external_ollama.py
```

## Current Fallback
The system will continue using:
1. **Primary**: LM Studio (lucy-128k) - but has context issues
2. **Fallback**: Local Ollama (qwen2.5-coder:7b) - working correctly

The dashboard and agent are fully functional with the current configuration.