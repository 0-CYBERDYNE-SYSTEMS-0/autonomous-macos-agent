"""
Enhanced Memory System for Autonomous Agent

Implements hierarchical memory architecture with memory blocks, semantic retrieval,
and background consolidation to prevent context failures in long-running agents.
"""

import json
import logging
import asyncio
import sqlite3
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from pathlib import Path
from dataclasses import dataclass, asdict
from enum import Enum
import hashlib
import time

# Try to import sentence transformers for semantic search
try:
    from sentence_transformers import SentenceTransformer
    SEMANTIC_SEARCH_AVAILABLE = True
except ImportError:
    SEMANTIC_SEARCH_AVAILABLE = False
    logging.warning("sentence-transformers not available. Semantic search disabled.")

class MemoryTier(Enum):
    """Memory hierarchy tiers"""
    WORKING = 1      # Immediate context (8K tokens)
    EPISODIC = 2     # Compressed experiences (1K chunks)
    SEMANTIC = 3     # Long-term knowledge (graph structure)

class MemoryPriority(Enum):
    """Memory importance levels"""
    CRITICAL = 1     # Core identity, active goals
    HIGH = 2         # Recent decisions, key learnings
    MEDIUM = 3       # Patterns, associations
    LOW = 4          # Historical context

@dataclass
class MemoryChunk:
    """A unit of memory with metadata"""
    content: str
    priority: MemoryPriority
    tier: MemoryTier
    timestamp: datetime
    access_count: int = 0
    last_accessed: Optional[datetime] = None
    tags: List[str] = None
    embedding: Optional[np.ndarray] = None
    
    def __post_init__(self):
        if self.tags is None:
            self.tags = []
        if self.last_accessed is None:
            self.last_accessed = self.timestamp

