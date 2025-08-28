#!/usr/bin/env python3
"""
Autonomous Runner - Launch point for truly autonomous operation
This is the main entry point for the agent to "wake up" and begin autonomous operation
"""

import os
import sys
import time
import signal
import logging
from pathlib import Path
from typing import Optional

# Set tokenizers parallelism to avoid fork warnings
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

# Setup path for both module and script execution
current_dir = Path(__file__).parent
project_root = current_dir.parent

# Add both src and project root to path
if str(current_dir) not in sys.path:
    sys.path.insert(0, str(current_dir))
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

# Import with fallback handling
try:
    # Try relative imports first (when used as module)
    from .config import ConfigManager
    from .core.enhanced_autonomous_core import EnhancedAutonomousCore
    from .utils.logger import setup_logging
    from .utils.safety import SafetyChecker
    from .utils.performance import PerformanceMonitor
except ImportError:
    # Use absolute imports from project root
    from src.config import ConfigManager
    from src.core.enhanced_autonomous_core import EnhancedAutonomousCore
    from src.utils.logger import setup_logging
    from src.utils.safety import SafetyChecker
    from src.utils.performance import PerformanceMonitor

class AutonomousRunner:
    """
    Main runner for autonomous operation.
    This class handles the startup, monitoring, and lifecycle of the autonomous agent.
    """
    
    def __init__(self, config_path: str = "config.yaml", use_qwen3_coder: bool = False, use_glm45: bool = False, use_gpt5_nano: bool = False, use_gpt5_mini: bool = False, custom_model: Optional[str] = None):
        self.config_path = config_path
        self.use_qwen3_coder = use_qwen3_coder
        self.use_glm45 = use_glm45
        self.use_gpt5_nano = use_gpt5_nano
        self.use_gpt5_mini = use_gpt5_mini
        self.custom_model = custom_model
        self.autonomous_core = None
        self.performance_monitor = None
        self.running = False
        self.logger = None
        
        # Set up signal handlers
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def initialize(self) -> bool:
        """Initialize the autonomous agent system"""
        try:
            # Disable heavy semantic downloads unless explicitly enabled
            os.environ.setdefault("AGENT_DISABLE_SEMANTIC", "1")
            # Quiet LiteLLM router/provider logging
            os.environ.setdefault("LITELLM_LOG", "OFF")
            # Load configuration
            config_manager = ConfigManager(self.config_path)
            config = config_manager.load_config()
            
            # Validate configuration
            if not config_manager.validate_config():
                print("❌ Configuration validation failed")
                return False
            
            # Set up logging
            setup_logging(
                level=config.logging.level,
                log_file=config.logging.file
            )
            
            self.logger = logging.getLogger(__name__)
            self.logger.info("🤖 Initializing Autonomous Agent...")
            
            # Create necessary directories
            config_manager.create_directories()
            
            # Initialize performance monitoring
            self.performance_monitor = PerformanceMonitor()
            self.performance_monitor.start_monitoring()
            
            # Override config for Qwen3-Coder if requested  
            if self.use_qwen3_coder:
                self._configure_qwen3_coder(config)
            
            # Override config for GLM-4.5 if requested
            if self.use_glm45:
                self._configure_glm45(config)
                
            # Override config for GPT-5-nano if requested
            if self.use_gpt5_nano:
                self._configure_gpt5_nano(config)
                
            # Override config for GPT-5-mini if requested
            if self.use_gpt5_mini:
                self._configure_gpt5_mini(config)
            
            # Override with custom model if specified
            if self.custom_model:
                self._configure_custom_model(config)
            
            # Initialize enhanced autonomous core
            self.autonomous_core = EnhancedAutonomousCore(config)
            
            self.logger.info("✅ Autonomous Agent initialized successfully")
            return True
            
        except Exception as e:
            if self.logger:
                self.logger.error(f"Failed to initialize autonomous agent: {e}")
            else:
                print(f"❌ Failed to initialize autonomous agent: {e}")
            return False
    
    def run(self) -> None:
        """Run the autonomous agent with a supervisor loop for resilience"""
        if not self.initialize():
            sys.exit(1)

        backoff_seconds = 1
        max_backoff = 60
        restart_count = 0
        max_restarts = 1000000  # effectively unlimited, but bounded

        try:
            self.running = True

            # Print startup banner
            self._print_startup_banner()

            # Check system readiness
            if not self._check_system_readiness():
                self.logger.error("System not ready for autonomous operation")
                sys.exit(1)

            # Supervisor loop: restart the autonomous core on crash or rollover
            import asyncio
            while self.running and restart_count < max_restarts:
                try:
                    self.logger.info("🚀 Starting autonomous operation (supervised)...")
                    asyncio.run(self.autonomous_core.run_autonomously())
                    # Normal return indicates graceful stop (e.g., session rollover)
                    self.logger.info("♻️  Autonomous session ended; preparing seamless rollover...")
                    restart_count += 1
                    backoff_seconds = 1  # reset backoff after a clean session
                    time.sleep(2)  # small pause between sessions
                    # Recreate the core for a fresh session while preserving on-disk memory
                    # (Configuration may have changed; re-instantiate to pick up updates)
                    self.autonomous_core = EnhancedAutonomousCore(self.autonomous_core.config)
                    continue
                except KeyboardInterrupt:
                    self.logger.info("Autonomous operation interrupted by user")
                    break
                except Exception as e:
                    self.logger.error(f"💥 Autonomous core crashed: {e}")
                    restart_count += 1
                    self.logger.info(f"Supervisor will restart after {backoff_seconds}s (attempt {restart_count})")
                    time.sleep(backoff_seconds)
                    backoff_seconds = min(max_backoff, backoff_seconds * 2)
                    # Recreate the core for a clean restart
                    self.autonomous_core = EnhancedAutonomousCore(self.autonomous_core.config)
                    continue

        finally:
            self._shutdown()
    
    def _print_startup_banner(self):
        """Print startup banner"""
        banner = """
        ╔═══════════════════════════════════════════════════════════════╗
        ║              🧠 ENHANCED AUTONOMOUS MACOS AGENT 🤖             ║
        ╠═══════════════════════════════════════════════════════════════╣
        ║  Status: AWAKENING WITH ENHANCED MEMORY                       ║
        ║  Mode: FULLY AUTONOMOUS + HIERARCHICAL MEMORY                 ║
        ║  Memory: INFINITE CONTEXT CAPABILITY                          ║
        ║  Safety: ENABLED                                              ║
        ║  Human Oversight: MINIMAL                                     ║
        ╚═══════════════════════════════════════════════════════════════╝
        """
        
        print(banner)
        self.logger.info("Autonomous Agent awakening...")
    
    def _check_system_readiness(self) -> bool:
        """Check if system is ready for autonomous operation"""
        try:
            self.logger.info("🔍 Checking system readiness...")
            
            # Check performance monitor
            if not self.performance_monitor.monitoring:
                self.logger.warning("Performance monitoring not active")
                return False
            
            # Check resource warnings
            warnings = self.performance_monitor.get_resource_warnings()
            if warnings:
                self.logger.warning(f"Resource warnings: {warnings}")
                # Don't fail on warnings, just log them
            
            # Check autonomous core
            if not self.autonomous_core:
                self.logger.error("Autonomous core not initialized")
                return False
            
            # Check core systems health
            health = self.autonomous_core.llm_provider.health_check()
            available_providers = [name for name, status in health.items() if status]
            
            if not available_providers:
                self.logger.error("No LLM providers available")
                return False
            
            self.logger.info(f"✅ System ready. Available providers: {available_providers}")
            return True
            
        except Exception as e:
            self.logger.error(f"System readiness check failed: {e}")
            return False
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        if self.logger:
            self.logger.info(f"Received signal {signum}, initiating shutdown...")
        else:
            print(f"Received signal {signum}, initiating shutdown...")
        
        self.running = False
        
        if self.autonomous_core:
            # Enhanced core has different stop mechanism
            if hasattr(self.autonomous_core, 'running'):
                self.autonomous_core.running = False
            elif hasattr(self.autonomous_core, 'stop'):
                self.autonomous_core.stop()
    
    def _shutdown(self):
        """Shutdown the autonomous agent"""
        if self.logger:
            self.logger.info("🛑 Shutting down Autonomous Agent...")
        else:
            print("🛑 Shutting down Autonomous Agent...")
        
        # Stop performance monitoring
        if self.performance_monitor:
            self.performance_monitor.stop_monitoring()
        
        # Shutdown enhanced autonomous core
        if self.autonomous_core:
            # Enhanced core uses async shutdown
            import asyncio
            if hasattr(self.autonomous_core, '_enhanced_shutdown'):
                try:
                    asyncio.run(self.autonomous_core._enhanced_shutdown())
                except Exception as e:
                    if self.logger:
                        self.logger.error(f"Error during enhanced shutdown: {e}")
            else:
                # Fallback to regular stop if available
                if hasattr(self.autonomous_core, 'stop'):
                    self.autonomous_core.stop()
        
        if self.logger:
            self.logger.info("✅ Autonomous Agent shutdown complete")
        else:
            print("✅ Autonomous Agent shutdown complete")
    
    def _configure_qwen3_coder(self, config):
        """Configure the system to use Qwen3-Coder via Ollama"""
        self.logger.info("🔧 Configuring Qwen3-Coder profile...")
        
        # Update existing Ollama provider config for Qwen3-Coder
        if hasattr(config.llm, 'providers') and 'ollama' in config.llm.providers:
            ollama_config = config.llm.providers['ollama']
            
            # Configure Qwen3-Coder settings
            ollama_config.enabled = True
            ollama_config.model = "qwen3-coder:latest"  # Plain model name like working config
            ollama_config.api_base = "http://100.72.41.118:11434/v1"  # Remote endpoint
            ollama_config.api_key = None  # Unset like working config
            
            # Set as default provider
            config.llm.default_provider = "ollama"
            
            self.logger.info("✅ Qwen3-Coder profile configured")
        else:
            self.logger.error("Ollama provider not found in configuration")
            raise ValueError("Ollama provider not configured in config.yaml")
    
    def _configure_glm45(self, config):
        """Configure the system to use GLM-4.5 via OpenRouter"""
        self.logger.info("🔧 Configuring GLM-4.5 profile...")
        
        # Update existing OpenRouter provider config for GLM-4.5
        if hasattr(config.llm, 'providers') and 'openrouter' in config.llm.providers:
            openrouter_config = config.llm.providers['openrouter']
            
            # Configure GLM-4.5 settings
            openrouter_config.enabled = True
            openrouter_config.model = "z-ai/glm-4.5"
            openrouter_config.api_base = "https://openrouter.ai/api/v1"
            # api_key will be loaded from environment variable
            
            # Set as default provider
            config.llm.default_provider = "openrouter"
            
            self.logger.info("✅ GLM-4.5 profile configured")
        else:
            self.logger.error("OpenRouter provider not found in configuration")
            raise ValueError("OpenRouter provider not configured in config.yaml")
    
    def _configure_gpt5_nano(self, config):
        """Configure the system to use GPT-5-nano via OpenAI"""
        self.logger.info("🔧 Configuring GPT-5-nano profile...")
        
        # Update existing OpenAI GPT-5-nano provider config
        if hasattr(config.llm, 'providers') and 'openai_gpt5_nano' in config.llm.providers:
            gpt5_nano_config = config.llm.providers['openai_gpt5_nano']
            
            # Configure GPT-5-nano settings
            gpt5_nano_config.enabled = True
            gpt5_nano_config.model = "gpt-5-nano"
            # api_key will be loaded from environment variable
            
            # Set as default provider
            config.llm.default_provider = "openai_gpt5_nano"
            
            self.logger.info("✅ GPT-5-nano profile configured")
        else:
            self.logger.error("OpenAI GPT-5-nano provider not found in configuration")
            raise ValueError("OpenAI GPT-5-nano provider not configured in config.yaml")
    
    def _configure_gpt5_mini(self, config):
        """Configure the system to use GPT-5-mini via OpenAI"""
        self.logger.info("🔧 Configuring GPT-5-mini profile...")
        
        # Update existing OpenAI GPT-5-mini provider config
        if hasattr(config.llm, 'providers') and 'openai_gpt5_mini' in config.llm.providers:
            gpt5_mini_config = config.llm.providers['openai_gpt5_mini']
            
            # Configure GPT-5-mini settings
            gpt5_mini_config.enabled = True
            gpt5_mini_config.model = "gpt-5-mini"
            # api_key will be loaded from environment variable
            
            # Set as default provider
            config.llm.default_provider = "openai_gpt5_mini"
            
            self.logger.info("✅ GPT-5-mini profile configured")
        else:
            self.logger.error("OpenAI GPT-5-mini provider not found in configuration")
            raise ValueError("OpenAI GPT-5-mini provider not configured in config.yaml")
    
    def _configure_custom_model(self, config):
        """Configure the system to use a custom model via LM Studio"""
        self.logger.info(f"🔧 Configuring custom model: {self.custom_model}")
        
        # Update existing LM Studio provider config with custom model
        if hasattr(config.llm, 'providers') and 'lmstudio' in config.llm.providers:
            lmstudio_config = config.llm.providers['lmstudio']
            
            # Configure custom model settings
            lmstudio_config.enabled = True
            lmstudio_config.model = self.custom_model
            # Keep existing api_base and api_key settings
            
            # Set as default provider
            config.llm.default_provider = "lmstudio"
            
            self.logger.info(f"✅ Custom model configured: {self.custom_model}")
        else:
            self.logger.error("LM Studio provider not found in configuration")
            raise ValueError("LM Studio provider not configured in config.yaml")

