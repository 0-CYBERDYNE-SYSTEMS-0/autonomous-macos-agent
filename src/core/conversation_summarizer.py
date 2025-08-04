"""
Conversation Summarization System

Provides intelligent conversation history compression and summarization
to maintain context while staying within token limits.
"""

import logging
import json
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class ConversationChunk:
    """Represents a chunk of conversation with metadata"""
    messages: List[Dict[str, str]]
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    topic: Optional[str] = None
    importance: int = 1  # 1-10 scale
    tokens: Optional[int] = None

@dataclass
class SummarySegment:
    """Represents a summarized segment of conversation"""
    summary: str
    message_count: int
    time_span: str
    key_decisions: List[str]
    outcomes: List[str]
    importance: int

class ConversationSummarizer:
    """Intelligent conversation history summarization and compression"""
    
    def __init__(self, llm_provider=None):
        self.llm_provider = llm_provider
        self.logger = logging.getLogger(__name__)
    
    def compress_conversation_history(self, 
                                    messages: List[Dict[str, str]], 
                                    max_tokens: int,
                                    keep_recent: int = 10) -> List[Dict[str, str]]:
        """
        Compress conversation history to fit within token budget
        
        Args:
            messages: Full conversation history
            max_tokens: Maximum tokens to use
            keep_recent: Number of recent messages to keep in full
            
        Returns:
            Compressed conversation history
        """
        if not messages:
            return []
        
        # Rough token estimation (4 chars per token)
        def estimate_tokens(text: str) -> int:
            return max(1, len(text) // 4)
        
        # Keep system message if present
        system_messages = [msg for msg in messages if msg.get('role') == 'system']
        conversation_messages = [msg for msg in messages if msg.get('role') != 'system']
        
        # Always keep recent messages in full
        recent_messages = conversation_messages[-keep_recent:] if len(conversation_messages) > keep_recent else conversation_messages
        older_messages = conversation_messages[:-keep_recent] if len(conversation_messages) > keep_recent else []
        
        # Calculate token usage for recent messages
        recent_tokens = sum(estimate_tokens(msg['content']) for msg in recent_messages)
        available_for_summary = max_tokens - recent_tokens
        
        compressed_history = system_messages.copy()
        
        # If we have older messages and space for summary
        if older_messages and available_for_summary > 100:
            summary = self._create_conversation_summary(older_messages, available_for_summary)
            if summary:
                compressed_history.append({
                    'role': 'assistant',
                    'content': f"[Previous conversation summary: {summary}]"
                })
        
        # Add recent messages
        compressed_history.extend(recent_messages)
        
        # Final token check and emergency truncation if needed
        total_tokens = sum(estimate_tokens(msg['content']) for msg in compressed_history)
        if total_tokens > max_tokens:
            self.logger.warning(f"Still over token limit after compression: {total_tokens}/{max_tokens}")
            compressed_history = self._emergency_truncate_conversation(compressed_history, max_tokens)
        
        return compressed_history
    
    def _create_conversation_summary(self, messages: List[Dict[str, str]], max_tokens: int) -> str:
        """Create a summary of conversation messages"""
        if not messages:
            return ""
        
        # Try LLM-based summarization if provider available
        if self.llm_provider and len(messages) > 5:
            llm_summary = self._llm_summarize_conversation(messages, max_tokens)
            if llm_summary:
                return llm_summary
        
        # Fallback to rule-based summarization
        return self._rule_based_conversation_summary(messages, max_tokens)
    
    def _llm_summarize_conversation(self, messages: List[Dict[str, str]], max_tokens: int) -> Optional[str]:
        """Use LLM to create intelligent conversation summary"""
        try:
            # Create summarization prompt
            conversation_text = self._format_messages_for_summarization(messages)
            
            summary_prompt = f"""Please create a concise summary of this conversation, focusing on:
1. Key decisions made
2. Important outcomes or conclusions
3. Context that would be needed for future messages
4. Any unresolved issues or ongoing topics

Keep the summary under {max_tokens // 4} words.

Conversation to summarize:
{conversation_text}

Summary:"""
            
            # Call LLM for summarization
            summary_messages = [{'role': 'user', 'content': summary_prompt}]
            response = self.llm_provider.complete(summary_messages, max_tokens=max_tokens)
            
            if response and len(response.strip()) > 10:
                return response.strip()
                
        except Exception as e:
            self.logger.debug(f"LLM summarization failed: {e}")
        
        return None
    
    def _format_messages_for_summarization(self, messages: List[Dict[str, str]]) -> str:
        """Format messages for LLM summarization"""
        formatted_lines = []
        
        for msg in messages[-20:]:  # Limit to last 20 messages for summarization
            role = msg.get('role', 'unknown')
            content = msg.get('content', '')[:500]  # Truncate very long messages
            
            if role == 'user':
                formatted_lines.append(f"User: {content}")
            elif role == 'assistant':
                formatted_lines.append(f"Assistant: {content}")
            elif role == 'system':
                formatted_lines.append(f"System: {content}")
        
        return "\n".join(formatted_lines)
    
    def _rule_based_conversation_summary(self, messages: List[Dict[str, str]], max_tokens: int) -> str:
        """Create rule-based conversation summary"""
        try:
            # Extract key information
            user_requests = []
            assistant_actions = []
            decisions = []
            errors = []
            
            for msg in messages:
                role = msg.get('role', '')
                content = msg.get('content', '')
                
                if role == 'user':
                    # Extract user requests/questions
                    if any(word in content.lower() for word in ['can you', 'please', 'help', 'how', 'what', 'why', 'where']):
                        user_requests.append(self._extract_key_phrases(content)[:100])
                
                elif role == 'assistant':
                    # Extract actions and decisions
                    if any(word in content.lower() for word in ['i will', 'let me', 'i\'ll', 'completed', 'finished']):
                        assistant_actions.append(self._extract_key_phrases(content)[:100])
                    
                    # Extract errors or issues
                    if any(word in content.lower() for word in ['error', 'failed', 'issue', 'problem']):
                        errors.append(self._extract_key_phrases(content)[:80])
            
            # Build summary
            summary_parts = []
            
            if user_requests:
                summary_parts.append(f"User requested: {'; '.join(user_requests[:3])}")
            
            if assistant_actions:
                summary_parts.append(f"Assistant: {'; '.join(assistant_actions[:3])}")
            
            if errors:
                summary_parts.append(f"Issues: {'; '.join(errors[:2])}")
            
            summary = ". ".join(summary_parts)
            
            # Ensure summary fits within token budget
            max_chars = max_tokens * 4
            if len(summary) > max_chars:
                summary = summary[:max_chars-3] + "..."
            
            return summary if summary else f"Conversation with {len(messages)} messages"
            
        except Exception as e:
            self.logger.debug(f"Rule-based summarization failed: {e}")
            return f"Previous conversation ({len(messages)} messages)"
    
    def _extract_key_phrases(self, text: str, max_length: int = 200) -> str:
        """Extract key phrases from text"""
        # Simple extraction - remove common words and keep important phrases
        text = text.strip()
        
        # Remove very common phrases
        common_phrases = [
            "I need to", "Let me", "I will", "I'll", "Can you", 
            "Please", "Thank you", "I think", "It looks like",
            "I'm going to", "I want to", "I would like to"
        ]
        
        for phrase in common_phrases:
            text = text.replace(phrase, "")
        
        # Truncate if too long
        if len(text) > max_length:
            text = text[:max_length].rsplit(' ', 1)[0] + "..."
        
        return text.strip()
    
    def _emergency_truncate_conversation(self, messages: List[Dict[str, str]], max_tokens: int) -> List[Dict[str, str]]:
        """Emergency truncation when still over token limit"""
        def estimate_tokens(text: str) -> int:
            return max(1, len(text) // 4)
        
        if not messages:
            return []
        
        # Keep system message and last user message at minimum
        system_messages = [msg for msg in messages if msg.get('role') == 'system']
        other_messages = [msg for msg in messages if msg.get('role') != 'system']
        
        # Start with system messages
        result = system_messages.copy()
        remaining_tokens = max_tokens - sum(estimate_tokens(msg['content']) for msg in result)
        
        if other_messages:
            # Try to keep the last message (usually most important)
            last_message = other_messages[-1]
            last_tokens = estimate_tokens(last_message['content'])
            
            if last_tokens <= remaining_tokens:
                result.append(last_message)
                remaining_tokens -= last_tokens
                
                # Add as many previous messages as possible
                for msg in reversed(other_messages[:-1]):
                    msg_tokens = estimate_tokens(msg['content'])
                    if msg_tokens <= remaining_tokens:
                        result.insert(-1, msg)  # Insert before last message
                        remaining_tokens -= msg_tokens
                    else:
                        break
            else:
                # Even last message is too long, truncate it
                max_chars = remaining_tokens * 4
                truncated_content = last_message['content'][:max_chars-20] + "... [truncated]"
                result.append({
                    'role': last_message['role'],
                    'content': truncated_content
                })
        
        return result
    
    def analyze_conversation_patterns(self, messages: List[Dict[str, str]]) -> Dict[str, Any]:
        """Analyze conversation patterns for future optimization"""
        if not messages:
            return {}
        
        analysis = {
            'total_messages': len(messages),
            'user_messages': len([m for m in messages if m.get('role') == 'user']),
            'assistant_messages': len([m for m in messages if m.get('role') == 'assistant']),
            'system_messages': len([m for m in messages if m.get('role') == 'system']),
            'avg_message_length': sum(len(m.get('content', '')) for m in messages) / len(messages),
            'total_characters': sum(len(m.get('content', '')) for m in messages),
            'estimated_tokens': sum(len(m.get('content', '')) // 4 for m in messages)
        }
        
        # Identify conversation topics/themes
        topics = self._identify_conversation_topics(messages)
        if topics:
            analysis['topics'] = topics
        
        # Identify repetitive patterns
        patterns = self._identify_repetitive_patterns(messages)
        if patterns:
            analysis['repetitive_patterns'] = patterns
        
        return analysis
    
    def _identify_conversation_topics(self, messages: List[Dict[str, str]]) -> List[str]:
        """Identify main topics in conversation"""
        topics = []
        
        # Simple keyword-based topic identification
        content_text = ' '.join(msg.get('content', '') for msg in messages if msg.get('role') in ['user', 'assistant'])
        content_lower = content_text.lower()
        
        topic_keywords = {
            'file_operations': ['file', 'read', 'write', 'directory', 'folder'],
            'code_development': ['code', 'function', 'class', 'programming', 'implement'],
            'system_tasks': ['system', 'command', 'terminal', 'bash', 'execute'],
            'data_analysis': ['data', 'analyze', 'chart', 'graph', 'statistics'],
            'web_operations': ['web', 'browser', 'url', 'website', 'http'],
            'automation': ['automate', 'script', 'workflow', 'task', 'schedule']
        }
        
        for topic, keywords in topic_keywords.items():
            if sum(content_lower.count(keyword) for keyword in keywords) >= 3:
                topics.append(topic)
        
        return topics
    
    def _identify_repetitive_patterns(self, messages: List[Dict[str, str]]) -> List[str]:
        """Identify repetitive patterns that could be compressed"""
        patterns = []
        
        # Look for repeated phrases
        phrases = []
        for msg in messages:
            content = msg.get('content', '')
            # Extract sentences
            sentences = [s.strip() for s in content.split('.') if len(s.strip()) > 10]
            phrases.extend(sentences)
        
        # Find repeated phrases
        phrase_counts = {}
        for phrase in phrases:
            if len(phrase) > 20:  # Only consider substantial phrases
                phrase_counts[phrase] = phrase_counts.get(phrase, 0) + 1
        
        for phrase, count in phrase_counts.items():
            if count >= 3:  # Repeated 3 or more times
                patterns.append(f"Repeated {count}x: {phrase[:100]}...")
        
        return patterns