class MemoryBlock:
    """Persistent memory block with automatic compression"""
    
    def __init__(self, label: str, max_tokens: int, read_only: bool = False):
        self.label = label
        self.max_tokens = max_tokens
        self.read_only = read_only
        self.content = ""
        self.last_updated = datetime.now()
        self.version = 1
        self.compression_ratio = 1.0
        
    def update(self, new_content: str, force: bool = False) -> bool:
        """Update block content with automatic compression"""
        if self.read_only and not force:
            return False
            
        # Estimate tokens (rough approximation)
        estimated_tokens = len(new_content) // 4
        
        if estimated_tokens <= self.max_tokens:
            self.content = new_content
        else:
            # Compress content to fit
            self.content = self._compress_content(new_content)
            self.compression_ratio = len(self.content) / len(new_content)
            
        self.last_updated = datetime.now()
        self.version += 1
        return True
    
    def _compress_content(self, content: str) -> str:
        """Simple compression: keep key information, summarize rest"""
        target_chars = self.max_tokens * 4  # Rough token-to-char ratio
        
        if len(content) <= target_chars:
            return content
            
        # Keep first and last portions, compress middle
        keep_start = target_chars // 3
        keep_end = target_chars // 3
        
        if keep_start + keep_end >= len(content):
            return content[:target_chars]
            
        compressed = (
            content[:keep_start] + 
            f"\n[COMPRESSED: {len(content) - target_chars} chars removed]\n" +
            content[-keep_end:]
        )
        
        return compressed
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization"""
        return {
            'label': self.label,
            'content': self.content,
            'max_tokens': self.max_tokens,
            'read_only': self.read_only,
            'last_updated': self.last_updated.isoformat(),
            'version': self.version,
            'compression_ratio': self.compression_ratio
        }

class SemanticRetrieval:
    """Semantic search and retrieval system"""
    
    def __init__(self):
        self.encoder = None
        self.embeddings = []
        self.chunks = []
        self.enabled = SEMANTIC_SEARCH_AVAILABLE
        
        if self.enabled:
            try:
                self.encoder = SentenceTransformer('all-MiniLM-L6-v2')
                logging.info("Semantic retrieval system initialized")
            except Exception as e:
                logging.warning(f"Failed to initialize semantic retrieval: {e}")
                self.enabled = False
    
    def add_chunk(self, chunk: MemoryChunk):
        """Add memory chunk with embedding"""
        if not self.enabled:
            return
            
        try:
            embedding = self.encoder.encode([chunk.content])[0]
            chunk.embedding = embedding
            self.embeddings.append(embedding)
            self.chunks.append(chunk)
        except Exception as e:
            logging.error(f"Failed to add chunk to semantic retrieval: {e}")
    
    def retrieve_similar(self, query: str, k: int = 5, 
                        min_similarity: float = 0.3) -> List[MemoryChunk]:
        """Retrieve semantically similar chunks"""
        if not self.enabled or not self.chunks:
            return []
            
        try:
            query_embedding = self.encoder.encode([query])[0]
            
            # Calculate cosine similarities
            similarities = []
            for i, chunk_embedding in enumerate(self.embeddings):
                similarity = np.dot(query_embedding, chunk_embedding) / (
                    np.linalg.norm(query_embedding) * np.linalg.norm(chunk_embedding)
                )
                if similarity >= min_similarity:
                    similarities.append((similarity, i))
            
            # Sort by similarity and return top k
            similarities.sort(reverse=True)
            results = []
            
            for similarity, idx in similarities[:k]:
                chunk = self.chunks[idx]
                chunk.access_count += 1
                chunk.last_accessed = datetime.now()
                results.append(chunk)
                
            return results
            
        except Exception as e:
            logging.error(f"Failed to retrieve similar chunks: {e}")
            return []

class MemoryConsolidator:
    """Background memory consolidation and optimization"""
    
    def __init__(self, consolidation_interval: int = 3600):
        self.consolidation_interval = consolidation_interval
        self.last_consolidation = time.time()
        self.logger = logging.getLogger(__name__)
    
    async def should_consolidate(self) -> bool:
        """Check if consolidation is needed"""
        return time.time() - self.last_consolidation > self.consolidation_interval
    
    async def consolidate_memories(self, memory_system: 'EnhancedMemorySystem'):
        """Perform memory consolidation"""
        try:
            self.logger.info("Starting memory consolidation")
            
            # 1. Compress old episodic memories
            await self._compress_old_episodes(memory_system)
            
            # 2. Extract patterns from recent experiences
            await self._extract_patterns(memory_system)
            
            # 3. Prune weak associations
            await self._prune_weak_associations(memory_system)
            
            # 4. Update memory block summaries
            await self._update_block_summaries(memory_system)
            
            self.last_consolidation = time.time()
            self.logger.info("Memory consolidation completed")
            
        except Exception as e:
            self.logger.error(f"Memory consolidation failed: {e}")
    
    async def _compress_old_episodes(self, memory_system):
        """Compress old episodic memories"""
        cutoff = datetime.now() - timedelta(hours=24)
        
        # Find old, rarely accessed memories
        old_chunks = [
            chunk for chunk in memory_system.episodic_chunks
            if chunk.timestamp < cutoff and chunk.access_count < 2
        ]
        
        # Compress them
        for chunk in old_chunks:
            if len(chunk.content) > 500:  # Only compress large chunks
                chunk.content = chunk.content[:200] + "...[compressed]"
                chunk.priority = MemoryPriority.LOW
    
    async def _extract_patterns(self, memory_system):
        """Extract patterns from recent experiences"""
        recent_cutoff = datetime.now() - timedelta(hours=6)
        recent_chunks = [
            chunk for chunk in memory_system.episodic_chunks
            if chunk.timestamp > recent_cutoff
        ]
        
        # Simple pattern extraction (can be enhanced with ML)
        patterns = {}
        for chunk in recent_chunks:
            for tag in chunk.tags:
                patterns[tag] = patterns.get(tag, 0) + 1
        
        # Store significant patterns
        significant_patterns = {
            tag: count for tag, count in patterns.items() 
            if count >= 3
        }
        
        if significant_patterns:
            pattern_content = f"Recent patterns: {json.dumps(significant_patterns)}"
            memory_system.memory_blocks['learned_patterns'].update(pattern_content)
    
    async def _prune_weak_associations(self, memory_system):
        """Remove weak or unused associations"""
        # Remove chunks that haven't been accessed in a while
        cutoff = datetime.now() - timedelta(days=7)
        
        memory_system.episodic_chunks = [
            chunk for chunk in memory_system.episodic_chunks
            if chunk.last_accessed > cutoff or chunk.priority in [MemoryPriority.CRITICAL, MemoryPriority.HIGH]
        ]
    
    async def _update_block_summaries(self, memory_system):
        """Update memory block summaries"""
        # Update system state block with current memory statistics
        stats = {
            'episodic_chunks': len(memory_system.episodic_chunks),
            'working_memory_size': len(memory_system.working_memory),
            'last_consolidation': datetime.now().isoformat(),
            'memory_blocks': list(memory_system.memory_blocks.keys())
        }
        
        memory_system.memory_blocks['system_state'].update(
            f"Memory Statistics: {json.dumps(stats, indent=2)}"
        )

class EnhancedMemorySystem:
    """Enhanced memory system with hierarchical architecture"""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.logger = logging.getLogger(__name__)
        
        # Initialize data directory
        self.data_dir = Path("data/enhanced_memory")
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        # Memory components
        self.working_memory = []  # Recent context
        self.episodic_chunks = []  # Compressed experiences
        self.semantic_retrieval = SemanticRetrieval()
        self.consolidator = MemoryConsolidator()
        
        # Memory blocks for persistent context
        self.memory_blocks = self._initialize_memory_blocks()
        
        # Database for persistence
        self.db_path = self.data_dir / "enhanced_memory.db"
        self._initialize_database()
        
        # Load existing memories
        self._load_from_database()
        
        self.logger.info("Enhanced memory system initialized")
    
    def _initialize_memory_blocks(self) -> Dict[str, MemoryBlock]:
        """Initialize core memory blocks"""
        return {
            'core_identity': MemoryBlock('core_identity', 2048, read_only=True),
            'current_goals': MemoryBlock('current_goals', 1024),
            'user_context': MemoryBlock('user_context', 2048),
            'learned_patterns': MemoryBlock('learned_patterns', 3072),
            'system_state': MemoryBlock('system_state', 1024),
            'recent_decisions': MemoryBlock('recent_decisions', 2048)
        }
    
    def _initialize_database(self):
        """Initialize SQLite database for persistence"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute('''
                    CREATE TABLE IF NOT EXISTS memory_blocks (
                        label TEXT PRIMARY KEY,
                        content TEXT NOT NULL,
                        max_tokens INTEGER NOT NULL,
                        read_only BOOLEAN NOT NULL,
                        last_updated TEXT NOT NULL,
                        version INTEGER NOT NULL,
                        compression_ratio REAL NOT NULL
                    )
                ''')
                
                conn.execute('''
                    CREATE TABLE IF NOT EXISTS memory_chunks (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        content TEXT NOT NULL,
                        priority INTEGER NOT NULL,
                        tier INTEGER NOT NULL,
                        timestamp TEXT NOT NULL,
                        access_count INTEGER DEFAULT 0,
                        last_accessed TEXT NOT NULL,
                        tags TEXT NOT NULL,
                        hash TEXT UNIQUE NOT NULL
                    )
                ''')
                
                conn.execute('''
                    CREATE INDEX IF NOT EXISTS idx_chunks_timestamp 
                    ON memory_chunks(timestamp)
                ''')
                
                conn.execute('''
                    CREATE INDEX IF NOT EXISTS idx_chunks_priority 
                    ON memory_chunks(priority)
                ''')
                
        except Exception as e:
            self.logger.error(f"Failed to initialize database: {e}")
            raise
    
    def _load_from_database(self):
        """Load existing memories from database"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                # Load memory blocks
                cursor = conn.execute('SELECT * FROM memory_blocks')
                for row in cursor:
                    label, content, max_tokens, read_only, last_updated, version, compression_ratio = row
                    
                    if label in self.memory_blocks:
                        block = self.memory_blocks[label]
                        block.content = content
                        block.last_updated = datetime.fromisoformat(last_updated)
                        block.version = version
                        block.compression_ratio = compression_ratio
                
                # Load memory chunks
                cursor = conn.execute('SELECT * FROM memory_chunks ORDER BY timestamp DESC LIMIT 1000')
                for row in cursor:
                    chunk_id, content, priority, tier, timestamp, access_count, last_accessed, tags_json, chunk_hash = row
                    
                    chunk = MemoryChunk(
                        content=content,
                        priority=MemoryPriority(priority),
                        tier=MemoryTier(tier),
                        timestamp=datetime.fromisoformat(timestamp),
                        access_count=access_count,
                        last_accessed=datetime.fromisoformat(last_accessed),
                        tags=json.loads(tags_json)
                    )
                    
                    self.episodic_chunks.append(chunk)
                    self.semantic_retrieval.add_chunk(chunk)
                
                self.logger.info(f"Loaded {len(self.episodic_chunks)} memory chunks from database")
                
        except Exception as e:
            self.logger.error(f"Failed to load from database: {e}")
    
    def store_experience(self, experience: Dict[str, Any], 
                        priority: MemoryPriority = MemoryPriority.MEDIUM) -> bool:
        """Store new experience in memory hierarchy"""
        try:
            # Create memory chunk
            content = json.dumps(experience, indent=2)
            tags = self._extract_tags(experience)
            
            chunk = MemoryChunk(
                content=content,
                priority=priority,
                tier=MemoryTier.EPISODIC,
                timestamp=datetime.now(),
                tags=tags
            )
            
            # Add to working memory first
            self.working_memory.append(chunk)
            
            # Limit working memory size
            if len(self.working_memory) > 50:
                # Move oldest to episodic
                old_chunk = self.working_memory.pop(0)
                self.episodic_chunks.append(old_chunk)
                self.semantic_retrieval.add_chunk(old_chunk)
            
            # Persist to database
            self._persist_chunk(chunk)
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to store experience: {e}")
            return False
    
    def _extract_tags(self, experience: Dict[str, Any]) -> List[str]:
        """Extract tags from experience"""
        tags = []
        
        if 'type' in experience:
            tags.append(experience['type'])
        
        if 'action_plan' in experience:
            action = experience['action_plan']
            if 'tool' in action:
                tags.append(f"tool_{action['tool']}")
            if 'type' in action:
                tags.append(f"action_{action['type']}")
        
        if 'execution_result' in experience:
            result = experience['execution_result']
            if 'status' in result:
                tags.append(f"status_{result['status']}")
        
        return tags
    
    def _persist_chunk(self, chunk: MemoryChunk):
        """Persist memory chunk to database"""
        try:
            chunk_hash = hashlib.md5(chunk.content.encode()).hexdigest()
            
            with sqlite3.connect(self.db_path) as conn:
                conn.execute('''
                    INSERT OR REPLACE INTO memory_chunks
                    (content, priority, tier, timestamp, access_count, last_accessed, tags, hash)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    chunk.content,
                    chunk.priority.value,
                    chunk.tier.value,
                    chunk.timestamp.isoformat(),
                    chunk.access_count,
                    chunk.last_accessed.isoformat(),
                    json.dumps(chunk.tags),
                    chunk_hash
                ))
                
        except Exception as e:
            self.logger.error(f"Failed to persist chunk: {e}")
    
    def update_memory_block(self, label: str, content: str) -> bool:
        """Update a memory block"""
        if label not in self.memory_blocks:
            return False
        
        success = self.memory_blocks[label].update(content)
        
        if success:
            # Persist to database
            self._persist_memory_block(self.memory_blocks[label])
        
        return success
    
    def _persist_memory_block(self, block: MemoryBlock):
        """Persist memory block to database"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute('''
                    INSERT OR REPLACE INTO memory_blocks
                    (label, content, max_tokens, read_only, last_updated, version, compression_ratio)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    block.label,
                    block.content,
                    block.max_tokens,
                    block.read_only,
                    block.last_updated.isoformat(),
                    block.version,
                    block.compression_ratio
                ))
                
        except Exception as e:
            self.logger.error(f"Failed to persist memory block: {e}")
    
    def get_relevant_context(self, query: str, max_tokens: int = 4000) -> str:
        """Get relevant context for a query within token budget"""
        context_parts = []
        used_tokens = 0
        
        # 1. Always include critical memory blocks (40% of budget)
        critical_budget = int(max_tokens * 0.4)
        critical_context = self._get_critical_context(critical_budget)
        if critical_context:
            context_parts.append("## Core Context\n" + critical_context)
            used_tokens += len(critical_context) // 4  # Rough token estimation
        
        # 2. Get semantically relevant memories (40% of budget)
        remaining_budget = max_tokens - used_tokens
        semantic_budget = min(int(max_tokens * 0.4), remaining_budget)
        
        if semantic_budget > 0:
            relevant_chunks = self.semantic_retrieval.retrieve_similar(query, k=10)
            semantic_context = self._format_chunks(relevant_chunks, semantic_budget)
            if semantic_context:
                context_parts.append("## Relevant Memories\n" + semantic_context)
                used_tokens += len(semantic_context) // 4
        
        # 3. Add recent working memory (20% of budget)
        remaining_budget = max_tokens - used_tokens
        working_budget = min(int(max_tokens * 0.2), remaining_budget)
        
        if working_budget > 0 and self.working_memory:
            recent_context = self._format_chunks(self.working_memory[-5:], working_budget)
            if recent_context:
                context_parts.append("## Recent Context\n" + recent_context)
        
        return "\n\n".join(context_parts)
    
    def _get_critical_context(self, max_tokens: int) -> str:
        """Get critical memory blocks content"""
        critical_blocks = ['core_identity', 'current_goals', 'user_context']
        context_parts = []
        used_tokens = 0
        
        for label in critical_blocks:
            if label in self.memory_blocks:
                block = self.memory_blocks[label]
                block_tokens = len(block.content) // 4
                
                if used_tokens + block_tokens <= max_tokens:
                    context_parts.append(f"### {label.replace('_', ' ').title()}\n{block.content}")
                    used_tokens += block_tokens
                else:
                    # Compress to fit
                    remaining = max_tokens - used_tokens
                    if remaining > 100:  # Minimum useful size
                        compressed = block.content[:remaining * 4]
                        context_parts.append(f"### {label.replace('_', ' ').title()}\n{compressed}...")
                    break
        
        return "\n\n".join(context_parts)
    
    def _format_chunks(self, chunks: List[MemoryChunk], max_tokens: int) -> str:
        """Format memory chunks within token budget"""
        if not chunks:
            return ""
        
        formatted_parts = []
        used_tokens = 0
        
        for chunk in chunks:
            chunk_summary = self._create_chunk_summary(chunk)
            chunk_tokens = len(chunk_summary) // 4
            
            if used_tokens + chunk_tokens <= max_tokens:
                formatted_parts.append(chunk_summary)
                used_tokens += chunk_tokens
            else:
                break
        
        return "\n".join(formatted_parts)
    
    def _create_chunk_summary(self, chunk: MemoryChunk) -> str:
        """Create a summary of a memory chunk"""
        try:
            # Try to parse as JSON first
            data = json.loads(chunk.content)
            
            # Extract key information
            summary_parts = []
            
            if 'type' in data:
                summary_parts.append(f"[{data['type']}]")
            
            if 'timestamp' in data:
                try:
                    dt = datetime.fromisoformat(data['timestamp'].replace('Z', '+00:00'))
                    summary_parts.append(dt.strftime("%H:%M"))
                except:
                    pass
            
            # Add action information
            if 'action_plan' in data:
                action = data['action_plan']
                if 'type' in action:
                    summary_parts.append(f"Action: {action['type']}")
            
            # Add result
            if 'execution_result' in data:
                result = data['execution_result']
                if 'status' in result:
                    summary_parts.append(f"→ {result['status']}")
            
            summary = " ".join(summary_parts)
            
            # Add tags if available
            if chunk.tags:
                summary += f" Tags: {', '.join(chunk.tags[:3])}"  # Limit tags
            
            return summary
            
        except json.JSONDecodeError:
            # If not JSON, return truncated content
            return chunk.content[:200] + ("..." if len(chunk.content) > 200 else "")
    
    async def consolidate_if_needed(self):
        """Run consolidation if needed"""
        if await self.consolidator.should_consolidate():
            await self.consolidator.consolidate_memories(self)
    
    def get_memory_statistics(self) -> Dict[str, Any]:
        """Get memory system statistics"""
        return {
            'working_memory_size': len(self.working_memory),
            'episodic_chunks': len(self.episodic_chunks),
            'memory_blocks': {
                label: {
                    'size_chars': len(block.content),
                    'estimated_tokens': len(block.content) // 4,
                    'last_updated': block.last_updated.isoformat(),
                    'version': block.version,
                    'compression_ratio': block.compression_ratio
                }
                for label, block in self.memory_blocks.items()
            },
            'semantic_search_enabled': self.semantic_retrieval.enabled,
            'total_chunks_indexed': len(self.semantic_retrieval.chunks)
        }
    
    def cleanup_old_memories(self, days_to_keep: int = 30):
        """Clean up old memories"""
        cutoff = datetime.now() - timedelta(days=days_to_keep)
        
        # Remove old episodic chunks
        self.episodic_chunks = [
            chunk for chunk in self.episodic_chunks
            if chunk.timestamp > cutoff or chunk.priority == MemoryPriority.CRITICAL
        ]
        
        # Clean up database
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute('''
                    DELETE FROM memory_chunks 
                    WHERE timestamp < ? AND priority != ?
                ''', (cutoff.isoformat(), MemoryPriority.CRITICAL.value))
                
                conn.execute('VACUUM')
                
        except Exception as e:
            self.logger.error(f"Failed to cleanup old memories: {e}")