def main():
    """Main entry point for autonomous operation"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Autonomous macOS Agent - Self-directed AI operation"
    )
    parser.add_argument(
        "--config", "-c", 
        default="config.yaml",
        help="Configuration file path"
    )
    parser.add_argument(
        "--daemon", "-d",
        action="store_true",
        help="Run as daemon (background process)"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose logging"
    )
    parser.add_argument(
        "--qwen3-coder",
        action="store_true",
        help="Use Qwen3-Coder model configuration"
    )
    parser.add_argument(
        "--glm45",
        action="store_true",
        help="Use GLM-4.5 model via OpenRouter"
    )
    parser.add_argument(
        "--gpt5-nano",
        action="store_true",
        help="Use GPT-5-nano model via OpenAI"
    )
    parser.add_argument(
        "--gpt5-mini",
        action="store_true",
        help="Use GPT-5-mini model via OpenAI"
    )
    parser.add_argument(
        "--model", "-m",
        type=str,
        help="Override LM Studio model (e.g., 'lucy-128k', 'deepseek-r1-32b')"
    )
    
    args = parser.parse_args()
    
    # Handle daemon mode
    if args.daemon:
        try:
            # Fork to background
            pid = os.fork()
            if pid > 0:
                # Parent process
                print(f"🤖 Autonomous Agent started as daemon (PID: {pid})")
                sys.exit(0)
            
            # Child process continues
            os.setsid()
            os.umask(0)
            
            # Redirect stdout/stderr
            sys.stdout = open('/dev/null', 'w')
            sys.stderr = open('/dev/null', 'w')
            
        except OSError as e:
            print(f"❌ Failed to start daemon: {e}")
            sys.exit(1)
    
    # Create and run autonomous agent
    runner = AutonomousRunner(
        config_path=args.config, 
        use_qwen3_coder=args.qwen3_coder,
        use_glm45=args.glm45,
        use_gpt5_nano=getattr(args, 'gpt5_nano', False),
        use_gpt5_mini=getattr(args, 'gpt5_mini', False),
        custom_model=args.model
    )
    runner.run()

if __name__ == "__main__":
    main()
