"""
Context Management System for Autonomous Agent

Handles token counting, context compression, and intelligent truncation
to prevent token limit overruns while preserving decision-making quality.
"""

import re
import json
import logging
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)

class ModelType(Enum):
    """Supported model types with their characteristics"""
    GPT_4 = "gpt-4"
    GPT_4_TURBO = "gpt-4-turbo"  
    GPT_5 = "gpt-5"
    GPT_5_NANO = "gpt-5-nano"
    GPT_5_MINI = "gpt-5-mini"
    CLAUDE_3_SONNET = "claude-3-sonnet"
    CLAUDE_3_OPUS = "claude-3-opus"
    GLM_4_5 = "glm-4.5"
    LLAMA_3_70B = "llama-3-70b"
    QWEN_2_5 = "qwen2.5"

@dataclass
class ModelConfig:
    """Configuration for different model types"""
    max_tokens: int
    tokens_per_char: float  # Rough estimation
    safety_margin: float = 0.1  # Reserve 10% for safety

# Model configurations with context limits
MODEL_CONFIGS = {
    ModelType.GPT_4: ModelConfig(8192, 0.25),
    ModelType.GPT_4_TURBO: ModelConfig(128000, 0.25),
    ModelType.GPT_5: ModelConfig(131072, 0.25),  # GPT-5 full model
    ModelType.GPT_5_NANO: ModelConfig(131072, 0.25),  # GPT-5-nano (fastest/cheapest)
    ModelType.GPT_5_MINI: ModelConfig(131072, 0.25),  # GPT-5-mini (mid-tier)
    ModelType.CLAUDE_3_SONNET: ModelConfig(200000, 0.25),
    ModelType.CLAUDE_3_OPUS: ModelConfig(200000, 0.25), 
    ModelType.GLM_4_5: ModelConfig(131072, 0.3),  # More conservative for GLM
    ModelType.LLAMA_3_70B: ModelConfig(8192, 0.25),
    ModelType.QWEN_2_5: ModelConfig(32768, 0.3),
}

@dataclass
class ContextBudget:
    """Token budget allocation for different context types"""
    identity: int = 0
    goals: int = 0
    memory: int = 0
    conversation: int = 0
    system_prompt: int = 0
    tools: int = 0
    total_available: int = 0

class ContextPriority(Enum):
    """Priority levels for context elements"""
    CRITICAL = 1    # Core identity, current goals
    HIGH = 2        # Recent decisions, key memories
    MEDIUM = 3      # Extended memory, conversation history
    LOW = 4         # Older context, verbose details

@dataclass
class ContextElement:
    """Represents a piece of context with metadata"""
    content: str
    priority: ContextPriority
    timestamp: Optional[float] = None
    category: str = "general"
    tokens: Optional[int] = None

