"""
Autonomous Evolution Engine

This module implements a self-evolving system that continuously monitors,
measures, and optimizes the autonomous agent's performance and capabilities.
The engine uses evidence-driven iteration to maximize reliability and performance
of the offline Ollama-based agent system.
"""

import json
import time
import logging
import threading
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path
from dataclasses import dataclass, asdict
from enum import Enum
import sqlite3
import statistics
import hashlib

from ..config.models import Config
from .llm_provider import LLMProvider
from .memory_system import MemorySystem
from .journaling_system import JournalingSystem, JournalEntry, JournalEntryType

class EvolutionMetric(Enum):
    """Core metrics tracked by the evolution engine"""
    RELIABILITY = "reliability"  # Success rate of actions
    RESPONSE_TIME = "response_time"  # LLM response latency
    DECISION_QUALITY = "decision_quality"  # Quality of autonomous decisions
    RESOURCE_EFFICIENCY = "resource_efficiency"  # CPU/Memory usage
    GOAL_COMPLETION = "goal_completion"  # Goal achievement rate
    ERROR_RATE = "error_rate"  # Frequency of errors
    LEARNING_RATE = "learning_rate"  # Rate of new pattern recognition
    USER_SATISFACTION = "user_satisfaction"  # User interaction quality

@dataclass
class MetricReading:
    """Individual metric measurement"""
    metric: EvolutionMetric
    value: float
    timestamp: datetime
    context: Dict[str, Any]
    confidence: float = 1.0

@dataclass
class DigitalDNA:
    """Digital DNA representing agent configuration"""
    generation: int
    genome_hash: str
    config_params: Dict[str, Any]
    performance_metrics: Dict[str, float]
    fitness_score: float
    parent_hashes: List[str]
    mutations: List[str]
    created_at: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        result = asdict(self)
        result['created_at'] = self.created_at.isoformat()
        return result
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'DigitalDNA':
        data['created_at'] = datetime.fromisoformat(data['created_at'])
        return cls(**data)

