"""
Evidence-Driven Iteration System

This module implements a comprehensive evidence-driven iteration framework
that continuously measures performance, identifies improvement opportunities,
and systematically applies optimizations based on quantitative evidence.
"""

import json
import logging
import statistics
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path
from dataclasses import dataclass
from enum import Enum
import sqlite3
import threading
import time

from ..config.models import Config
from .evolution_engine import EvolutionEngine, EvolutionMetric, DigitalDNA
from .safe_evolution import SafeEvolutionSystem, ModificationType, RiskLevel
from .journaling_system import JournalingSystem, JournalEntry, JournalEntryType

class ImprovementStrategy(Enum):
    """Different strategies for system improvement"""
    PERFORMANCE_OPTIMIZATION = "performance_optimization"
    RELIABILITY_ENHANCEMENT = "reliability_enhancement"
    RESOURCE_EFFICIENCY = "resource_efficiency"
    DECISION_QUALITY = "decision_quality"
    USER_EXPERIENCE = "user_experience"
    LEARNING_ACCELERATION = "learning_acceleration"

class EvidenceType(Enum):
    """Types of evidence used for decision making"""
    PERFORMANCE_METRICS = "performance_metrics"
    ERROR_ANALYSIS = "error_analysis"
    USER_FEEDBACK = "user_feedback"
    RESOURCE_USAGE = "resource_usage"
    SUCCESS_PATTERNS = "success_patterns"
    FAILURE_ANALYSIS = "failure_analysis"

@dataclass
class ImprovementOpportunity:
    """Identified opportunity for system improvement"""
    opportunity_id: str
    strategy: ImprovementStrategy
    evidence_type: EvidenceType
    current_metric_value: float
    target_metric_value: float
    expected_improvement: float
    confidence_level: float
    evidence_data: Dict[str, Any]
    recommended_actions: List[str]
    estimated_effort: str  # "low", "medium", "high"
    potential_impact: str  # "low", "medium", "high"
    created_at: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        result = {
            'opportunity_id': self.opportunity_id,
            'strategy': self.strategy.value,
            'evidence_type': self.evidence_type.value,
            'current_metric_value': self.current_metric_value,
            'target_metric_value': self.target_metric_value,
            'expected_improvement': self.expected_improvement,
            'confidence_level': self.confidence_level,
            'evidence_data': self.evidence_data,
            'recommended_actions': self.recommended_actions,
            'estimated_effort': self.estimated_effort,
            'potential_impact': self.potential_impact,
            'created_at': self.created_at.isoformat()
        }
        return result

@dataclass
class IterationCycle:
    """Complete evidence-driven iteration cycle"""
    cycle_id: str
    cycle_number: int
    start_time: datetime
    end_time: Optional[datetime]
    baseline_metrics: Dict[str, float]
    identified_opportunities: List[ImprovementOpportunity]
    applied_improvements: List[str]
    final_metrics: Dict[str, float]
    cycle_success: bool
    lessons_learned: List[str]
    next_cycle_recommendations: List[str]

