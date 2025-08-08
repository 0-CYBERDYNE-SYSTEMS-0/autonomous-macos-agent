import os
import logging
from typing import Dict, List, Optional, Any
import litellm
from litellm import completion, Router
from litellm.exceptions import AuthenticationError, RateLimitError, APIError
from ..config.models import LLMProviderConfig, Config
from .context_manager import ContextManager
from .conversation_summarizer import ConversationSummarizer
from .prompt_templates import PromptTemplateManager, PromptType
import openai

# Configure LiteLLM to drop unsupported parameters globally
litellm.drop_params = True

class LLMProvider:
    def __init__(self, config: Config):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.router = None
        self._setup_router()
        self._log_configuration()
        
        # Initialize context management components
        self.context_manager = None
        self.conversation_summarizer = None
        self.prompt_template_manager = PromptTemplateManager()
        
        # Initialize context management if we have a default provider
        if hasattr(self.config.llm, 'default_provider') and self.config.llm.default_provider:
            self._initialize_context_management()
    
    def _setup_router(self):
        """Set up LiteLLM router with all enabled providers"""
        enabled_providers = {
            name: provider 
            for name, provider in self.config.llm.providers.items() 
            if provider.enabled
        }
        
        if not enabled_providers:
            raise ValueError("No LLM providers are enabled")
        
        model_list = []
        for provider_name, provider_config in enabled_providers.items():
            model_config = self._get_model_config(provider_name, provider_config)
            if model_config:
                model_list.append(model_config)
        
        if model_list:
            # Configure router settings
            router_settings = {
                "retry_after": 0,     # Don't wait between retries
                "num_retries": 1,     # Reduced retries for faster fallback
            }
            self.router = Router(
                model_list=model_list,
                **router_settings
            )
        
        self.logger.info(f"LLM Router initialized with {len(model_list)} providers")
        
        # Validate GPT-5 models if configured
        self._validate_openai_models()
    
    def _validate_openai_models(self):
        """Validate OpenAI models are available"""
        try:
            openai_key = os.getenv("OPENAI_API_KEY")
            if not openai_key:
                return
            
            client = openai.OpenAI(api_key=openai_key)
            
            # Get available models
            models = client.models.list()
            available_model_ids = [model.id for model in models.data]
            
            # Check configured GPT-5 models
            gpt5_models = ["gpt-5", "gpt-5-mini", "gpt-5-nano"]
            for model_name in gpt5_models:
                if model_name in available_model_ids:
                    self.logger.info(f"✅ Validated OpenAI model: {model_name}")
                else:
                    self.logger.warning(f"⚠️  OpenAI model not found: {model_name}")
                    
        except Exception as e:
            self.logger.warning(f"Could not validate OpenAI models: {e}")
    
    def _get_model_config(self, provider_name: str, provider_config: LLMProviderConfig) -> Optional[Dict[str, Any]]:
        """Get model configuration for a specific provider"""
        try:
            # For OpenAI GPT-5 models, use direct model names without provider prefix
            if provider_name.startswith("openai_gpt5"):
                base_config = {
                    "model_name": provider_name,
                    "litellm_params": {
                        "model": provider_config.model,  # Direct model name (gpt-5-mini, gpt-5-nano, gpt-5)
                        "drop_params": True,
                    }
                }
            else:
                base_config = {
                    "model_name": provider_name,
                    "litellm_params": {
                        "model": f"{provider_name}/{provider_config.model}",
                        "drop_params": True,  # Drop unsupported parameters for all providers
                    }
                }
            
            # Add API key if available
            api_key = provider_config.get_api_key()
            if api_key:
                base_config["litellm_params"]["api_key"] = api_key
            
            # Add API base for local models
            if provider_config.api_base:
                base_config["litellm_params"]["api_base"] = provider_config.api_base
            
            # Special handling for different providers
            if provider_name == "ollama":
                base_config["litellm_params"]["model"] = f"ollama/{provider_config.model}"
            elif provider_name == "external_ollama":
                # External Ollama uses same format as regular Ollama
                base_config["litellm_params"]["model"] = f"ollama/{provider_config.model}"
            elif provider_name == "lmstudio":
                base_config["litellm_params"]["model"] = f"openai/{provider_config.model}"
                base_config["litellm_params"]["api_key"] = provider_config.api_key or "fake_key"
            elif provider_name == "openai" and not provider_name.startswith("openai_gpt5"):
                # Regular OpenAI models (gpt-4o, etc.)
                base_config["litellm_params"]["model"] = provider_config.model
            elif provider_name == "openrouter":
                # OpenRouter models need special handling
                base_config["litellm_params"]["model"] = f"openrouter/{provider_config.model}"
            
            return base_config
            
        except Exception as e:
            self.logger.error(f"Failed to configure provider {provider_name}: {e}")
            return None
    
    def complete(self, 
                 messages: List[Dict[str, str]], 
                 model: Optional[str] = None,
                 **kwargs) -> Dict[str, Any]:
        """Complete a conversation with fallback handling"""
        model_name = model or self.config.llm.default_provider
        
        # Convert parameters for GPT-5 models
        kwargs = self._convert_gpt5_parameters(model_name, kwargs)
        
        # Try primary model
        try:
            if self.router:
                response = self.router.completion(
                    model=model_name,
                    messages=messages,
                    **kwargs
                )
            else:
                response = self._direct_completion(model_name, messages, **kwargs)
            
            return self._format_response(response)
            
        except Exception as e:
            self.logger.warning(f"Primary model {model_name} failed: {e}")
            
            # Try fallback providers
            for fallback_provider in self.config.llm.fallback_providers:
                if fallback_provider == model_name:
                    continue
                    
                try:
                    self.logger.info(f"Trying fallback provider: {fallback_provider}")
                    
                    # Convert parameters for GPT-5 fallback models too
                    fallback_kwargs = self._convert_gpt5_parameters(fallback_provider, kwargs)
                    
                    if self.router:
                        response = self.router.completion(
                            model=fallback_provider,
                            messages=messages,
                            **fallback_kwargs
                        )
                    else:
                        response = self._direct_completion(fallback_provider, messages, **fallback_kwargs)
                    
                    return self._format_response(response)
                    
                except Exception as fallback_error:
                    self.logger.warning(f"Fallback provider {fallback_provider} failed: {fallback_error}")
                    continue
            
            # If all providers fail, return a consistent error response
            self.logger.error(f"All providers failed. Original error: {e}")
            return {
                "content": f"Error: All LLM providers failed. {str(e)}",
                "model": "none",
                "usage": None,
                "finish_reason": "error"
            }
    
    def _direct_completion(self, provider_name: str, messages: List[Dict[str, str]], **kwargs) -> Dict[str, Any]:
        """Direct completion without router"""
        provider_config = self.config.llm.providers.get(provider_name)
        if not provider_config:
            raise ValueError(f"Provider {provider_name} not found")
        
        # Set up environment variables for the provider
        api_key = provider_config.get_api_key()
        if api_key:
            if provider_name == "openai" or provider_name.startswith("openai_"):
                os.environ["OPENAI_API_KEY"] = api_key
            elif provider_name == "anthropic":
                os.environ["ANTHROPIC_API_KEY"] = api_key
            elif provider_name == "groq":
                os.environ["GROQ_API_KEY"] = api_key
            elif provider_name == "openrouter":
                os.environ["OPENROUTER_API_KEY"] = api_key
        
        # Build model identifier
        if provider_name == "ollama" or provider_name == "external_ollama":
            model_id = f"ollama/{provider_config.model}"
        elif provider_name == "lmstudio":
            model_id = f"openai/{provider_config.model}"
        elif provider_name.startswith("openai_gpt5"):
            # GPT-5 models use direct model names (gpt-5-mini, gpt-5-nano, gpt-5)
            model_id = provider_config.model
        elif provider_name == "openai":
            # Regular OpenAI models use direct model names (gpt-4o, etc.)
            model_id = provider_config.model
        elif provider_name == "openrouter":
            model_id = f"openrouter/{provider_config.model}"
        else:
            model_id = f"{provider_name}/{provider_config.model}"
        
        completion_kwargs = {
            "model": model_id,
            "messages": messages,
            "drop_params": True,  # Drop unsupported parameters
            **kwargs
        }
        
        # Add API base for local models
        if provider_config.api_base:
            completion_kwargs["api_base"] = provider_config.api_base
        
        return completion(**completion_kwargs)
    
    def _format_response(self, response: Any) -> Dict[str, Any]:
        """Format the response from LiteLLM"""
        try:
            if hasattr(response, 'choices') and response.choices:
                return {
                    "content": response.choices[0].message.content,
                    "model": response.model,
                    "usage": response.usage.dict() if hasattr(response, 'usage') else None,
                    "finish_reason": response.choices[0].finish_reason
                }
            else:
                return {
                    "content": str(response),
                    "model": "unknown",
                    "usage": None,
                    "finish_reason": "unknown"
                }
        except Exception as e:
            self.logger.error(f"Failed to format response: {e}")
            return {
                "content": str(response),
                "model": "unknown",
                "usage": None,
                "finish_reason": "error"
            }
    
    def _convert_gpt5_parameters(self, model_name: str, kwargs: Dict[str, Any]) -> Dict[str, Any]:
        """Convert parameters for GPT-5 models to use correct API format"""
        # Check if this is a GPT-5 model
        is_gpt5_model = self._is_gpt5_model(model_name)
        
        # Copy kwargs to avoid modifying original
        converted_kwargs = kwargs.copy()
        
        # Remove GPT-5 specific parameters from non-GPT-5 models
        if not is_gpt5_model:
            # Remove any GPT-5 specific parameters that may have been passed
            converted_kwargs.pop('reasoning_effort', None)
            converted_kwargs.pop('verbosity', None)
            # Convert max_completion_tokens back to max_tokens for non-GPT-5 models
            if 'max_completion_tokens' in converted_kwargs:
                converted_kwargs['max_tokens'] = converted_kwargs.pop('max_completion_tokens')
            return converted_kwargs
        
        # GPT-5 model specific handling
        # Convert max_tokens to max_completion_tokens for GPT-5
        if 'max_tokens' in converted_kwargs:
            converted_kwargs['max_completion_tokens'] = converted_kwargs.pop('max_tokens')
        
        # Add default GPT-5 parameters if not specified
        if 'verbosity' not in converted_kwargs:
            converted_kwargs['verbosity'] = 'medium'  # Default verbosity
        
        if 'reasoning_effort' not in converted_kwargs:
            converted_kwargs['reasoning_effort'] = 'medium'  # Default reasoning effort
        
        return converted_kwargs
    
    def _is_gpt5_model(self, model_name: str) -> bool:
        """Check if the model is a GPT-5 variant"""
        gpt5_models = [
            'gpt-5', 'gpt-5-nano', 'gpt-5-mini',
            'openai_gpt5', 'openai_gpt5_nano', 'openai_gpt5_mini'
        ]
        return model_name in gpt5_models or any(gpt5 in model_name.lower() for gpt5 in ['gpt-5', 'gpt5'])
    
    def get_available_providers(self) -> List[str]:
        """Get list of available providers"""
        return [
            name for name, provider in self.config.llm.providers.items()
            if provider.enabled
        ]
    
    def health_check(self) -> Dict[str, bool]:
        """Check health of all providers"""
        results = {}
        
        for provider_name in self.get_available_providers():
            try:
                test_messages = [{"role": "user", "content": "Hello"}]
                self.complete(test_messages, model=provider_name)
                results[provider_name] = True
            except Exception as e:
                self.logger.warning(f"Health check failed for {provider_name}: {e}")
                results[provider_name] = False
        
        return results
    
    def _log_configuration(self) -> None:
        """Log current LLM provider configuration for debugging"""
        self.logger.info("=== LLM Provider Configuration ===")
        self.logger.info(f"Default provider: {self.config.llm.default_provider}")
        self.logger.info(f"Fallback providers: {self.config.llm.fallback_providers}")
        
        enabled_providers = self.get_available_providers()
        self.logger.info(f"Enabled providers: {enabled_providers}")
        
        for provider_name in enabled_providers:
            provider_config = self.config.llm.providers[provider_name]
            api_key_status = "SET" if provider_config.get_api_key() else "NOT SET"
            self.logger.info(f"  {provider_name}: {provider_config.model} (API key: {api_key_status})")
            if provider_config.api_base:
                self.logger.info(f"    API base: {provider_config.api_base}")
        
        self.logger.info("=== End Configuration ===")
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get detailed information about configured models"""
        info = {
            "default_provider": self.config.llm.default_provider,
            "fallback_providers": self.config.llm.fallback_providers,
            "providers": {}
        }
        
        for provider_name, provider_config in self.config.llm.providers.items():
            info["providers"][provider_name] = {
                "enabled": provider_config.enabled,
                "model": provider_config.model,
                "api_base": provider_config.api_base,
                "has_api_key": bool(provider_config.get_api_key())
            }
        
        return info
    
    def _initialize_context_management(self):
        """Initialize context management components"""
        try:
            # Get model name for context manager
            default_provider = self.config.llm.default_provider
            provider_config = self.config.llm.providers.get(default_provider)
            
            if provider_config:
                model_name = provider_config.model
                self.context_manager = ContextManager(model_name)
                self.conversation_summarizer = ConversationSummarizer(self)
                self.logger.info(f"Context management initialized for {model_name}")
            else:
                self.logger.warning(f"Could not initialize context management for {default_provider}")
                
        except Exception as e:
            self.logger.error(f"Failed to initialize context management: {e}")
    
    def complete_with_context_management(self,
                                       messages: List[Dict[str, str]],
                                       model: Optional[str] = None,
                                       max_context_tokens: Optional[int] = None,
                                       **kwargs) -> Dict[str, Any]:
        """
        Complete with intelligent context management and compression
        
        Args:
            messages: Conversation messages
            model: Model to use (optional)
            max_context_tokens: Override default context limit
            **kwargs: Additional completion parameters
            
        Returns:
            Completion response
        """
        if not self.context_manager:
            # Fallback to regular completion if context management not available
            return self.complete(messages, model, **kwargs)
        
        try:
            # Determine effective token limit
            if max_context_tokens is None:
                max_context_tokens = self.context_manager.max_available_tokens
            
            # Compress messages if needed
            compressed_messages = self.conversation_summarizer.compress_conversation_history(
                messages, max_context_tokens
            )
            
            # Log context statistics
            original_tokens = sum(self.context_manager.estimate_tokens(msg.get('content', '')) 
                                for msg in messages)
            compressed_tokens = sum(self.context_manager.estimate_tokens(msg.get('content', '')) 
                                  for msg in compressed_messages)
            
            if original_tokens != compressed_tokens:
                self.logger.info(f"Context compressed: {original_tokens} → {compressed_tokens} tokens "
                               f"({compressed_tokens/original_tokens*100:.1f}%)")
            
            # Call regular completion with compressed messages
            return self.complete(compressed_messages, model, **kwargs)
            
        except Exception as e:
            self.logger.error(f"Context management failed, falling back to regular completion: {e}")
            return self.complete(messages, model, **kwargs)
    
    def generate_optimized_prompt(self,
                                prompt_type: PromptType,
                                context: Dict[str, Any],
                                max_tokens: int = 1000,
                                include_creative: bool = True) -> str:
        """Generate optimized prompt using template system"""
        return self.prompt_template_manager.generate_prompt(
            prompt_type, context, max_tokens, include_creative
        )