"""
Memory Integration Module

Integrates the enhanced memory system with the existing autonomous agent architecture,
providing seamless memory management and context optimization.
"""

import logging
import asyncio
from typing import Dict, List, Any, Optional
from datetime import datetime

from .enhanced_memory import EnhancedMemorySystem, MemoryPriority, MemoryBlock
from .memory_system import MemorySystem
from .context_manager import ContextManager, ContextElement, ContextPriority


class MemoryIntegrator:
    """Integrates enhanced memory with existing systems"""
    
    def __init__(self, config):
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Initialize memory systems
        if hasattr(config, '__dict__'):
            # If it's a Config object, convert to dict for enhanced memory
            config_dict = config.__dict__ if hasattr(config, '__dict__') else config
            self.enhanced_memory = EnhancedMemorySystem(config_dict)
            self.legacy_memory = MemorySystem(config)  # Legacy expects Config object
            model_name = getattr(config.llm, 'default_provider', 'glm-4.5') if hasattr(config, 'llm') else 'glm-4.5'
            self.context_manager = ContextManager(model_name)
        else:
            # It's already a dict
            self.enhanced_memory = EnhancedMemorySystem(config)
            self.legacy_memory = MemorySystem(config)  # This might fail, but we'll handle it
            self.context_manager = ContextManager(config.get('model_name', 'glm-4.5'))
        
        # Memory consolidation task
        self.consolidation_task = None
        
        self.logger.info("Memory integrator initialized")
    
    async def start_background_consolidation(self):
        """Start background memory consolidation"""
        if self.consolidation_task is None:
            self.consolidation_task = asyncio.create_task(self._consolidation_loop())
            self.logger.info("Background memory consolidation started")
    
    async def stop_background_consolidation(self):
        """Stop background memory consolidation"""
        if self.consolidation_task:
            self.consolidation_task.cancel()
            try:
                await self.consolidation_task
            except asyncio.CancelledError:
                pass
            self.consolidation_task = None
            self.logger.info("Background memory consolidation stopped")
    
    async def _consolidation_loop(self):
        """Background consolidation loop"""
        while True:
            try:
                await asyncio.sleep(1800)  # Check every 30 minutes
                await self.enhanced_memory.consolidate_if_needed()
            except asyncio.CancelledError:
                break
            except Exception as e:
                self.logger.error(f"Error in consolidation loop: {e}")
                await asyncio.sleep(300)  # Wait 5 minutes before retrying
    
    def store_experience(self, experience: Dict[str, Any]) -> bool:
        """Store experience in both memory systems"""
        try:
            # Validate experience data
            if experience is None:
                self.logger.warning("Cannot store None experience")
                return False
                
            if not isinstance(experience, dict):
                self.logger.warning(f"Experience must be a dictionary, got {type(experience)}")
                return False
                
            # Determine priority based on experience content
            priority = self._determine_priority(experience)
            
            # Store in enhanced memory
            enhanced_success = self.enhanced_memory.store_experience(experience, priority)
            
            # Store in legacy memory for compatibility
            legacy_success = self.legacy_memory.save_experience(experience)
            
            # Update memory blocks based on experience
            self._update_memory_blocks(experience)
            
            return enhanced_success and legacy_success
            
        except Exception as e:
            self.logger.error(f"Failed to store experience: {e}")
            return False
    
    def _determine_priority(self, experience: Dict[str, Any]) -> MemoryPriority:
        """Determine memory priority for experience"""
        # Critical: awakening, goal setting, identity changes
        if experience.get('type') in ['awakening', 'goal_setting', 'identity_update']:
            return MemoryPriority.CRITICAL
        
        # High: errors, successful complex actions, learning events
        if (experience.get('execution_result', {}).get('status') == 'error' or
            experience.get('type') == 'learning' or
            experience.get('action_plan', {}).get('complexity') == 'high'):
            return MemoryPriority.HIGH
        
        # Medium: successful actions, decisions
        if (experience.get('execution_result', {}).get('status') == 'success' or
            'decision' in experience.get('type', '')):
            return MemoryPriority.MEDIUM
        
        # Low: routine actions, observations
        return MemoryPriority.LOW
    
    def _update_memory_blocks(self, experience: Dict[str, Any]):
        """Update relevant memory blocks based on experience"""
        try:
            # Update recent decisions
            if 'action_plan' in experience:
                decision_summary = self._create_decision_summary(experience)
                current_decisions = self.enhanced_memory.memory_blocks['recent_decisions'].content
                
                # Add new decision, keep recent ones
                decisions = current_decisions.split('\n') if current_decisions else []
                decisions.append(f"[{datetime.now().strftime('%H:%M')}] {decision_summary}")
                
                # Keep only last 10 decisions
                if len(decisions) > 10:
                    decisions = decisions[-10:]
                
                self.enhanced_memory.update_memory_block(
                    'recent_decisions', 
                    '\n'.join(decisions)
                )
            
            # Update user context if interaction
            if experience.get('type') == 'user_interaction':
                self._update_user_context(experience)
            
            # Update goals if goal-related
            if 'goal' in experience.get('type', ''):
                self._update_goals_context(experience)
                
        except Exception as e:
            self.logger.error(f"Failed to update memory blocks: {e}")
    
    def _create_decision_summary(self, experience: Dict[str, Any]) -> str:
        """Create a summary of a decision"""
        action_plan = experience.get('action_plan', {})
        result = experience.get('execution_result', {})
        
        action_type = action_plan.get('type', 'unknown')
        tool = action_plan.get('tool', '')
        status = result.get('status', 'unknown')
        
        if tool:
            return f"{action_type}({tool}) → {status}"
        else:
            return f"{action_type} → {status}"
    
    def _update_user_context(self, experience: Dict[str, Any]):
        """Update user context memory block"""
        # Extract user information from interaction
        user_info = experience.get('user_info', {})
        if user_info:
            current_context = self.enhanced_memory.memory_blocks['user_context'].content
            
            # Simple update - in production, this would be more sophisticated
            updated_context = f"Last interaction: {datetime.now().isoformat()}\n"
            if current_context:
                updated_context += current_context
            
            self.enhanced_memory.update_memory_block('user_context', updated_context)
    
    def _update_goals_context(self, experience: Dict[str, Any]):
        """Update goals context memory block"""
        if 'goal' in experience:
            goal_info = experience['goal']
            current_goals = self.enhanced_memory.memory_blocks['current_goals'].content
            
            # Add or update goal
            goals_text = f"Updated: {datetime.now().strftime('%H:%M')}\n"
            goals_text += f"Goal: {goal_info}\n"
            if current_goals:
                goals_text += current_goals
            
            self.enhanced_memory.update_memory_block('current_goals', goals_text)
    
    def get_optimized_context(self, query: str, max_tokens: int = 8000) -> str:
        """Get optimized context for a query"""
        try:
            # Get context from enhanced memory system
            enhanced_context = self.enhanced_memory.get_relevant_context(query, max_tokens)
            
            # If enhanced context is sufficient, return it
            estimated_tokens = len(enhanced_context) // 4
            if estimated_tokens <= max_tokens:
                return enhanced_context
            
            # Otherwise, use context manager for compression
            context_elements = self._parse_context_to_elements(enhanced_context)
            compressed_elements = self.context_manager.compress_context_elements(
                context_elements, max_tokens
            )
            
            return '\n'.join(element.content for element in compressed_elements)
            
        except Exception as e:
            self.logger.error(f"Failed to get optimized context: {e}")
            # Fallback to legacy memory
            return self.legacy_memory.get_compressed_memory_context(max_tokens)
    
    def _parse_context_to_elements(self, context: str) -> List[ContextElement]:
        """Parse context string into context elements"""
        elements = []
        sections = context.split('\n\n##')
        
        for i, section in enumerate(sections):
            if i == 0:
                section_title = section.split('\n')[0].replace('#', '').strip()
                section_content = '\n'.join(section.split('\n')[1:])
            else:
                section = '##' + section
                section_title = section.split('\n')[0].replace('#', '').strip()
                section_content = '\n'.join(section.split('\n')[1:])
            
            # Determine priority based on section
            if 'core' in section_title.lower() or 'identity' in section_title.lower():
                priority = ContextPriority.CRITICAL
            elif 'goals' in section_title.lower() or 'recent' in section_title.lower():
                priority = ContextPriority.HIGH
            elif 'relevant' in section_title.lower():
                priority = ContextPriority.MEDIUM
            else:
                priority = ContextPriority.LOW
            
            elements.append(ContextElement(
                content=section_content,
                priority=priority,
                category=section_title.lower().replace(' ', '_'),
                timestamp=datetime.now().timestamp()
            ))
        
        return elements
    
    def initialize_core_identity(self, identity_content: str):
        """Initialize core identity memory block"""
        self.enhanced_memory.memory_blocks['core_identity'].update(identity_content, force=True)
        self.logger.info("Core identity initialized")
    
    def set_current_goals(self, goals: List[str]):
        """Set current goals in memory"""
        goals_content = "Current Goals:\n" + '\n'.join(f"- {goal}" for goal in goals)
        self.enhanced_memory.update_memory_block('current_goals', goals_content)
        self.logger.info(f"Updated current goals: {len(goals)} goals set")
    
    def get_memory_statistics(self) -> Dict[str, Any]:
        """Get comprehensive memory statistics"""
        enhanced_stats = self.enhanced_memory.get_memory_statistics()
        legacy_stats = self.legacy_memory.get_memory_statistics()
        
        return {
            'enhanced_memory': enhanced_stats,
            'legacy_memory': legacy_stats,
            'integration_status': {
                'consolidation_running': self.consolidation_task is not None,
                'memory_blocks_count': len(self.enhanced_memory.memory_blocks),
                'total_experiences': enhanced_stats.get('episodic_chunks', 0) + 
                                   enhanced_stats.get('working_memory_size', 0)
            }
        }
    
    async def cleanup_old_memories(self, days_to_keep: int = 30):
        """Clean up old memories from both systems"""
        try:
            # Clean enhanced memory
            self.enhanced_memory.cleanup_old_memories(days_to_keep)
            
            # Clean legacy memory
            self.legacy_memory.cleanup()
            
            self.logger.info(f"Memory cleanup completed (kept {days_to_keep} days)")
            
        except Exception as e:
            self.logger.error(f"Memory cleanup failed: {e}")
    
    def export_memory_state(self) -> Dict[str, Any]:
        """Export current memory state for backup/analysis"""
        return {
            'timestamp': datetime.now().isoformat(),
            'memory_blocks': {
                label: block.to_dict() 
                for label, block in self.enhanced_memory.memory_blocks.items()
            },
            'statistics': self.get_memory_statistics(),
            'working_memory_size': len(self.enhanced_memory.working_memory),
            'episodic_chunks_count': len(self.enhanced_memory.episodic_chunks)
        }