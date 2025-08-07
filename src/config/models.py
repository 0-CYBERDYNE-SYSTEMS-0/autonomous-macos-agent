from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any
import os

class LLMProviderConfig(BaseModel):
    model: str
    api_key: Optional[str] = None
    api_base: Optional[str] = None
    enabled: bool = True
    
    def get_api_key(self) -> Optional[str]:
        if self.api_key and self.api_key.startswith('${') and self.api_key.endswith('}'):
            env_var = self.api_key[2:-1]
            return os.environ.get(env_var)
        return self.api_key

class LLMConfig(BaseModel):
    providers: Dict[str, LLMProviderConfig]
    default_provider: str = "anthropic"
    fallback_providers: List[str] = ["openai", "groq"]

class AgentConfig(BaseModel):
    name: str = "MacOS-Agent"
    max_agents: int = 4
    task_timeout: int = 300
    max_retries: int = 3
    safety_mode: bool = True

class OrchestratorConfig(BaseModel):
    parallel_execution: bool = True
    max_workers: int = 4
    enable_synthesis: bool = True
    synthesis_model: str = "anthropic/claude-3-sonnet-20240229"
    progress_tracking: bool = True

class ToolConfig(BaseModel):
    enabled: bool = True

class ScreenshotConfig(ToolConfig):
    save_screenshots: bool = True
    screenshot_dir: str = "./screenshots"

class MouseConfig(ToolConfig):
    click_delay: float = 0.1
    drag_delay: float = 0.1

class KeyboardConfig(ToolConfig):
    type_delay: float = 0.05
    hotkey_delay: float = 0.1

class AppControlConfig(ToolConfig):
    wait_for_apps: bool = True
    app_timeout: int = 10

# Vision tool configuration
class VisionConfig(ToolConfig):
    """Configuration for VisionTool (Granite 3.2 Vision via Ollama)"""
    model: str = "granite3.2-vision:latest"
    api_base: str = "http://localhost:11434/v1"
    prompt_prefix: str = "You are the macOS vision assistant. Analyse the screenshot and answer:"


class ToolsConfig(BaseModel):
    screenshot: ScreenshotConfig = ScreenshotConfig()
    mouse: MouseConfig = MouseConfig()
    keyboard: KeyboardConfig = KeyboardConfig()
    app_control: AppControlConfig = AppControlConfig()
    vision: VisionConfig = VisionConfig()

class SafetyConfig(BaseModel):
    max_task_duration: int = 3600
    max_daily_tasks: int = 100
    require_confirmation: bool = False
    restricted_apps: List[str] = []
    restricted_actions: List[str] = []

class LoggingConfig(BaseModel):
    level: str = "INFO"
    file: str = "./logs/agent.log"
    max_size: str = "10MB"
    backup_count: int = 5

class Config(BaseModel):
    agent: AgentConfig = AgentConfig()
    llm: LLMConfig
    orchestrator: OrchestratorConfig = OrchestratorConfig()
    tools: ToolsConfig = ToolsConfig()
    safety: SafetyConfig = SafetyConfig()
    logging: LoggingConfig = LoggingConfig()