class ContextManager:
    """Intelligent context management with compression and prioritization"""
    
    def __init__(self, model_name: str = "glm-4.5"):
        self.logger = logging.getLogger(__name__)
        self.model_type = self._detect_model_type(model_name)
        self.config = MODEL_CONFIGS.get(self.model_type, MODEL_CONFIGS[ModelType.GLM_4_5])
        
        # Calculate available tokens after safety margin
        self.max_available_tokens = int(self.config.max_tokens * (1 - self.config.safety_margin))
        
        self.logger.info(f"Context manager initialized for {model_name}")
        self.logger.info(f"Max tokens: {self.config.max_tokens}, Available: {self.max_available_tokens}")
    
    def _detect_model_type(self, model_name: str) -> ModelType:
        """Detect model type from model name"""
        model_lower = model_name.lower()
        
        # GPT-5 model detection (most specific first, support both dashes and underscores)
        if "gpt-5-nano" in model_lower or "gpt5_nano" in model_lower:
            return ModelType.GPT_5_NANO
        elif "gpt-5-mini" in model_lower or "gpt5_mini" in model_lower:
            return ModelType.GPT_5_MINI
        elif "gpt-5" in model_lower or "gpt5" in model_lower:
            return ModelType.GPT_5
        elif "gpt-4-turbo" in model_lower:
            return ModelType.GPT_4_TURBO
        elif "gpt-4" in model_lower:
            return ModelType.GPT_4
        elif "claude-3-opus" in model_lower:
            return ModelType.CLAUDE_3_OPUS
        elif "claude-3-sonnet" in model_lower or "claude-3" in model_lower:
            return ModelType.CLAUDE_3_SONNET
        elif "glm-4.5" in model_lower or "glm45" in model_lower:
            return ModelType.GLM_4_5
        elif "llama-3-70b" in model_lower or "llama3-70b" in model_lower:
            return ModelType.LLAMA_3_70B
        elif "qwen" in model_lower:
            return ModelType.QWEN_2_5
        else:
            self.logger.warning(f"Unknown model {model_name}, defaulting to GPT-5-nano config")
            return ModelType.GPT_5_NANO
    
    def estimate_tokens(self, text: str) -> int:
        """Estimate token count for text"""
        if not text:
            return 0
        return max(1, int(len(text) * self.config.tokens_per_char))
    
    def calculate_context_budget(self, system_prompt_size: int = 0) -> ContextBudget:
        """Calculate token budget allocation across context types"""
        available = self.max_available_tokens - system_prompt_size
        
        budget = ContextBudget()
        budget.total_available = available
        budget.system_prompt = system_prompt_size
        
        # Allocate remaining tokens with priority weighting
        budget.identity = int(available * 0.15)      # 15% - Core identity 
        budget.goals = int(available * 0.20)         # 20% - Current goals
        budget.memory = int(available * 0.35)        # 35% - Memory and experiences
        budget.conversation = int(available * 0.25)  # 25% - Conversation history
        budget.tools = int(available * 0.05)         # 5% - Tool descriptions
        
        return budget
    
    def compress_context_elements(self, elements: List[ContextElement], 
                                 max_tokens: int) -> List[ContextElement]:
        """Compress and prioritize context elements to fit within token limit"""
        
        # Sort by priority and recency
        sorted_elements = sorted(elements, 
                               key=lambda x: (x.priority.value, -(x.timestamp or 0)))
        
        compressed = []
        total_tokens = 0
        
        for element in sorted_elements:
            element_tokens = element.tokens or self.estimate_tokens(element.content)
            
            if total_tokens + element_tokens <= max_tokens:
                compressed.append(element)
                total_tokens += element_tokens
            elif element.priority == ContextPriority.CRITICAL:
                # For critical elements, compress instead of dropping
                compressed_content = self._compress_text(element.content, 
                                                       max_tokens - total_tokens)
                if compressed_content:
                    compressed_element = ContextElement(
                        content=compressed_content,
                        priority=element.priority,
                        timestamp=element.timestamp,
                        category=f"{element.category}_compressed",
                        tokens=self.estimate_tokens(compressed_content)
                    )
                    compressed.append(compressed_element)
                    total_tokens += compressed_element.tokens
                break
        
        self.logger.debug(f"Compressed {len(elements)} elements to {len(compressed)} "
                         f"({total_tokens}/{max_tokens} tokens)")
        
        return compressed
    
    def _compress_text(self, text: str, max_tokens: int) -> str:
        """Simple text compression - keep first and last parts, summarize middle"""
        if not text or max_tokens <= 10:
            return ""
        
        estimated_tokens = self.estimate_tokens(text)
        if estimated_tokens <= max_tokens:
            return text
        
        # Simple compression: keep beginning and end, add summary marker
        compression_ratio = max_tokens / estimated_tokens
        chars_to_keep = int(len(text) * compression_ratio)
        
        if chars_to_keep < 100:
            return text[:chars_to_keep] + "..."
        
        start_chars = chars_to_keep // 3
        end_chars = chars_to_keep // 3
        
        return (text[:start_chars] + 
                f"\n... [COMPRESSED: {estimated_tokens - max_tokens} tokens removed] ...\n" +
                text[-end_chars:])
    
    def format_messages_with_budget(self, 
                                   system_prompt: str,
                                   identity_context: str = "",
                                   goals_context: str = "",
                                   memory_context: str = "",
                                   conversation_history: List[Dict[str, str]] = None,
                                   tools_context: str = "",
                                   user_message: str = "") -> List[Dict[str, str]]:
        """Format messages within token budget constraints"""
        
        conversation_history = conversation_history or []
        
        # Calculate system prompt tokens
        system_tokens = self.estimate_tokens(system_prompt)
        budget = self.calculate_context_budget(system_tokens)
        
        # Create context elements with priorities
        elements = []
        
        if identity_context:
            elements.append(ContextElement(
                content=identity_context,
                priority=ContextPriority.CRITICAL,
                category="identity"
            ))
        
        if goals_context:
            elements.append(ContextElement(
                content=goals_context,
                priority=ContextPriority.CRITICAL, 
                category="goals"
            ))
        
        if memory_context:
            elements.append(ContextElement(
                content=memory_context,
                priority=ContextPriority.HIGH,
                category="memory"
            ))
        
        if tools_context:
            elements.append(ContextElement(
                content=tools_context,
                priority=ContextPriority.MEDIUM,
                category="tools"
            ))
        
        # Compress each category within its budget
        identity_compressed = self._compress_context_by_category(elements, "identity", budget.identity)
        goals_compressed = self._compress_context_by_category(elements, "goals", budget.goals)
        memory_compressed = self._compress_context_by_category(elements, "memory", budget.memory)
        tools_compressed = self._compress_context_by_category(elements, "tools", budget.tools)
        
        # Compress conversation history
        conversation_compressed = self._compress_conversation_history(
            conversation_history, budget.conversation)
        
        # Build final system message
        context_parts = []
        if identity_compressed:
            context_parts.append(f"## Identity\n{identity_compressed}")
        if goals_compressed:
            context_parts.append(f"## Current Goals\n{goals_compressed}")
        if memory_compressed:
            context_parts.append(f"## Relevant Memory\n{memory_compressed}")
        if tools_compressed:
            context_parts.append(f"## Available Tools\n{tools_compressed}")
        
        enhanced_system_prompt = system_prompt
        if context_parts:
            enhanced_system_prompt += "\n\n" + "\n\n".join(context_parts)
        
        # Build messages list
        messages = [{"role": "system", "content": enhanced_system_prompt}]
        
        # Add compressed conversation history
        messages.extend(conversation_compressed)
        
        # Add user message if provided
        if user_message:
            messages.append({"role": "user", "content": user_message})
        
        # Final token check
        total_tokens = sum(self.estimate_tokens(msg["content"]) for msg in messages)
        self.logger.info(f"Final message tokens: {total_tokens}/{self.max_available_tokens}")
        
        if total_tokens > self.max_available_tokens:
            self.logger.warning(f"Still over token limit! Emergency truncation needed.")
            messages = self._emergency_truncate(messages)
        
        return messages
    
    def _compress_context_by_category(self, elements: List[ContextElement], 
                                    category: str, max_tokens: int) -> str:
        """Compress context elements for a specific category"""
        category_elements = [e for e in elements if e.category == category]
        if not category_elements:
            return ""
        
        compressed = self.compress_context_elements(category_elements, max_tokens)
        return "\n".join(e.content for e in compressed)
    
    def _compress_conversation_history(self, history: List[Dict[str, str]], 
                                     max_tokens: int) -> List[Dict[str, str]]:
        """Compress conversation history to fit within token budget"""
        if not history:
            return []
        
        # Keep recent messages in full, compress older ones
        compressed_history = []
        total_tokens = 0
        
        # Start from most recent and work backwards
        for i, message in enumerate(reversed(history)):
            message_tokens = self.estimate_tokens(message["content"])
            
            if total_tokens + message_tokens <= max_tokens:
                compressed_history.insert(0, message)
                total_tokens += message_tokens
            elif i < 5:  # Keep at least last 5 exchanges even if compressed
                # Compress this message
                available_tokens = max_tokens - total_tokens
                if available_tokens > 50:  # Minimum useful size
                    compressed_content = self._compress_text(message["content"], available_tokens)
                    compressed_message = {
                        "role": message["role"],
                        "content": compressed_content
                    }
                    compressed_history.insert(0, compressed_message)
                    total_tokens += self.estimate_tokens(compressed_content)
                break
            else:
                break
        
        return compressed_history
    
    def _emergency_truncate(self, messages: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """Emergency truncation when still over token limit"""
        self.logger.warning("Performing emergency truncation")
        
        if len(messages) <= 2:  # System + user message minimum
            return messages
        
        # Keep system message and last user message, truncate everything else
        truncated = [messages[0]]  # System message
        
        # Add compressed middle content
        if len(messages) > 2:
            truncated.append({
                "role": "assistant", 
                "content": "[Previous conversation truncated due to token limits]"
            })
        
        # Add last message
        truncated.append(messages[-1])
        
        return truncated
    
    def get_context_stats(self, messages: List[Dict[str, str]]) -> Dict[str, Any]:
        """Get statistics about current context usage"""
        total_tokens = sum(self.estimate_tokens(msg["content"]) for msg in messages)
        
        return {
            "total_tokens": total_tokens,
            "max_tokens": self.config.max_tokens,
            "available_tokens": self.max_available_tokens,
            "utilization": total_tokens / self.max_available_tokens,
            "safety_margin": self.config.safety_margin,
            "model_type": self.model_type.value,
            "message_count": len(messages)
        }