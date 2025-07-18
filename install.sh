#!/bin/bash
set -e

echo "🤖 Autonomous macOS Agent Installer"
echo "=================================="

# Check if running on macOS
if [[ "$OSTYPE" != "darwin"* ]]; then
    echo "❌ This installer is for macOS only"
    exit 1
fi

# Check Python version
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed"
    echo "Please install Python 3.8+ from https://python.org"
    exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
echo "✅ Found Python $PYTHON_VERSION"

# Check if Python version is sufficient
if python3 -c 'import sys; exit(0 if sys.version_info >= (3, 8) else 1)'; then
    echo "✅ Python version is compatible"
else
    echo "❌ Python 3.8+ is required"
    exit 1
fi

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Upgrade pip
echo "📦 Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "📦 Installing dependencies..."
pip install -r requirements.txt

# Create directories
echo "📁 Creating directories..."
mkdir -p logs screenshots

# Check for API keys
echo "🔑 Checking API keys..."
API_KEYS_SET=false

if [ -n "$OPENAI_API_KEY" ]; then
    echo "✅ OpenAI API key found"
    API_KEYS_SET=true
fi

if [ -n "$ANTHROPIC_API_KEY" ]; then
    echo "✅ Anthropic API key found"
    API_KEYS_SET=true
fi

if [ -n "$GROQ_API_KEY" ]; then
    echo "✅ Groq API key found"
    API_KEYS_SET=true
fi

if [ -n "$OPENROUTER_API_KEY" ]; then
    echo "✅ OpenRouter API key found"
    API_KEYS_SET=true
fi

if [ "$API_KEYS_SET" = false ]; then
    echo "⚠️  No API keys found in environment variables"
    echo "Please set up your API keys:"
    echo "export OPENAI_API_KEY='your-key'"
    echo "export ANTHROPIC_API_KEY='your-key'"
    echo "export GROQ_API_KEY='your-key'"
    echo "export OPENROUTER_API_KEY='your-key'"
    echo ""
    echo "Add these to your ~/.zshrc or ~/.bash_profile"
fi

# Check macOS permissions
echo "🔒 Checking macOS permissions..."
echo "⚠️  This app requires Accessibility permissions"
echo "Please go to System Preferences → Security & Privacy → Privacy → Accessibility"
echo "and add Terminal (or your terminal app) to the allowed list"

# Test installation
echo "🧪 Testing installation..."
if python3 main.py validate; then
    echo "✅ Installation successful!"
else
    echo "❌ Installation test failed"
    exit 1
fi

# Create activation script
cat > activate.sh << 'EOF'
#!/bin/bash
source venv/bin/activate
echo "🤖 Autonomous macOS Agent environment activated"
echo "Run: python main.py run --interactive"
EOF

chmod +x activate.sh

echo ""
echo "🎉 Installation complete!"
echo ""
echo "To get started:"
echo "1. Set up your API keys (see above)"
echo "2. Grant Accessibility permissions in System Preferences"
echo "3. Run: source activate.sh"
echo "4. Run: python main.py run --interactive"
echo ""
echo "For help: python main.py --help"