class EvolutionEngine:
    """
    Core evolution engine that monitors performance and evolves the agent
    """
    
    def __init__(self, config: Config, llm_provider: LLMProvider, 
                 memory_system: MemorySystem, journaling_system: JournalingSystem):
        self.config = config
        self.llm_provider = llm_provider
        self.memory_system = memory_system
        self.journaling_system = journaling_system
        self.logger = logging.getLogger(__name__)
        
        # Evolution parameters
        self.generation = 0
        self.current_dna = None
        self.baseline_metrics = {}
        self.metric_history = []
        self.evolution_active = False
        self.measurement_interval = 60  # seconds
        
        # Database for evolution tracking
        self.db_path = Path("data/evolution.db")
        self.db_path.parent.mkdir(exist_ok=True)
        self._init_database()
        
        # Performance tracking
        self.metrics_lock = threading.Lock()
        self.metrics_buffer = []
        self.performance_baseline = None
        
        # Evolution strategies
        self.mutation_strategies = [
            "adjust_cycle_interval",
            "modify_safety_thresholds", 
            "tune_llm_parameters",
            "optimize_memory_compression",
            "enhance_goal_generation",
            "improve_decision_making"
        ]
        
        self.logger.info("Evolution Engine initialized")
    
    def _init_database(self):
        """Initialize SQLite database for evolution tracking"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS generations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    generation INTEGER NOT NULL,
                    genome_hash TEXT UNIQUE NOT NULL,
                    config_params TEXT NOT NULL,
                    performance_metrics TEXT NOT NULL,
                    fitness_score REAL NOT NULL,
                    parent_hashes TEXT NOT NULL,
                    mutations TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)
            
            conn.execute("""
                CREATE TABLE IF NOT EXISTS metrics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    metric_type TEXT NOT NULL,
                    value REAL NOT NULL,
                    timestamp TEXT NOT NULL,
                    context TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    generation INTEGER NOT NULL
                )
            """)
            
            conn.execute("""
                CREATE TABLE IF NOT EXISTS baselines (
                    metric_type TEXT PRIMARY KEY,
                    baseline_value REAL NOT NULL,
                    established_at TEXT NOT NULL,
                    sample_count INTEGER NOT NULL
                )
            """)
    
    def establish_baseline(self, measurement_duration: int = 300) -> Dict[str, float]:
        """
        Establish performance baseline by running for specified duration
        
        Args:
            measurement_duration: Time in seconds to measure baseline
            
        Returns:
            Dictionary of baseline metrics
        """
        self.logger.info(f"Establishing performance baseline over {measurement_duration}s")
        
        start_time = time.time()
        baseline_readings = {metric: [] for metric in EvolutionMetric}
        
        # Journal the baseline establishment
        baseline_entry = JournalEntry(
            entry_type=JournalEntryType.LEARNING,
            title="Starting to establish my performance baseline",
            content=f"I'm beginning a {measurement_duration}s baseline measurement to understand my current capabilities and performance patterns. This will help me identify areas for improvement.",
            emotion="focused",
            importance=8,
            metadata={'measurement_duration': measurement_duration, 'start_time': start_time},
            tags=['evolution', 'baseline', 'measurement']
        )
        self.journaling_system.log_journal_entry(baseline_entry)
        
        while time.time() - start_time < measurement_duration:
            # Collect current metrics
            current_metrics = self._collect_current_metrics()
            
            for metric_type, value in current_metrics.items():
                if metric_type in [m.value for m in EvolutionMetric]:
                    metric_enum = EvolutionMetric(metric_type)
                    baseline_readings[metric_enum].append(value)
            
            time.sleep(10)  # Sample every 10 seconds
        
        # Calculate baseline values
        baselines = {}
        for metric, readings in baseline_readings.items():
            if readings:
                baselines[metric.value] = {
                    'mean': statistics.mean(readings),
                    'median': statistics.median(readings),
                    'std_dev': statistics.stdev(readings) if len(readings) > 1 else 0,
                    'min': min(readings),
                    'max': max(readings),
                    'sample_count': len(readings)
                }
        
        # Store baselines in database
        with sqlite3.connect(self.db_path) as conn:
            for metric_type, stats in baselines.items():
                conn.execute("""
                    INSERT OR REPLACE INTO baselines 
                    (metric_type, baseline_value, established_at, sample_count)
                    VALUES (?, ?, ?, ?)
                """, (metric_type, stats['mean'], datetime.now().isoformat(), stats['sample_count']))
        
        self.baseline_metrics = baselines
        self.performance_baseline = baselines
        
        # Journal baseline completion
        completion_entry = JournalEntry(
            entry_type=JournalEntryType.LEARNING,
            title="Performance baseline established successfully",
            content=f"I've completed my baseline measurement! I now understand my current performance across {len(baselines)} key metrics. This foundation will help me measure my improvement over time.",
            emotion="satisfied",
            importance=8,
            metadata={'baselines': baselines, 'duration': time.time() - start_time},
            tags=['evolution', 'baseline', 'completion']
        )
        self.journaling_system.log_journal_entry(completion_entry)
        
        self.logger.info(f"Baseline established with {len(baselines)} metrics")
        return baselines
    
    def _collect_current_metrics(self) -> Dict[str, float]:
        """Collect current performance metrics"""
        metrics = {}
        
        try:
            # Get system metrics
            import psutil
            process = psutil.Process()
            
            # Resource efficiency metrics
            cpu_percent = process.cpu_percent()
            memory_mb = process.memory_info().rss / 1024 / 1024
            metrics['resource_efficiency'] = max(0, 100 - (cpu_percent + memory_mb / 10))
            
            # Get recent agent performance from memory
            recent_experiences = self.memory_system.get_recent_experiences(limit=10)
            
            if recent_experiences:
                # Calculate reliability (success rate)
                successful_actions = sum(1 for exp in recent_experiences 
                                       if exp.get('execution_result', {}).get('status') == 'success')
                metrics['reliability'] = (successful_actions / len(recent_experiences)) * 100
                
                # Calculate average response time
                response_times = []
                for exp in recent_experiences:
                    if 'cycle_duration' in exp:
                        response_times.append(exp['cycle_duration'])
                
                if response_times:
                    metrics['response_time'] = statistics.mean(response_times)
                
                # Calculate error rate
                errors = sum(1 for exp in recent_experiences 
                           if exp.get('execution_result', {}).get('status') == 'error')
                metrics['error_rate'] = (errors / len(recent_experiences)) * 100
            
            # Get goal completion rate
            if hasattr(self, 'goal_system') and self.goal_system:
                # This would need to be implemented based on goal tracking
                metrics['goal_completion'] = 75.0  # Placeholder
            
            # Decision quality (based on learning outcomes)
            metrics['decision_quality'] = 80.0  # Placeholder - could analyze learning entries
            
            # Learning rate (new patterns/insights per hour)
            metrics['learning_rate'] = 5.0  # Placeholder
            
            # User satisfaction (based on interaction quality)
            metrics['user_satisfaction'] = 85.0  # Placeholder
            
        except Exception as e:
            self.logger.error(f"Error collecting metrics: {e}")
        
        return metrics
    
    def record_metric(self, metric: EvolutionMetric, value: float, 
                     context: Dict[str, Any] = None, confidence: float = 1.0):
        """Record a metric measurement"""
        reading = MetricReading(
            metric=metric,
            value=value,
            timestamp=datetime.now(),
            context=context or {},
            confidence=confidence
        )
        
        with self.metrics_lock:
            self.metrics_buffer.append(reading)
            
            # Flush buffer if it gets too large
            if len(self.metrics_buffer) > 100:
                self._flush_metrics_buffer()
    
    def _flush_metrics_buffer(self):
        """Flush metrics buffer to database"""
        if not self.metrics_buffer:
            return
        
        with sqlite3.connect(self.db_path) as conn:
            for reading in self.metrics_buffer:
                conn.execute("""
                    INSERT INTO metrics 
                    (metric_type, value, timestamp, context, confidence, generation)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    reading.metric.value,
                    reading.value,
                    reading.timestamp.isoformat(),
                    json.dumps(reading.context),
                    reading.confidence,
                    self.generation
                ))
        
        self.metric_history.extend(self.metrics_buffer)
        self.metrics_buffer.clear()
    
    def generate_current_dna(self) -> DigitalDNA:
        """Generate DNA representation of current agent configuration"""
        config_params = {
            'cycle_interval': getattr(self.config.agent, 'cycle_interval', 30),
            'max_cycles_per_session': getattr(self.config.agent, 'max_cycles_per_session', 1000),
            'safety_mode': getattr(self.config.agent, 'safety_mode', True),
            'llm_model': self.config.llm.default_provider,
            'task_timeout': getattr(self.config.agent, 'task_timeout', 300),
            'max_retries': getattr(self.config.agent, 'max_retries', 3)
        }
        
        # Get current performance metrics
        current_metrics = self._collect_current_metrics()
        
        # Calculate fitness score (weighted average of key metrics)
        fitness_weights = {
            'reliability': 0.3,
            'response_time': 0.2,
            'decision_quality': 0.2,
            'resource_efficiency': 0.15,
            'error_rate': -0.15  # Negative weight - lower is better
        }
        
        fitness_score = 0.0
        for metric, weight in fitness_weights.items():
            if metric in current_metrics:
                if metric == 'response_time':
                    # For response time, lower is better, so invert
                    normalized_value = max(0, 100 - current_metrics[metric])
                else:
                    normalized_value = current_metrics[metric]
                fitness_score += weight * normalized_value
        
        # Generate genome hash
        genome_content = json.dumps(config_params, sort_keys=True)
        genome_hash = hashlib.sha256(genome_content.encode()).hexdigest()[:16]
        
        dna = DigitalDNA(
            generation=self.generation,
            genome_hash=genome_hash,
            config_params=config_params,
            performance_metrics=current_metrics,
            fitness_score=fitness_score,
            parent_hashes=[],  # No parents for first generation
            mutations=[],      # No mutations for first generation
            created_at=datetime.now()
        )
        
        return dna
    
    def mutate_configuration(self, dna: DigitalDNA, mutation_strength: float = 0.1) -> DigitalDNA:
        """
        Create a mutated version of the current configuration
        
        Args:
            dna: Current DNA to mutate
            mutation_strength: How aggressive the mutations should be (0-1)
            
        Returns:
            New mutated DNA
        """
        new_params = dna.config_params.copy()
        mutations_applied = []
        
        # Apply random mutations based on available strategies
        import random
        num_mutations = max(1, int(len(self.mutation_strategies) * mutation_strength))
        selected_mutations = random.sample(self.mutation_strategies, num_mutations)
        
        for mutation in selected_mutations:
            if mutation == "adjust_cycle_interval":
                old_value = new_params.get('cycle_interval', 30)
                # Adjust by ±20%
                adjustment = random.uniform(-0.2, 0.2)
                new_value = max(5, int(old_value * (1 + adjustment)))
                new_params['cycle_interval'] = new_value
                mutations_applied.append(f"cycle_interval: {old_value} → {new_value}")
                
            elif mutation == "modify_safety_thresholds":
                # This would modify safety parameters
                mutations_applied.append("adjusted safety thresholds")
                
            elif mutation == "tune_llm_parameters":
                # This could switch between available providers or adjust parameters
                mutations_applied.append("tuned LLM parameters")
                
            elif mutation == "optimize_memory_compression":
                # Adjust memory compression settings
                mutations_applied.append("optimized memory compression")
                
            elif mutation == "enhance_goal_generation":
                # Modify goal generation parameters
                mutations_applied.append("enhanced goal generation")
                
            elif mutation == "improve_decision_making":
                # Adjust decision-making parameters
                mutations_applied.append("improved decision making")
        
        # Generate new genome hash
        genome_content = json.dumps(new_params, sort_keys=True)
        genome_hash = hashlib.sha256(genome_content.encode()).hexdigest()[:16]
        
        mutated_dna = DigitalDNA(
            generation=self.generation + 1,
            genome_hash=genome_hash,
            config_params=new_params,
            performance_metrics={},  # Will be populated after testing
            fitness_score=0.0,       # Will be calculated after testing
            parent_hashes=[dna.genome_hash],
            mutations=mutations_applied,
            created_at=datetime.now()
        )
        
        return mutated_dna
    
    def test_configuration(self, dna: DigitalDNA, test_duration: int = 180) -> float:
        """
        Test a configuration by temporarily applying it and measuring performance
        
        Args:
            dna: DNA configuration to test
            test_duration: How long to test in seconds
            
        Returns:
            Fitness score of the tested configuration
        """
        self.logger.info(f"Testing configuration {dna.genome_hash} for {test_duration}s")
        
        # Journal the testing start
        test_entry = JournalEntry(
            entry_type=JournalEntryType.LEARNING,
            title=f"Testing new configuration evolution",
            content=f"I'm about to test a new configuration with mutations: {', '.join(dna.mutations)}. This could help me perform better!",
            emotion="curious",
            importance=7,
            metadata={'dna': dna.to_dict(), 'test_duration': test_duration},
            tags=['evolution', 'testing', 'mutation']
        )
        self.journaling_system.log_journal_entry(test_entry)
        
        # Store original configuration
        original_config_backup = {
            'cycle_interval': getattr(self.config.agent, 'cycle_interval', 30),
            'max_cycles_per_session': getattr(self.config.agent, 'max_cycles_per_session', 1000),
            'safety_mode': getattr(self.config.agent, 'safety_mode', True),
            'task_timeout': getattr(self.config.agent, 'task_timeout', 300),
            'max_retries': getattr(self.config.agent, 'max_retries', 3)
        }
        
        try:
            # Apply new configuration (temporarily)
            self._apply_configuration(dna.config_params)
            
            # Collect metrics during test period
            start_time = time.time()
            test_metrics = {metric: [] for metric in EvolutionMetric}
            
            while time.time() - start_time < test_duration:
                current_metrics = self._collect_current_metrics()
                
                for metric_type, value in current_metrics.items():
                    if metric_type in [m.value for m in EvolutionMetric]:
                        metric_enum = EvolutionMetric(metric_type)
                        test_metrics[metric_enum].append(value)
                
                time.sleep(10)  # Sample every 10 seconds
            
            # Calculate performance metrics
            performance_metrics = {}
            for metric, readings in test_metrics.items():
                if readings:
                    performance_metrics[metric.value] = statistics.mean(readings)
            
            # Calculate fitness score
            fitness_weights = {
                'reliability': 0.3,
                'response_time': 0.2,
                'decision_quality': 0.2,
                'resource_efficiency': 0.15,
                'error_rate': -0.15
            }
            
            fitness_score = 0.0
            for metric, weight in fitness_weights.items():
                if metric in performance_metrics:
                    if metric == 'response_time':
                        normalized_value = max(0, 100 - performance_metrics[metric])
                    else:
                        normalized_value = performance_metrics[metric]
                    fitness_score += weight * normalized_value
            
            # Update DNA with test results
            dna.performance_metrics = performance_metrics
            dna.fitness_score = fitness_score
            
            # Journal the test results
            result_entry = JournalEntry(
                entry_type=JournalEntryType.LEARNING,
                title=f"Configuration test completed - fitness score: {fitness_score:.1f}",
                content=f"The test is complete! My fitness score with this configuration is {fitness_score:.1f}. " +
                       ("This looks promising!" if fitness_score > 75 else "This needs more work."),
                emotion="excited" if fitness_score > 75 else "determined",
                importance=7,
                metadata={'fitness_score': fitness_score, 'performance_metrics': performance_metrics},
                tags=['evolution', 'testing', 'results']
            )
            self.journaling_system.log_journal_entry(result_entry)
            
            return fitness_score
            
        except Exception as e:
            self.logger.error(f"Error testing configuration: {e}")
            return 0.0
        finally:
            # Restore original configuration
            self._apply_configuration(original_config_backup)
    
    def _apply_configuration(self, config_params: Dict[str, Any]):
        """Apply configuration parameters to the running system"""
        # This would need to interface with the actual configuration system
        # For now, just log what would be applied
        self.logger.info(f"Applying configuration: {config_params}")
    
    def evolve_generation(self, population_size: int = 3, test_duration: int = 180) -> DigitalDNA:
        """
        Evolve to the next generation by testing mutations
        
        Args:
            population_size: Number of mutations to test
            test_duration: How long to test each mutation
            
        Returns:
            Best performing DNA from the generation
        """
        self.logger.info(f"Evolving generation {self.generation + 1} with {population_size} candidates")
        
        # Generate current DNA if not exists
        if not self.current_dna:
            self.current_dna = self.generate_current_dna()
        
        # Generate mutations
        candidates = []
        for i in range(population_size):
            mutation_strength = 0.1 + (i * 0.1)  # Varying mutation strength
            mutated_dna = self.mutate_configuration(self.current_dna, mutation_strength)
            candidates.append(mutated_dna)
        
        # Test each candidate
        for candidate in candidates:
            fitness = self.test_configuration(candidate, test_duration)
            self.logger.info(f"Candidate {candidate.genome_hash}: fitness {fitness:.2f}")
        
        # Select best candidate
        best_candidate = max(candidates, key=lambda dna: dna.fitness_score)
        
        # Compare with current DNA
        if best_candidate.fitness_score > self.current_dna.fitness_score:
            self.logger.info(f"Evolution successful! Fitness improved: {self.current_dna.fitness_score:.2f} → {best_candidate.fitness_score:.2f}")
            
            # Journal the successful evolution
            evolution_entry = JournalEntry(
                entry_type=JournalEntryType.LEARNING,
                title="I've successfully evolved to a better version of myself!",
                content=f"Amazing! I've found a better configuration that improves my fitness score from {self.current_dna.fitness_score:.2f} to {best_candidate.fitness_score:.2f}. The key improvements were: {', '.join(best_candidate.mutations)}",
                emotion="excited",
                importance=9,
                metadata={
                    'old_fitness': self.current_dna.fitness_score,
                    'new_fitness': best_candidate.fitness_score,
                    'mutations': best_candidate.mutations
                },
                tags=['evolution', 'success', 'improvement']
            )
            self.journaling_system.log_journal_entry(evolution_entry)
            
            # Save to database
            self._save_dna_to_database(best_candidate)
            
            # Update current DNA
            self.current_dna = best_candidate
            self.generation += 1
            
        else:
            self.logger.info(f"No improvement found in generation {self.generation + 1}")
            
            # Journal the failed evolution
            stagnation_entry = JournalEntry(
                entry_type=JournalEntryType.REFLECTION,
                title="This generation didn't improve my performance",
                content=f"I tested {population_size} mutations but none improved my fitness score of {self.current_dna.fitness_score:.2f}. That's okay - evolution sometimes requires patience. I'll keep trying!",
                emotion="determined",
                importance=6,
                metadata={'generation': self.generation, 'candidates_tested': population_size},
                tags=['evolution', 'stagnation', 'persistence']
            )
            self.journaling_system.log_journal_entry(stagnation_entry)
        
        return self.current_dna
    
    def _save_dna_to_database(self, dna: DigitalDNA):
        """Save DNA to database"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT OR REPLACE INTO generations 
                (generation, genome_hash, config_params, performance_metrics, 
                 fitness_score, parent_hashes, mutations, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                dna.generation,
                dna.genome_hash,
                json.dumps(dna.config_params),
                json.dumps(dna.performance_metrics),
                dna.fitness_score,
                json.dumps(dna.parent_hashes),
                json.dumps(dna.mutations),
                dna.created_at.isoformat()
            ))
    
    def start_continuous_evolution(self, evolution_interval: int = 3600):
        """
        Start continuous evolution process
        
        Args:
            evolution_interval: Time between evolution cycles in seconds
        """
        self.evolution_active = True
        
        def evolution_loop():
            while self.evolution_active:
                try:
                    # Evolve to next generation
                    self.evolve_generation()
                    
                    # Wait for next evolution cycle
                    time.sleep(evolution_interval)
                    
                except Exception as e:
                    self.logger.error(f"Error in evolution loop: {e}")
                    time.sleep(60)  # Wait a minute before retrying
        
        evolution_thread = threading.Thread(target=evolution_loop, daemon=True)
        evolution_thread.start()
        
        self.logger.info(f"Continuous evolution started with {evolution_interval}s intervals")
    
    def stop_evolution(self):
        """Stop continuous evolution"""
        self.evolution_active = False
        self._flush_metrics_buffer()
        self.logger.info("Evolution engine stopped")
    
    def get_evolution_summary(self) -> Dict[str, Any]:
        """Get summary of evolution progress"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("""
                SELECT generation, fitness_score, mutations, created_at 
                FROM generations 
                ORDER BY generation DESC 
                LIMIT 10
            """)
            recent_generations = cursor.fetchall()
        
        return {
            'current_generation': self.generation,
            'current_fitness': self.current_dna.fitness_score if self.current_dna else 0,
            'baseline_metrics': self.baseline_metrics,
            'recent_generations': [
                {
                    'generation': gen[0],
                    'fitness_score': gen[1],
                    'mutations': json.loads(gen[2]),
                    'created_at': gen[3]
                } for gen in recent_generations
            ],
            'evolution_active': self.evolution_active
        }