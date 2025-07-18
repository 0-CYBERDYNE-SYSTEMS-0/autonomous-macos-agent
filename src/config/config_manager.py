import yaml
import os
from pathlib import Path
from typing import Optional, Dict, Any
from .models import Config, LLMProviderConfig

class ConfigManager:
    def __init__(self, config_path: Optional[str] = None):
        self.config_path = config_path or "config.yaml"
        self._config: Optional[Config] = None
        
    def load_config(self) -> Config:
        """Load configuration from YAML file"""
        if not os.path.exists(self.config_path):
            raise FileNotFoundError(f"Configuration file not found: {self.config_path}")
            
        with open(self.config_path, 'r') as f:
            config_data = yaml.safe_load(f)
            
        # Process environment variables in config
        config_data = self._process_env_vars(config_data)
        
        self._config = Config(**config_data)
        return self._config
    
    def _process_env_vars(self, config_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process environment variables in configuration"""
        def process_value(value):
            if isinstance(value, str) and value.startswith('${') and value.endswith('}'):
                env_var = value[2:-1]
                return os.environ.get(env_var, value)
            elif isinstance(value, dict):
                return {k: process_value(v) for k, v in value.items()}
            elif isinstance(value, list):
                return [process_value(item) for item in value]
            return value
        
        return process_value(config_data)
    
    def get_config(self) -> Config:
        """Get the current configuration"""
        if self._config is None:
            self._config = self.load_config()
        return self._config
    
    def get_enabled_providers(self) -> Dict[str, LLMProviderConfig]:
        """Get all enabled LLM providers"""
        config = self.get_config()
        return {
            name: provider 
            for name, provider in config.llm.providers.items() 
            if provider.enabled
        }
    
    def get_provider_config(self, provider_name: str) -> Optional[LLMProviderConfig]:
        """Get configuration for a specific provider"""
        config = self.get_config()
        return config.llm.providers.get(provider_name)
    
    def update_provider_status(self, provider_name: str, enabled: bool) -> None:
        """Enable or disable a provider"""
        config = self.get_config()
        if provider_name in config.llm.providers:
            config.llm.providers[provider_name].enabled = enabled
    
    def set_default_provider(self, provider_name: str) -> None:
        """Set the default provider"""
        config = self.get_config()
        if provider_name in config.llm.providers:
            config.llm.default_provider = provider_name
    
    def create_directories(self) -> None:
        """Create necessary directories"""
        config = self.get_config()
        
        # Create screenshot directory
        screenshot_dir = Path(config.tools.screenshot.screenshot_dir)
        screenshot_dir.mkdir(parents=True, exist_ok=True)
        
        # Create logs directory
        log_file = Path(config.logging.file)
        log_file.parent.mkdir(parents=True, exist_ok=True)
    
    def validate_config(self) -> bool:
        """Validate the configuration"""
        try:
            config = self.get_config()
            
            # Check if at least one provider is enabled
            enabled_providers = self.get_enabled_providers()
            if not enabled_providers:
                raise ValueError("No LLM providers are enabled")
            
            # Check if default provider is enabled
            if config.llm.default_provider not in enabled_providers:
                raise ValueError(f"Default provider '{config.llm.default_provider}' is not enabled")
            
            # Check if fallback providers are enabled
            for fallback in config.llm.fallback_providers:
                if fallback not in enabled_providers:
                    print(f"Warning: Fallback provider '{fallback}' is not enabled")
            
            return True
            
        except Exception as e:
            print(f"Configuration validation failed: {e}")
            return False