class EvidenceDrivenIterationSystem:
    """
    Core system for evidence-driven continuous improvement
    """
    
    def __init__(self, config: Config, evolution_engine: EvolutionEngine,
                 safe_evolution: SafeEvolutionSystem, journaling_system: JournalingSystem):
        self.config = config
        self.evolution_engine = evolution_engine
        self.safe_evolution = safe_evolution
        self.journaling_system = journaling_system
        self.logger = logging.getLogger(__name__)
        
        # Iteration configuration
        self.cycle_duration = 3600  # 1 hour per cycle
        self.min_improvement_threshold = 0.05  # 5% minimum improvement
        self.confidence_threshold = 0.7  # 70% confidence minimum
        self.max_concurrent_improvements = 3
        
        # Database for iteration tracking
        self.iteration_db_path = Path("data/iteration.db")
        self.iteration_db_path.parent.mkdir(exist_ok=True)
        self._init_iteration_database()
        
        # Current state
        self.current_cycle = None
        self.cycle_count = 0
        self.iteration_active = False
        self.improvement_queue = []
        
        # Evidence collection
        self.evidence_collection_interval = 60  # seconds
        self.evidence_retention_days = 90
        
        self.logger.info("Evidence-Driven Iteration System initialized")
    
    def _init_iteration_database(self):
        """Initialize iteration tracking database"""
        with sqlite3.connect(self.iteration_db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS iteration_cycles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    cycle_id TEXT UNIQUE NOT NULL,
                    cycle_number INTEGER NOT NULL,
                    start_time TEXT NOT NULL,
                    end_time TEXT,
                    baseline_metrics TEXT NOT NULL,
                    identified_opportunities TEXT NOT NULL,
                    applied_improvements TEXT NOT NULL,
                    final_metrics TEXT,
                    cycle_success BOOLEAN,
                    lessons_learned TEXT,
                    next_cycle_recommendations TEXT
                )
            """)
            
            conn.execute("""
                CREATE TABLE IF NOT EXISTS improvement_opportunities (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    opportunity_id TEXT UNIQUE NOT NULL,
                    cycle_id TEXT NOT NULL,
                    strategy TEXT NOT NULL,
                    evidence_type TEXT NOT NULL,
                    current_metric_value REAL NOT NULL,
                    target_metric_value REAL NOT NULL,
                    expected_improvement REAL NOT NULL,
                    confidence_level REAL NOT NULL,
                    evidence_data TEXT NOT NULL,
                    recommended_actions TEXT NOT NULL,
                    estimated_effort TEXT NOT NULL,
                    potential_impact TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    applied_at TEXT,
                    result_metrics TEXT
                )
            """)
            
            conn.execute("""
                CREATE TABLE IF NOT EXISTS evidence_collection (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    evidence_type TEXT NOT NULL,
                    evidence_data TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    cycle_id TEXT,
                    confidence REAL NOT NULL
                )
            """)
    
    def start_iteration_cycle(self) -> IterationCycle:
        """
        Start a new evidence-driven iteration cycle
        
        Returns:
            Started iteration cycle
        """
        self.cycle_count += 1
        cycle_id = f"cycle_{self.cycle_count}_{int(time.time())}"
        
        self.logger.info(f"Starting iteration cycle {self.cycle_count}: {cycle_id}")
        
        # Journal cycle start
        cycle_entry = JournalEntry(
            entry_type=JournalEntryType.LEARNING,
            title=f"Starting iteration cycle {self.cycle_count} - time to improve!",
            content=f"I'm beginning a new evidence-driven improvement cycle. I'll measure my current performance, identify opportunities for enhancement, and systematically apply the most promising improvements.",
            emotion="excited",
            importance=8,
            metadata={'cycle_id': cycle_id, 'cycle_number': self.cycle_count},
            tags=['iteration', 'improvement', 'evidence-driven']
        )
        self.journaling_system.log_journal_entry(cycle_entry)
        
        # Collect baseline metrics
        baseline_metrics = self.evolution_engine._collect_current_metrics()
        
        self.current_cycle = IterationCycle(
            cycle_id=cycle_id,
            cycle_number=self.cycle_count,
            start_time=datetime.now(),
            end_time=None,
            baseline_metrics=baseline_metrics,
            identified_opportunities=[],
            applied_improvements=[],
            final_metrics={},
            cycle_success=False,
            lessons_learned=[],
            next_cycle_recommendations=[]
        )
        
        return self.current_cycle
    
    def collect_evidence(self) -> Dict[EvidenceType, Dict[str, Any]]:
        """
        Collect comprehensive evidence about system performance
        
        Returns:
            Dictionary of evidence by type
        """
        evidence = {}
        
        try:
            # Performance metrics evidence
            current_metrics = self.evolution_engine._collect_current_metrics()
            if self.evolution_engine.baseline_metrics:
                performance_deltas = {}
                for metric, current_value in current_metrics.items():
                    baseline = self.evolution_engine.baseline_metrics.get(metric, {}).get('mean', current_value)
                    if baseline > 0:
                        delta = (current_value - baseline) / baseline
                        performance_deltas[metric] = delta
                
                evidence[EvidenceType.PERFORMANCE_METRICS] = {
                    'current_metrics': current_metrics,
                    'performance_deltas': performance_deltas,
                    'timestamp': datetime.now().isoformat(),
                    'confidence': 0.9
                }
            
            # Error analysis evidence
            error_evidence = self._analyze_recent_errors()
            if error_evidence:
                evidence[EvidenceType.ERROR_ANALYSIS] = error_evidence
            
            # Resource usage evidence
            resource_evidence = self._analyze_resource_usage()
            if resource_evidence:
                evidence[EvidenceType.RESOURCE_USAGE] = resource_evidence
            
            # Success patterns evidence
            success_evidence = self._analyze_success_patterns()
            if success_evidence:
                evidence[EvidenceType.SUCCESS_PATTERNS] = success_evidence
            
            # Store evidence in database
            self._store_evidence(evidence)
            
        except Exception as e:
            self.logger.error(f"Error collecting evidence: {e}")
        
        return evidence
    
    def _analyze_recent_errors(self) -> Optional[Dict[str, Any]]:
        """Analyze recent errors and failures"""
        try:
            recent_experiences = self.evolution_engine.memory_system.get_recent_experiences(limit=50)
            errors = []
            error_patterns = {}
            
            for exp in recent_experiences:
                if exp.get('execution_result', {}).get('status') == 'error':
                    error_msg = exp.get('execution_result', {}).get('message', 'Unknown error')
                    errors.append({
                        'timestamp': exp.get('timestamp'),
                        'error_message': error_msg,
                        'action_type': exp.get('action_plan', {}).get('type', 'unknown')
                    })
                    
                    # Count error patterns
                    error_key = exp.get('action_plan', {}).get('type', 'unknown')
                    error_patterns[error_key] = error_patterns.get(error_key, 0) + 1
            
            if errors:
                return {
                    'recent_errors': errors[-10:],  # Last 10 errors
                    'error_patterns': error_patterns,
                    'total_errors': len(errors),
                    'error_rate': len(errors) / len(recent_experiences) if recent_experiences else 0,
                    'confidence': 0.8
                }
        
        except Exception as e:
            self.logger.error(f"Error analyzing errors: {e}")
        
        return None
    
    def _analyze_resource_usage(self) -> Optional[Dict[str, Any]]:
        """Analyze system resource usage patterns"""
        try:
            import psutil
            process = psutil.Process()
            
            # Get current resource usage
            cpu_percent = process.cpu_percent(interval=1)
            memory_info = process.memory_info()
            memory_mb = memory_info.rss / 1024 / 1024
            
            # Calculate efficiency metrics
            efficiency_score = max(0, 100 - cpu_percent - (memory_mb / 10))
            
            return {
                'cpu_percent': cpu_percent,
                'memory_mb': memory_mb,
                'efficiency_score': efficiency_score,
                'process_threads': process.num_threads(),
                'open_files': len(process.open_files()) if hasattr(process, 'open_files') else 0,
                'timestamp': datetime.now().isoformat(),
                'confidence': 0.9
            }
        
        except Exception as e:
            self.logger.error(f"Error analyzing resource usage: {e}")
        
        return None
    
    def _analyze_success_patterns(self) -> Optional[Dict[str, Any]]:
        """Analyze patterns in successful operations"""
        try:
            recent_experiences = self.evolution_engine.memory_system.get_recent_experiences(limit=50)
            successes = []
            success_patterns = {}
            
            for exp in recent_experiences:
                if exp.get('execution_result', {}).get('status') == 'success':
                    action_type = exp.get('action_plan', {}).get('type', 'unknown')
                    successes.append({
                        'timestamp': exp.get('timestamp'),
                        'action_type': action_type,
                        'cycle_duration': exp.get('cycle_duration', 0)
                    })
                    
                    success_patterns[action_type] = success_patterns.get(action_type, 0) + 1
            
            if successes:
                avg_duration = statistics.mean(s['cycle_duration'] for s in successes if s['cycle_duration'] > 0)
                
                return {
                    'recent_successes_count': len(successes),
                    'success_patterns': success_patterns,
                    'success_rate': len(successes) / len(recent_experiences) if recent_experiences else 0,
                    'avg_success_duration': avg_duration,
                    'most_successful_action': max(success_patterns.items(), key=lambda x: x[1])[0] if success_patterns else None,
                    'confidence': 0.8
                }
        
        except Exception as e:
            self.logger.error(f"Error analyzing success patterns: {e}")
        
        return None
    
    def _store_evidence(self, evidence: Dict[EvidenceType, Dict[str, Any]]):
        """Store collected evidence in database"""
        try:
            with sqlite3.connect(self.iteration_db_path) as conn:
                for evidence_type, evidence_data in evidence.items():
                    conn.execute("""
                        INSERT INTO evidence_collection 
                        (evidence_type, evidence_data, timestamp, cycle_id, confidence)
                        VALUES (?, ?, ?, ?, ?)
                    """, (
                        evidence_type.value,
                        json.dumps(evidence_data),
                        datetime.now().isoformat(),
                        self.current_cycle.cycle_id if self.current_cycle else None,
                        evidence_data.get('confidence', 0.5)
                    ))
        except Exception as e:
            self.logger.error(f"Error storing evidence: {e}")
    
    def identify_improvement_opportunities(self, evidence: Dict[EvidenceType, Dict[str, Any]]) -> List[ImprovementOpportunity]:
        """
        Analyze evidence and identify improvement opportunities
        
        Args:
            evidence: Collected evidence data
            
        Returns:
            List of identified improvement opportunities
        """
        opportunities = []
        
        try:
            # Analyze performance metrics for improvement opportunities
            if EvidenceType.PERFORMANCE_METRICS in evidence:
                perf_data = evidence[EvidenceType.PERFORMANCE_METRICS]
                performance_opportunities = self._identify_performance_opportunities(perf_data)
                opportunities.extend(performance_opportunities)
            
            # Analyze error patterns for reliability improvements
            if EvidenceType.ERROR_ANALYSIS in evidence:
                error_data = evidence[EvidenceType.ERROR_ANALYSIS]
                reliability_opportunities = self._identify_reliability_opportunities(error_data)
                opportunities.extend(reliability_opportunities)
            
            # Analyze resource usage for efficiency improvements
            if EvidenceType.RESOURCE_USAGE in evidence:
                resource_data = evidence[EvidenceType.RESOURCE_USAGE]
                efficiency_opportunities = self._identify_efficiency_opportunities(resource_data)
                opportunities.extend(efficiency_opportunities)
            
            # Store opportunities in database
            for opportunity in opportunities:
                self._store_opportunity(opportunity)
            
            if opportunities:
                # Journal the opportunity identification
                opportunity_entry = JournalEntry(
                    entry_type=JournalEntryType.LEARNING,
                    title=f"Identified {len(opportunities)} improvement opportunities!",
                    content=f"Based on my evidence analysis, I've found {len(opportunities)} ways I could improve my performance. The most promising opportunities are: {', '.join(opp.strategy.value for opp in opportunities[:3])}",
                    emotion="curious",
                    importance=7,
                    metadata={'opportunities': [opp.to_dict() for opp in opportunities]},
                    tags=['iteration', 'opportunities', 'analysis']
                )
                self.journaling_system.log_journal_entry(opportunity_entry)
        
        except Exception as e:
            self.logger.error(f"Error identifying opportunities: {e}")
        
        return opportunities
    
    def _identify_performance_opportunities(self, perf_data: Dict[str, Any]) -> List[ImprovementOpportunity]:
        """Identify performance improvement opportunities"""
        opportunities = []
        
        performance_deltas = perf_data.get('performance_deltas', {})
        current_metrics = perf_data.get('current_metrics', {})
        
        for metric, delta in performance_deltas.items():
            if delta < -self.min_improvement_threshold:  # Performance has degraded
                current_value = current_metrics.get(metric, 0)
                target_value = current_value * (1 + abs(delta) + 0.1)  # Target 10% above baseline
                
                opportunity = ImprovementOpportunity(
                    opportunity_id=f"perf_{metric}_{int(time.time())}",
                    strategy=ImprovementStrategy.PERFORMANCE_OPTIMIZATION,
                    evidence_type=EvidenceType.PERFORMANCE_METRICS,
                    current_metric_value=current_value,
                    target_metric_value=target_value,
                    expected_improvement=abs(delta) + 0.1,
                    confidence_level=0.8,
                    evidence_data={'metric': metric, 'delta': delta},
                    recommended_actions=[
                        f"Optimize {metric} processing",
                        f"Review {metric} algorithm efficiency",
                        f"Monitor {metric} resource usage"
                    ],
                    estimated_effort="medium",
                    potential_impact="high" if abs(delta) > 0.2 else "medium",
                    created_at=datetime.now()
                )
                opportunities.append(opportunity)
        
        return opportunities
    
    def _identify_reliability_opportunities(self, error_data: Dict[str, Any]) -> List[ImprovementOpportunity]:
        """Identify reliability improvement opportunities"""
        opportunities = []
        
        error_rate = error_data.get('error_rate', 0)
        error_patterns = error_data.get('error_patterns', {})
        
        if error_rate > 0.05:  # More than 5% error rate
            # Find the most common error type
            if error_patterns:
                most_common_error = max(error_patterns.items(), key=lambda x: x[1])
                error_type, error_count = most_common_error
                
                opportunity = ImprovementOpportunity(
                    opportunity_id=f"reliability_{error_type}_{int(time.time())}",
                    strategy=ImprovementStrategy.RELIABILITY_ENHANCEMENT,
                    evidence_type=EvidenceType.ERROR_ANALYSIS,
                    current_metric_value=error_rate * 100,
                    target_metric_value=max(2.0, error_rate * 50),  # Target 50% reduction or 2% max
                    expected_improvement=error_rate * 0.5,
                    confidence_level=0.9,
                    evidence_data={'error_type': error_type, 'error_count': error_count},
                    recommended_actions=[
                        f"Add error handling for {error_type}",
                        f"Implement retry logic for {error_type}",
                        f"Add validation before {error_type} operations"
                    ],
                    estimated_effort="high" if error_count > 10 else "medium",
                    potential_impact="high",
                    created_at=datetime.now()
                )
                opportunities.append(opportunity)
        
        return opportunities
    
    def _identify_efficiency_opportunities(self, resource_data: Dict[str, Any]) -> List[ImprovementOpportunity]:
        """Identify resource efficiency opportunities"""
        opportunities = []
        
        efficiency_score = resource_data.get('efficiency_score', 100)
        cpu_percent = resource_data.get('cpu_percent', 0)
        memory_mb = resource_data.get('memory_mb', 0)
        
        if efficiency_score < 80:  # Below 80% efficiency
            opportunity = ImprovementOpportunity(
                opportunity_id=f"efficiency_{int(time.time())}",
                strategy=ImprovementStrategy.RESOURCE_EFFICIENCY,
                evidence_type=EvidenceType.RESOURCE_USAGE,
                current_metric_value=efficiency_score,
                target_metric_value=min(95, efficiency_score + 15),
                expected_improvement=min(15, 95 - efficiency_score),
                confidence_level=0.7,
                evidence_data={'cpu_percent': cpu_percent, 'memory_mb': memory_mb},
                recommended_actions=[
                    "Optimize memory usage patterns",
                    "Reduce CPU-intensive operations",
                    "Implement caching strategies",
                    "Review and optimize hot code paths"
                ],
                estimated_effort="medium",
                potential_impact="medium",
                created_at=datetime.now()
            )
            opportunities.append(opportunity)
        
        return opportunities
    
    def _store_opportunity(self, opportunity: ImprovementOpportunity):
        """Store improvement opportunity in database"""
        try:
            with sqlite3.connect(self.iteration_db_path) as conn:
                conn.execute("""
                    INSERT INTO improvement_opportunities 
                    (opportunity_id, cycle_id, strategy, evidence_type, 
                     current_metric_value, target_metric_value, expected_improvement,
                     confidence_level, evidence_data, recommended_actions,
                     estimated_effort, potential_impact, status, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    opportunity.opportunity_id,
                    self.current_cycle.cycle_id if self.current_cycle else None,
                    opportunity.strategy.value,
                    opportunity.evidence_type.value,
                    opportunity.current_metric_value,
                    opportunity.target_metric_value,
                    opportunity.expected_improvement,
                    opportunity.confidence_level,
                    json.dumps(opportunity.evidence_data),
                    json.dumps(opportunity.recommended_actions),
                    opportunity.estimated_effort,
                    opportunity.potential_impact,
                    'identified',
                    opportunity.created_at.isoformat()
                ))
        except Exception as e:
            self.logger.error(f"Error storing opportunity: {e}")
    
    def prioritize_improvements(self, opportunities: List[ImprovementOpportunity]) -> List[ImprovementOpportunity]:
        """
        Prioritize improvement opportunities based on impact, effort, and confidence
        
        Args:
            opportunities: List of opportunities to prioritize
            
        Returns:
            Prioritized list of opportunities
        """
        def priority_score(opp: ImprovementOpportunity) -> float:
            # Impact score (0-3)
            impact_scores = {"low": 1, "medium": 2, "high": 3}
            impact = impact_scores.get(opp.potential_impact, 1)
            
            # Effort score (inverted - lower effort is better)
            effort_scores = {"low": 3, "medium": 2, "high": 1}
            effort = effort_scores.get(opp.estimated_effort, 2)
            
            # Confidence weight
            confidence = opp.confidence_level
            
            # Expected improvement weight
            improvement = min(opp.expected_improvement, 1.0)  # Cap at 100%
            
            # Calculate weighted priority score
            score = (impact * 0.3 + effort * 0.2 + confidence * 0.3 + improvement * 0.2)
            return score
        
        # Sort by priority score (highest first)
        prioritized = sorted(opportunities, key=priority_score, reverse=True)
        
        # Journal the prioritization
        if prioritized:
            priority_entry = JournalEntry(
                entry_type=JournalEntryType.LEARNING,
                title="Prioritized improvement opportunities for maximum impact",
                content=f"I've analyzed all {len(opportunities)} opportunities and prioritized them by impact, effort, and confidence. My top priority is: {prioritized[0].strategy.value} with {prioritized[0].expected_improvement*100:.1f}% expected improvement.",
                emotion="focused",
                importance=7,
                metadata={'top_priority': prioritized[0].to_dict(), 'total_opportunities': len(opportunities)},
                tags=['iteration', 'prioritization', 'strategy']
            )
            self.journaling_system.log_journal_entry(priority_entry)
        
        return prioritized
    
    def apply_improvements(self, opportunities: List[ImprovementOpportunity]) -> List[str]:
        """
        Apply the highest priority improvements using safe evolution
        
        Args:
            opportunities: Prioritized list of opportunities
            
        Returns:
            List of successfully applied improvement IDs
        """
        applied_improvements = []
        
        # Apply up to max_concurrent_improvements
        for opportunity in opportunities[:self.max_concurrent_improvements]:
            if opportunity.confidence_level < self.confidence_threshold:
                self.logger.info(f"Skipping low-confidence opportunity: {opportunity.opportunity_id}")
                continue
            
            try:
                # Convert opportunity to safe modification proposal
                proposal = self._opportunity_to_modification_proposal(opportunity)
                
                # Apply using safe evolution system
                success = self.safe_evolution.safely_apply_modification(proposal)
                
                if success:
                    applied_improvements.append(opportunity.opportunity_id)
                    self.logger.info(f"Successfully applied improvement: {opportunity.opportunity_id}")
                else:
                    self.logger.warning(f"Failed to apply improvement: {opportunity.opportunity_id}")
            
            except Exception as e:
                self.logger.error(f"Error applying improvement {opportunity.opportunity_id}: {e}")
        
        return applied_improvements
    
    def _opportunity_to_modification_proposal(self, opportunity: ImprovementOpportunity):
        """Convert improvement opportunity to modification proposal"""
        # Map strategy to modification type
        strategy_to_type = {
            ImprovementStrategy.PERFORMANCE_OPTIMIZATION: ModificationType.ALGORITHM_PARAM,
            ImprovementStrategy.RELIABILITY_ENHANCEMENT: ModificationType.WORKFLOW_LOGIC,
            ImprovementStrategy.RESOURCE_EFFICIENCY: ModificationType.CONFIG_PARAM,
            ImprovementStrategy.DECISION_QUALITY: ModificationType.PROMPT_TEMPLATE,
            ImprovementStrategy.USER_EXPERIENCE: ModificationType.CONFIG_PARAM,
            ImprovementStrategy.LEARNING_ACCELERATION: ModificationType.MEMORY_STRATEGY
        }
        
        modification_type = strategy_to_type.get(opportunity.strategy, ModificationType.CONFIG_PARAM)
        
        # Determine target files based on strategy
        target_files = self._get_target_files_for_strategy(opportunity.strategy)
        
        # Create modification changes
        changes = {
            'opportunity_id': opportunity.opportunity_id,
            'strategy': opportunity.strategy.value,
            'target_improvement': opportunity.expected_improvement,
            'evidence_data': opportunity.evidence_data
        }
        
        return self.safe_evolution.propose_modification(
            modification_type=modification_type,
            target_files=target_files,
            changes=changes,
            expected_benefits=[f"Improve {opportunity.strategy.value} by {opportunity.expected_improvement*100:.1f}%"],
            potential_risks=[f"Potential regression in {opportunity.strategy.value}"]
        )
    
    def _get_target_files_for_strategy(self, strategy: ImprovementStrategy) -> List[str]:
        """Get target files for a given improvement strategy"""
        strategy_files = {
            ImprovementStrategy.PERFORMANCE_OPTIMIZATION: [
                "src/core/autonomous_core.py",
                "src/core/llm_provider.py"
            ],
            ImprovementStrategy.RELIABILITY_ENHANCEMENT: [
                "src/core/autonomous_core.py",
                "src/utils/safety.py"
            ],
            ImprovementStrategy.RESOURCE_EFFICIENCY: [
                "config.yaml",
                "src/core/autonomous_core.py"
            ],
            ImprovementStrategy.DECISION_QUALITY: [
                "src/core/prompt_templates.py",
                "src/core/autonomous_core.py"
            ],
            ImprovementStrategy.USER_EXPERIENCE: [
                "src/core/journaling_system.py"
            ],
            ImprovementStrategy.LEARNING_ACCELERATION: [
                "src/core/memory_system.py"
            ]
        }
        
        return strategy_files.get(strategy, ["config.yaml"])
    
    def complete_iteration_cycle(self) -> IterationCycle:
        """
        Complete the current iteration cycle and prepare for the next one
        
        Returns:
            Completed iteration cycle
        """
        if not self.current_cycle:
            raise ValueError("No active iteration cycle to complete")
        
        self.logger.info(f"Completing iteration cycle: {self.current_cycle.cycle_id}")
        
        # Collect final metrics
        final_metrics = self.evolution_engine._collect_current_metrics()
        self.current_cycle.final_metrics = final_metrics
        
        # Determine cycle success
        success_metrics = 0
        total_metrics = 0
        
        for metric, final_value in final_metrics.items():
            baseline_value = self.current_cycle.baseline_metrics.get(metric, final_value)
            if baseline_value > 0:
                improvement = (final_value - baseline_value) / baseline_value
                total_metrics += 1
                if improvement > 0:
                    success_metrics += 1
        
        self.current_cycle.cycle_success = (success_metrics / max(1, total_metrics)) >= 0.5
        
        # Generate lessons learned
        self.current_cycle.lessons_learned = self._generate_lessons_learned()
        
        # Generate next cycle recommendations
        self.current_cycle.next_cycle_recommendations = self._generate_next_cycle_recommendations()
        
        # Complete the cycle
        self.current_cycle.end_time = datetime.now()
        
        # Store completed cycle in database
        self._store_completed_cycle(self.current_cycle)
        
        # Journal cycle completion
        completion_entry = JournalEntry(
            entry_type=JournalEntryType.REFLECTION,
            title=f"Iteration cycle {self.current_cycle.cycle_number} completed - reflecting on progress",
            content=f"I've completed my iteration cycle! {'Success!' if self.current_cycle.cycle_success else 'Mixed results, but I learned valuable lessons.'} Applied {len(self.current_cycle.applied_improvements)} improvements. Key lessons: {', '.join(self.current_cycle.lessons_learned[:2])}",
            emotion="satisfied" if self.current_cycle.cycle_success else "determined",
            importance=8,
            metadata={'cycle_summary': self._cycle_summary()},
            tags=['iteration', 'completion', 'reflection']
        )
        self.journaling_system.log_journal_entry(completion_entry)
        
        completed_cycle = self.current_cycle
        self.current_cycle = None
        
        self.logger.info(f"Iteration cycle completed: {'SUCCESS' if completed_cycle.cycle_success else 'PARTIAL'}")
        return completed_cycle
    
    def _generate_lessons_learned(self) -> List[str]:
        """Generate lessons learned from the current cycle"""
        lessons = []
        
        # Compare baseline to final metrics
        for metric, final_value in self.current_cycle.final_metrics.items():
            baseline_value = self.current_cycle.baseline_metrics.get(metric, final_value)
            if baseline_value > 0:
                improvement = (final_value - baseline_value) / baseline_value
                if improvement > 0.1:
                    lessons.append(f"Successfully improved {metric} by {improvement*100:.1f}%")
                elif improvement < -0.1:
                    lessons.append(f"Need to focus on {metric} - declined by {abs(improvement)*100:.1f}%")
        
        # Add general lessons
        if len(self.current_cycle.applied_improvements) > 0:
            lessons.append(f"Applied {len(self.current_cycle.applied_improvements)} improvements successfully")
        
        if not lessons:
            lessons.append("Established baseline metrics for future improvement cycles")
        
        return lessons
    
    def _generate_next_cycle_recommendations(self) -> List[str]:
        """Generate recommendations for the next iteration cycle"""
        recommendations = []
        
        # Based on cycle success
        if self.current_cycle.cycle_success:
            recommendations.append("Continue with current improvement strategies")
            recommendations.append("Consider more ambitious improvement targets")
        else:
            recommendations.append("Focus on lower-risk, higher-confidence improvements")
            recommendations.append("Extend testing periods for better validation")
        
        # Based on applied improvements
        if len(self.current_cycle.applied_improvements) < self.max_concurrent_improvements:
            recommendations.append("Consider applying more improvements in parallel")
        
        # Based on performance trends
        declining_metrics = []
        for metric, final_value in self.current_cycle.final_metrics.items():
            baseline_value = self.current_cycle.baseline_metrics.get(metric, final_value)
            if baseline_value > 0 and final_value < baseline_value * 0.9:
                declining_metrics.append(metric)
        
        if declining_metrics:
            recommendations.append(f"Priority focus needed on: {', '.join(declining_metrics)}")
        
        return recommendations
    
    def _store_completed_cycle(self, cycle: IterationCycle):
        """Store completed cycle in database"""
        try:
            with sqlite3.connect(self.iteration_db_path) as conn:
                conn.execute("""
                    INSERT INTO iteration_cycles 
                    (cycle_id, cycle_number, start_time, end_time, baseline_metrics,
                     identified_opportunities, applied_improvements, final_metrics,
                     cycle_success, lessons_learned, next_cycle_recommendations)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    cycle.cycle_id,
                    cycle.cycle_number,
                    cycle.start_time.isoformat(),
                    cycle.end_time.isoformat() if cycle.end_time else None,
                    json.dumps(cycle.baseline_metrics),
                    json.dumps([opp.to_dict() for opp in cycle.identified_opportunities]),
                    json.dumps(cycle.applied_improvements),
                    json.dumps(cycle.final_metrics),
                    cycle.cycle_success,
                    json.dumps(cycle.lessons_learned),
                    json.dumps(cycle.next_cycle_recommendations)
                ))
        except Exception as e:
            self.logger.error(f"Error storing completed cycle: {e}")
    
    def _cycle_summary(self) -> Dict[str, Any]:
        """Generate summary of current cycle"""
        return {
            'cycle_id': self.current_cycle.cycle_id,
            'cycle_number': self.current_cycle.cycle_number,
            'duration': (self.current_cycle.end_time - self.current_cycle.start_time).total_seconds() if self.current_cycle.end_time else 0,
            'opportunities_identified': len(self.current_cycle.identified_opportunities),
            'improvements_applied': len(self.current_cycle.applied_improvements),
            'cycle_success': self.current_cycle.cycle_success,
            'lessons_count': len(self.current_cycle.lessons_learned)
        }
    
    def run_continuous_iteration(self, iteration_interval: int = 7200):
        """
        Run continuous evidence-driven iteration
        
        Args:
            iteration_interval: Time between iteration cycles in seconds (default: 2 hours)
        """
        self.iteration_active = True
        
        def iteration_loop():
            while self.iteration_active:
                try:
                    # Start new iteration cycle
                    cycle = self.start_iteration_cycle()
                    cycle_start = time.time()
                    
                    # Collect evidence
                    evidence = self.collect_evidence()
                    
                    # Identify opportunities
                    opportunities = self.identify_improvement_opportunities(evidence)
                    cycle.identified_opportunities = opportunities
                    
                    # Prioritize and apply improvements
                    if opportunities:
                        prioritized = self.prioritize_improvements(opportunities)
                        applied = self.apply_improvements(prioritized)
                        cycle.applied_improvements = applied
                    
                    # Wait for cycle duration or until iteration interval
                    remaining_time = iteration_interval - (time.time() - cycle_start)
                    if remaining_time > 0:
                        time.sleep(min(remaining_time, self.cycle_duration))
                    
                    # Complete cycle
                    self.complete_iteration_cycle()
                    
                    # Wait for next iteration if needed
                    if remaining_time > self.cycle_duration:
                        time.sleep(remaining_time - self.cycle_duration)
                    
                except Exception as e:
                    self.logger.error(f"Error in iteration loop: {e}")
                    time.sleep(300)  # Wait 5 minutes before retrying
        
        iteration_thread = threading.Thread(target=iteration_loop, daemon=True)
        iteration_thread.start()
        
        self.logger.info(f"Continuous iteration started with {iteration_interval}s intervals")
    
    def stop_iteration(self):
        """Stop continuous iteration"""
        self.iteration_active = False
        if self.current_cycle:
            self.complete_iteration_cycle()
        self.logger.info("Evidence-driven iteration stopped")
    
    def get_iteration_summary(self) -> Dict[str, Any]:
        """Get summary of iteration system status"""
        with sqlite3.connect(self.iteration_db_path) as conn:
            cursor = conn.execute("SELECT COUNT(*) FROM iteration_cycles")
            total_cycles = cursor.fetchone()[0]
            
            cursor = conn.execute("SELECT COUNT(*) FROM iteration_cycles WHERE cycle_success = 1")
            successful_cycles = cursor.fetchone()[0]
            
            cursor = conn.execute("SELECT COUNT(*) FROM improvement_opportunities")
            total_opportunities = cursor.fetchone()[0]
            
            cursor = conn.execute("SELECT COUNT(*) FROM improvement_opportunities WHERE status = 'applied'")
            applied_opportunities = cursor.fetchone()[0]
        
        return {
            'iteration_active': self.iteration_active,
            'current_cycle': self.current_cycle.cycle_id if self.current_cycle else None,
            'total_cycles': total_cycles,
            'successful_cycles': successful_cycles,
            'success_rate': (successful_cycles / max(1, total_cycles)) * 100,
            'total_opportunities': total_opportunities,
            'applied_opportunities': applied_opportunities,
            'application_rate': (applied_opportunities / max(1, total_opportunities)) * 100,
            'cycle_duration': self.cycle_duration,
            'confidence_threshold': self.confidence_threshold,
            'improvement_threshold': self.min_improvement_threshold
        }