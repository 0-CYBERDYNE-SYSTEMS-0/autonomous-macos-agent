import json
import logging
import sqlite3
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from pathlib import Path
import hashlib
from ..config.models import Config

class MemorySystem:
    """
    Manages persistent memory, learning, and experience storage for the autonomous agent.
    This system allows the agent to learn from its experiences and maintain continuity across sessions.
    """
    
    def __init__(self, config: Config):
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Create data directory
        self.data_dir = Path("data")
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        # Database files
        self.memory_db = self.data_dir / "memory.db"
        self.experiences_db = self.data_dir / "experiences.db"
        
        # Initialize databases
        self._initialize_databases()
        
        # Memory settings
        self.max_experiences_per_session = 1000
        self.max_memory_age_days = 30
        self.experience_retention_days = 90
        
        # In-memory caches
        self.session_memory = {}
        self.recent_experiences = []
        self.learned_patterns = {}
        
        self.logger.info("Memory system initialized")
    
    def _initialize_databases(self):
        """Initialize SQLite databases for persistent storage"""
        try:
            # Experiences database
            with sqlite3.connect(self.experiences_db) as conn:
                conn.execute('''
                    CREATE TABLE IF NOT EXISTS experiences (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        timestamp TEXT NOT NULL,
                        type TEXT NOT NULL,
                        content TEXT NOT NULL,
                        hash TEXT UNIQUE NOT NULL,
                        importance INTEGER DEFAULT 1,
                        tags TEXT,
                        created_at TEXT NOT NULL
                    )
                ''')
                
                conn.execute('''
                    CREATE INDEX IF NOT EXISTS idx_experiences_timestamp 
                    ON experiences(timestamp)
                ''')
                
                conn.execute('''
                    CREATE INDEX IF NOT EXISTS idx_experiences_type 
                    ON experiences(type)
                ''')
                
                conn.execute('''
                    CREATE INDEX IF NOT EXISTS idx_experiences_importance 
                    ON experiences(importance)
                ''')
            
            # Memory database for learned patterns
            with sqlite3.connect(self.memory_db) as conn:
                conn.execute('''
                    CREATE TABLE IF NOT EXISTS learned_patterns (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        pattern_type TEXT NOT NULL,
                        pattern_data TEXT NOT NULL,
                        confidence REAL NOT NULL,
                        usage_count INTEGER DEFAULT 0,
                        success_rate REAL DEFAULT 0.0,
                        last_updated TEXT NOT NULL,
                        created_at TEXT NOT NULL
                    )
                ''')
                
                conn.execute('''
                    CREATE TABLE IF NOT EXISTS memory_associations (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        from_concept TEXT NOT NULL,
                        to_concept TEXT NOT NULL,
                        association_strength REAL NOT NULL,
                        created_at TEXT NOT NULL
                    )
                ''')
                
                conn.execute('''
                    CREATE TABLE IF NOT EXISTS session_summaries (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        session_id TEXT NOT NULL,
                        start_time TEXT NOT NULL,
                        end_time TEXT,
                        summary TEXT NOT NULL,
                        key_learnings TEXT,
                        performance_metrics TEXT,
                        created_at TEXT NOT NULL
                    )
                ''')
            
            self.logger.info("Memory databases initialized")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize databases: {e}")
            raise
    
    def save_experience(self, experience: Dict[str, Any]) -> bool:
        """Save an experience to persistent memory"""
        try:
            # Create experience hash for deduplication
            experience_hash = self._create_experience_hash(experience)
            
            # Add metadata
            experience['created_at'] = datetime.now().isoformat()
            
            # Determine importance
            importance = self._calculate_experience_importance(experience)
            
            # Extract tags
            tags = self._extract_tags(experience)
            
            # Save to database
            with sqlite3.connect(self.experiences_db) as conn:
                conn.execute('''
                    INSERT OR REPLACE INTO experiences 
                    (timestamp, type, content, hash, importance, tags, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    experience.get('timestamp', datetime.now().isoformat()),
                    experience.get('type', 'unknown'),
                    json.dumps(experience),
                    experience_hash,
                    importance,
                    json.dumps(tags),
                    experience['created_at']
                ))
            
            # Add to session memory
            self.recent_experiences.append(experience)
            
            # Limit session memory size
            if len(self.recent_experiences) > self.max_experiences_per_session:
                self.recent_experiences = self.recent_experiences[-self.max_experiences_per_session:]
            
            self.logger.debug(f"Saved experience: {experience.get('type', 'unknown')}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to save experience: {e}")
            return False
    
    def get_recent_experiences(self, limit: int = 10, experience_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get recent experiences from memory"""
        try:
            query = '''
                SELECT content FROM experiences 
                WHERE created_at >= datetime('now', '-1 day')
            '''
            params = []
            
            if experience_type:
                query += ' AND type = ?'
                params.append(experience_type)
            
            query += ' ORDER BY timestamp DESC LIMIT ?'
            params.append(limit)
            
            with sqlite3.connect(self.experiences_db) as conn:
                cursor = conn.execute(query, params)
                experiences = []
                
                for row in cursor:
                    try:
                        experience = json.loads(row[0])
                        experiences.append(experience)
                    except json.JSONDecodeError:
                        continue
                
                return experiences
                
        except Exception as e:
            self.logger.error(f"Failed to get recent experiences: {e}")
            return []
    
    def learn_from_experience(self, experience: Dict[str, Any]) -> Dict[str, Any]:
        """Extract learnings from an experience"""
        try:
            learnings = {}
            
            # Pattern recognition
            patterns = self._recognize_patterns(experience)
            if patterns:
                learnings['patterns'] = patterns
                self._update_learned_patterns(patterns)
            
            # Success/failure analysis
            success_analysis = self._analyze_success_failure(experience)
            if success_analysis:
                learnings['success_analysis'] = success_analysis
            
            # Behavioral insights
            behavioral_insights = self._extract_behavioral_insights(experience)
            if behavioral_insights:
                learnings['behavioral_insights'] = behavioral_insights
            
            # Update memory associations
            self._update_memory_associations(experience)
            
            return learnings
            
        except Exception as e:
            self.logger.error(f"Failed to learn from experience: {e}")
            return {}
    
    def _recognize_patterns(self, experience: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Recognize patterns in experiences"""
        patterns = []
        
        try:
            # Action-result patterns
            if 'action_plan' in experience and 'execution_result' in experience:
                action_type = experience['action_plan'].get('type', 'unknown')
                result_status = experience['execution_result'].get('status', 'unknown')
                
                pattern = {
                    'type': 'action_result',
                    'action': action_type,
                    'result': result_status,
                    'context': experience.get('situation', {})
                }
                patterns.append(pattern)
            
            # Temporal patterns
            if 'timestamp' in experience:
                time_pattern = self._analyze_temporal_pattern(experience['timestamp'])
                if time_pattern:
                    patterns.append(time_pattern)
            
            # Error patterns
            if experience.get('execution_result', {}).get('status') == 'error':
                error_pattern = self._analyze_error_pattern(experience)
                if error_pattern:
                    patterns.append(error_pattern)
            
            return patterns
            
        except Exception as e:
            self.logger.error(f"Failed to recognize patterns: {e}")
            return []
    
    def _analyze_temporal_pattern(self, timestamp: str) -> Optional[Dict[str, Any]]:
        """Analyze temporal patterns in experiences"""
        try:
            dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            
            return {
                'type': 'temporal',
                'hour': dt.hour,
                'day_of_week': dt.weekday(),
                'is_business_hours': 9 <= dt.hour <= 17,
                'is_weekend': dt.weekday() >= 5
            }
            
        except Exception:
            return None
    
    def _analyze_error_pattern(self, experience: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Analyze error patterns"""
        try:
            error_result = experience.get('execution_result', {})
            error_message = error_result.get('message', '')
            
            return {
                'type': 'error',
                'error_type': self._classify_error_type(error_message),
                'action_context': experience.get('action_plan', {}).get('type', 'unknown'),
                'error_message': error_message
            }
            
        except Exception:
            return None
    
    def _classify_error_type(self, error_message: str) -> str:
        """Classify error types"""
        error_message_lower = error_message.lower()
        
        if 'permission' in error_message_lower or 'access' in error_message_lower:
            return 'permission_error'
        elif 'network' in error_message_lower or 'connection' in error_message_lower:
            return 'network_error'
        elif 'timeout' in error_message_lower:
            return 'timeout_error'
        elif 'not found' in error_message_lower:
            return 'not_found_error'
        elif 'invalid' in error_message_lower:
            return 'validation_error'
        else:
            return 'unknown_error'
    
    def _analyze_success_failure(self, experience: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Analyze success and failure patterns"""
        try:
            result = experience.get('execution_result', {})
            status = result.get('status', 'unknown')
            
            if status == 'success':
                return {
                    'outcome': 'success',
                    'factors': self._extract_success_factors(experience),
                    'context': experience.get('situation', {})
                }
            elif status == 'error':
                return {
                    'outcome': 'failure',
                    'factors': self._extract_failure_factors(experience),
                    'context': experience.get('situation', {})
                }
            
            return None
            
        except Exception:
            return None
    
    def _extract_success_factors(self, experience: Dict[str, Any]) -> List[str]:
        """Extract factors that contributed to success"""
        factors = []
        
        action_plan = experience.get('action_plan', {})
        if action_plan.get('tool') == 'screenshot':
            factors.append('used_screenshot_tool')
        
        if 'reasoning' in experience:
            factors.append('had_reasoning')
        
        return factors
    
    def _extract_failure_factors(self, experience: Dict[str, Any]) -> List[str]:
        """Extract factors that contributed to failure"""
        factors = []
        
        error_result = experience.get('execution_result', {})
        error_message = error_result.get('message', '').lower()
        
        if 'permission' in error_message:
            factors.append('permission_denied')
        elif 'timeout' in error_message:
            factors.append('timeout')
        elif 'not found' in error_message:
            factors.append('resource_not_found')
        
        return factors
    
    def _extract_behavioral_insights(self, experience: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Extract insights about agent behavior"""
        try:
            insights = {}
            
            # Reasoning quality
            if 'reasoning' in experience:
                reasoning = experience['reasoning']
                insights['reasoning_quality'] = self._assess_reasoning_quality(reasoning)
            
            # Decision making
            if 'action_plan' in experience:
                action_plan = experience['action_plan']
                insights['decision_quality'] = self._assess_decision_quality(action_plan)
            
            # Learning effectiveness
            if 'learning' in experience:
                learning = experience['learning']
                insights['learning_effectiveness'] = self._assess_learning_effectiveness(learning)
            
            return insights if insights else None
            
        except Exception:
            return None
    
    def _assess_reasoning_quality(self, reasoning: Dict[str, Any]) -> str:
        """Assess the quality of reasoning"""
        if isinstance(reasoning, dict):
            if 'analysis' in reasoning and 'risks' in reasoning:
                return 'comprehensive'
            elif 'analysis' in reasoning:
                return 'basic'
        return 'minimal'
    
    def _assess_decision_quality(self, action_plan: Dict[str, Any]) -> str:
        """Assess the quality of decision making"""
        if 'reasoning' in action_plan and 'parameters' in action_plan:
            return 'well_reasoned'
        elif 'reasoning' in action_plan:
            return 'reasoned'
        return 'impulsive'
    
    def _assess_learning_effectiveness(self, learning: Dict[str, Any]) -> str:
        """Assess learning effectiveness"""
        if 'lessons_learned' in learning and 'future_implications' in learning:
            return 'comprehensive'
        elif 'lessons_learned' in learning:
            return 'basic'
        return 'minimal'
    
    def _update_learned_patterns(self, patterns: List[Dict[str, Any]]) -> None:
        """Update learned patterns in the database"""
        try:
            current_time = datetime.now().isoformat()
            
            with sqlite3.connect(self.memory_db) as conn:
                for pattern in patterns:
                    pattern_type = pattern.get('type', 'unknown')
                    pattern_data = json.dumps(pattern)
                    
                    # Check if pattern already exists
                    cursor = conn.execute('''
                        SELECT id, usage_count, success_rate FROM learned_patterns
                        WHERE pattern_type = ? AND pattern_data = ?
                    ''', (pattern_type, pattern_data))
                    
                    existing = cursor.fetchone()
                    
                    if existing:
                        # Update existing pattern
                        pattern_id, usage_count, success_rate = existing
                        new_usage_count = usage_count + 1
                        
                        # Update success rate based on pattern outcome
                        pattern_success = pattern.get('success', True)
                        new_success_rate = (success_rate * usage_count + (1 if pattern_success else 0)) / new_usage_count
                        
                        conn.execute('''
                            UPDATE learned_patterns
                            SET usage_count = ?, success_rate = ?, last_updated = ?
                            WHERE id = ?
                        ''', (new_usage_count, new_success_rate, current_time, pattern_id))
                    else:
                        # Insert new pattern
                        conn.execute('''
                            INSERT INTO learned_patterns
                            (pattern_type, pattern_data, confidence, usage_count, success_rate, last_updated, created_at)
                            VALUES (?, ?, ?, ?, ?, ?, ?)
                        ''', (pattern_type, pattern_data, 0.5, 1, 1.0, current_time, current_time))
                        
        except Exception as e:
            self.logger.error(f"Failed to update learned patterns: {e}")
    
    def _update_memory_associations(self, experience: Dict[str, Any]) -> None:
        """Update memory associations based on experience"""
        try:
            # Extract concepts from experience
            concepts = self._extract_concepts(experience)
            
            # Create associations between concepts
            current_time = datetime.now().isoformat()
            
            with sqlite3.connect(self.memory_db) as conn:
                for i, concept_a in enumerate(concepts):
                    for concept_b in concepts[i+1:]:
                        # Check if association exists
                        cursor = conn.execute('''
                            SELECT id FROM memory_associations
                            WHERE from_concept = ? AND to_concept = ?
                        ''', (concept_a, concept_b))
                        
                        if not cursor.fetchone():
                            # Create new association
                            conn.execute('''
                                INSERT INTO memory_associations
                                (from_concept, to_concept, association_strength, created_at)
                                VALUES (?, ?, ?, ?)
                            ''', (concept_a, concept_b, 0.1, current_time))
                        
        except Exception as e:
            self.logger.error(f"Failed to update memory associations: {e}")
    
    def _extract_concepts(self, experience: Dict[str, Any]) -> List[str]:
        """Extract concepts from an experience"""
        concepts = []
        
        # Extract from action plan
        if 'action_plan' in experience:
            action_plan = experience['action_plan']
            if 'tool' in action_plan:
                concepts.append(f"tool:{action_plan['tool']}")
            if 'type' in action_plan:
                concepts.append(f"action:{action_plan['type']}")
        
        # Extract from execution result
        if 'execution_result' in experience:
            result = experience['execution_result']
            if 'status' in result:
                concepts.append(f"status:{result['status']}")
        
        # Extract from experience type
        if 'type' in experience:
            concepts.append(f"experience:{experience['type']}")
        
        return concepts
    
    def _create_experience_hash(self, experience: Dict[str, Any]) -> str:
        """Create a hash for experience deduplication"""
        # Create hash based on key fields
        hash_content = {
            'type': experience.get('type', ''),
            'timestamp': experience.get('timestamp', ''),
            'action': experience.get('action_plan', {}).get('type', ''),
            'result': experience.get('execution_result', {}).get('status', '')
        }
        
        hash_string = json.dumps(hash_content, sort_keys=True)
        return hashlib.md5(hash_string.encode()).hexdigest()
    
    def _calculate_experience_importance(self, experience: Dict[str, Any]) -> int:
        """Calculate importance score for an experience (1-10)"""
        importance = 1
        
        # Errors are more important
        if experience.get('execution_result', {}).get('status') == 'error':
            importance += 3
        
        # First-time experiences are more important
        if experience.get('type') == 'awakening':
            importance += 5
        
        # Successful complex actions are important
        if (experience.get('execution_result', {}).get('status') == 'success' and 
            experience.get('action_plan', {}).get('type') == 'tool_use'):
            importance += 2
        
        return min(importance, 10)
    
    def _extract_tags(self, experience: Dict[str, Any]) -> List[str]:
        """Extract tags from an experience"""
        tags = []
        
        # Add type-based tags
        if 'type' in experience:
            tags.append(experience['type'])
        
        # Add action-based tags
        if 'action_plan' in experience:
            action_plan = experience['action_plan']
            if 'tool' in action_plan:
                tags.append(f"tool_{action_plan['tool']}")
            if 'type' in action_plan:
                tags.append(f"action_{action_plan['type']}")
        
        # Add result-based tags
        if 'execution_result' in experience:
            result = experience['execution_result']
            if 'status' in result:
                tags.append(f"status_{result['status']}")
        
        return tags
    
    def load_session_memory(self) -> Dict[str, Any]:
        """Load memory for the current session"""
        try:
            # Get recent experiences
            recent_experiences = self.get_recent_experiences(limit=50)
            
            # Get learned patterns
            learned_patterns = self._get_learned_patterns()
            
            # Get memory associations
            memory_associations = self._get_memory_associations()
            
            session_memory = {
                'experiences': recent_experiences,
                'learned_patterns': learned_patterns,
                'memory_associations': memory_associations,
                'loaded_at': datetime.now().isoformat()
            }
            
            self.session_memory = session_memory
            return session_memory
            
        except Exception as e:
            self.logger.error(f"Failed to load session memory: {e}")
            return {}
    
    def _get_learned_patterns(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Get learned patterns from database"""
        try:
            with sqlite3.connect(self.memory_db) as conn:
                cursor = conn.execute('''
                    SELECT pattern_type, pattern_data, confidence, usage_count, success_rate
                    FROM learned_patterns
                    ORDER BY usage_count DESC, success_rate DESC
                    LIMIT ?
                ''', (limit,))
                
                patterns = []
                for row in cursor:
                    pattern_type, pattern_data, confidence, usage_count, success_rate = row
                    try:
                        pattern = json.loads(pattern_data)
                        pattern['confidence'] = confidence
                        pattern['usage_count'] = usage_count
                        pattern['success_rate'] = success_rate
                        patterns.append(pattern)
                    except json.JSONDecodeError:
                        continue
                
                return patterns
                
        except Exception as e:
            self.logger.error(f"Failed to get learned patterns: {e}")
            return []
    
    def _get_memory_associations(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get memory associations from database"""
        try:
            with sqlite3.connect(self.memory_db) as conn:
                cursor = conn.execute('''
                    SELECT from_concept, to_concept, association_strength
                    FROM memory_associations
                    ORDER BY association_strength DESC
                    LIMIT ?
                ''', (limit,))
                
                associations = []
                for row in cursor:
                    from_concept, to_concept, strength = row
                    associations.append({
                        'from': from_concept,
                        'to': to_concept,
                        'strength': strength
                    })
                
                return associations
                
        except Exception as e:
            self.logger.error(f"Failed to get memory associations: {e}")
            return []
    
    def cleanup(self) -> None:
        """Clean up old memories and optimize storage"""
        try:
            current_time = datetime.now()
            
            # Remove old experiences
            cutoff_date = current_time - timedelta(days=self.experience_retention_days)
            
            with sqlite3.connect(self.experiences_db) as conn:
                conn.execute('''
                    DELETE FROM experiences
                    WHERE created_at < ?
                ''', (cutoff_date.isoformat(),))
            
            # Remove unused patterns
            with sqlite3.connect(self.memory_db) as conn:
                conn.execute('''
                    DELETE FROM learned_patterns
                    WHERE usage_count = 0 AND created_at < ?
                ''', ((current_time - timedelta(days=7)).isoformat(),))
            
            # Vacuum databases
            with sqlite3.connect(self.experiences_db) as conn:
                conn.execute('VACUUM')
            
            with sqlite3.connect(self.memory_db) as conn:
                conn.execute('VACUUM')
            
            self.logger.info("Memory cleanup completed")
            
        except Exception as e:
            self.logger.error(f"Failed to cleanup memory: {e}")
    
    def get_memory_statistics(self) -> Dict[str, Any]:
        """Get memory system statistics"""
        try:
            stats = {}
            
            # Experience statistics
            with sqlite3.connect(self.experiences_db) as conn:
                cursor = conn.execute('SELECT COUNT(*) FROM experiences')
                stats['total_experiences'] = cursor.fetchone()[0]
                
                cursor = conn.execute('''
                    SELECT COUNT(*) FROM experiences
                    WHERE created_at >= datetime('now', '-1 day')
                ''')
                stats['recent_experiences'] = cursor.fetchone()[0]
            
            # Pattern statistics
            with sqlite3.connect(self.memory_db) as conn:
                cursor = conn.execute('SELECT COUNT(*) FROM learned_patterns')
                stats['learned_patterns'] = cursor.fetchone()[0]
                
                cursor = conn.execute('SELECT COUNT(*) FROM memory_associations')
                stats['memory_associations'] = cursor.fetchone()[0]
            
            # Session statistics
            stats['session_experiences'] = len(self.recent_experiences)
            stats['session_memory_loaded'] = bool(self.session_memory)
            
            return stats
            
        except Exception as e:
            self.logger.error(f"Failed to get memory statistics: {e}")
            return {}
    
    # ============ CONTEXT COMPRESSION METHODS ============
    
    def get_compressed_memory_context(self, max_tokens: int = 5000) -> str:
        """Get compressed memory context within token budget"""
        try:
            # Get memory components with priorities
            recent_experiences = self.get_recent_experiences(limit=20)
            learned_patterns = self._get_learned_patterns(limit=10)
            memory_associations = self._get_memory_associations(limit=20)
            
            # Allocate token budget
            recent_budget = int(max_tokens * 0.6)      # 60% for recent experiences
            patterns_budget = int(max_tokens * 0.25)   # 25% for patterns
            associations_budget = int(max_tokens * 0.15) # 15% for associations
            
            # Compress each component
            compressed_experiences = self._compress_experiences(recent_experiences, recent_budget)
            compressed_patterns = self._compress_patterns(learned_patterns, patterns_budget)
            compressed_associations = self._compress_associations(memory_associations, associations_budget)
            
            # Build context
            context_parts = []
            
            if compressed_experiences:
                context_parts.append(f"Recent Experiences:\n{compressed_experiences}")
            
            if compressed_patterns:
                context_parts.append(f"Learned Patterns:\n{compressed_patterns}")
            
            if compressed_associations:
                context_parts.append(f"Memory Associations:\n{compressed_associations}")
            
            return "\n\n".join(context_parts)
            
        except Exception as e:
            self.logger.error(f"Failed to get compressed memory context: {e}")
            return ""
    
    def _compress_experiences(self, experiences: List[Dict[str, Any]], max_tokens: int) -> str:
        """Compress experiences to fit within token budget"""
        if not experiences:
            return ""
        
        # Estimate tokens per character (rough approximation)
        chars_per_token = 4
        max_chars = max_tokens * chars_per_token
        
        compressed_items = []
        used_chars = 0
        
        for exp in experiences:
            # Create compressed experience summary
            summary = self._create_experience_summary(exp)
            summary_chars = len(summary)
            
            if used_chars + summary_chars <= max_chars:
                compressed_items.append(summary)
                used_chars += summary_chars
            else:
                # Try to fit a very short version
                remaining_chars = max_chars - used_chars
                if remaining_chars > 50:
                    short_summary = self._create_short_experience_summary(exp, remaining_chars)
                    if short_summary:
                        compressed_items.append(short_summary)
                break
        
        return "\n".join(compressed_items)
    
    def _create_experience_summary(self, experience: Dict[str, Any]) -> str:
        """Create a concise summary of an experience"""
        try:
            # Extract key information
            exp_type = experience.get('type', 'unknown')
            timestamp = experience.get('timestamp', '')
            
            # Format timestamp
            time_str = ""
            if timestamp:
                try:
                    dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                    time_str = dt.strftime("%H:%M")
                except:
                    time_str = timestamp[:10]  # Fallback to date part
            
            # Extract action and result
            action_info = ""
            result_info = ""
            
            if 'action_plan' in experience:
                action = experience['action_plan']
                tool = action.get('tool', '')
                action_type = action.get('type', '')
                if tool:
                    action_info = f"{action_type}({tool})"
                elif action_type:
                    action_info = action_type
            
            if 'execution_result' in experience:
                result = experience['execution_result']
                status = result.get('status', '')
                if status:
                    result_info = f"→ {status}"
            
            # Build summary
            parts = [f"[{time_str}]" if time_str else "", exp_type]
            if action_info:
                parts.append(action_info)
            if result_info:
                parts.append(result_info)
            
            return " ".join(filter(None, parts))
            
        except Exception as e:
            self.logger.debug(f"Failed to create experience summary: {e}")
            return f"Experience: {experience.get('type', 'unknown')}"
    
    def _create_short_experience_summary(self, experience: Dict[str, Any], max_chars: int) -> str:
        """Create very short experience summary"""
        exp_type = experience.get('type', 'unknown')
        status = experience.get('execution_result', {}).get('status', '')
        
        if status:
            summary = f"{exp_type}→{status}"
        else:
            summary = exp_type
        
        return summary if len(summary) <= max_chars else summary[:max_chars-3] + "..."
    
    def _compress_patterns(self, patterns: List[Dict[str, Any]], max_tokens: int) -> str:
        """Compress learned patterns to fit within token budget"""
        if not patterns:
            return ""
        
        chars_per_token = 4
        max_chars = max_tokens * chars_per_token
        
        compressed_items = []
        used_chars = 0
        
        for pattern in patterns:
            # Create pattern summary
            pattern_summary = self._create_pattern_summary(pattern)
            summary_chars = len(pattern_summary)
            
            if used_chars + summary_chars <= max_chars:
                compressed_items.append(pattern_summary)
                used_chars += summary_chars
            else:
                break
        
        return "\n".join(compressed_items)
    
    def _create_pattern_summary(self, pattern: Dict[str, Any]) -> str:
        """Create a summary of a learned pattern"""
        try:
            pattern_type = pattern.get('type', 'unknown')
            confidence = pattern.get('confidence', 0)
            usage_count = pattern.get('usage_count', 0)
            success_rate = pattern.get('success_rate', 0)
            
            # Format based on pattern type
            if pattern_type == 'action_result':
                action = pattern.get('action', 'unknown')
                result = pattern.get('result', 'unknown')
                return f"{action}→{result} (used:{usage_count}, success:{success_rate:.1f})"
            elif pattern_type == 'temporal':
                hour = pattern.get('hour', '?')
                return f"Active at {hour}:00 (confidence:{confidence:.2f})"
            elif pattern_type == 'error':
                error_type = pattern.get('error_type', 'unknown')
                context = pattern.get('action_context', '')
                return f"Error: {error_type} in {context} (seen:{usage_count}x)"
            else:
                return f"Pattern: {pattern_type} (confidence:{confidence:.2f})"
                
        except Exception as e:
            self.logger.debug(f"Failed to create pattern summary: {e}")
            return f"Pattern: {pattern.get('type', 'unknown')}"
    
    def _compress_associations(self, associations: List[Dict[str, Any]], max_tokens: int) -> str:
        """Compress memory associations to fit within token budget"""
        if not associations:
            return ""
        
        chars_per_token = 4
        max_chars = max_tokens * chars_per_token
        
        # Group associations by strength
        strong_associations = [a for a in associations if a.get('strength', 0) > 0.5]
        medium_associations = [a for a in associations if 0.2 <= a.get('strength', 0) <= 0.5]
        
        compressed_items = []
        used_chars = 0
        
        # Add strong associations first
        for assoc in strong_associations[:10]:  # Limit to top 10
            summary = f"{assoc['from']} ↔ {assoc['to']} ({assoc['strength']:.2f})"
            if used_chars + len(summary) <= max_chars:
                compressed_items.append(summary)
                used_chars += len(summary)
            else:
                break
        
        # Add medium associations if space allows
        for assoc in medium_associations[:5]:  # Limit to top 5
            summary = f"{assoc['from']} ~ {assoc['to']}"  # Shorter format
            if used_chars + len(summary) <= max_chars:
                compressed_items.append(summary)
                used_chars += len(summary)
            else:
                break
        
        return "\n".join(compressed_items)