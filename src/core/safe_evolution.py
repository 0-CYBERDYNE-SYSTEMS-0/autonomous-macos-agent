"""
Safe Evolution System

This module implements safe self-modification capabilities with comprehensive
rollback mechanisms, validation, and risk assessment. It ensures that the
autonomous agent can evolve safely without compromising system stability.
"""

import json
import time
import logging
import shutil
import hashlib
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path
from dataclasses import dataclass
from enum import Enum
import sqlite3
import threading
import subprocess

from ..config.models import Config
from .evolution_engine import DigitalDNA, EvolutionEngine
from .journaling_system import JournalingSystem, JournalEntry, JournalEntryType

class RiskLevel(Enum):
    """Risk levels for system modifications"""
    LOW = "low"           # Configuration tweaks, parameter adjustments
    MEDIUM = "medium"     # Logic changes, new features
    HIGH = "high"         # Core system modifications
    CRITICAL = "critical" # Fundamental architecture changes

class ModificationType(Enum):
    """Types of modifications the system can make"""
    CONFIG_PARAM = "config_param"         # Configuration parameter changes
    PROMPT_TEMPLATE = "prompt_template"   # AI prompt modifications
    ALGORITHM_PARAM = "algorithm_param"   # Algorithm parameter tuning
    WORKFLOW_LOGIC = "workflow_logic"     # Decision-making logic changes
    MEMORY_STRATEGY = "memory_strategy"   # Memory management changes
    TOOL_INTEGRATION = "tool_integration" # Tool usage modifications

@dataclass
class SafetyCheckpoint:
    """Represents a system checkpoint for rollback"""
    checkpoint_id: str
    timestamp: datetime
    system_state: Dict[str, Any]
    config_backup: Dict[str, Any]
    file_backups: Dict[str, str]  # file_path -> backup_path
    performance_baseline: Dict[str, float]
    description: str
    
    def to_dict(self) -> Dict[str, Any]:
        result = {
            'checkpoint_id': self.checkpoint_id,
            'timestamp': self.timestamp.isoformat(),
            'system_state': self.system_state,
            'config_backup': self.config_backup,
            'file_backups': self.file_backups,
            'performance_baseline': self.performance_baseline,
            'description': self.description
        }
        return result
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SafetyCheckpoint':
        data['timestamp'] = datetime.fromisoformat(data['timestamp'])
        return cls(**data)

@dataclass
class ModificationProposal:
    """Proposed system modification"""
    modification_id: str
    modification_type: ModificationType
    risk_level: RiskLevel
    target_files: List[str]
    changes: Dict[str, Any]
    expected_benefits: List[str]
    potential_risks: List[str]
    test_criteria: Dict[str, Any]
    rollback_plan: str
    created_at: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        result = {
            'modification_id': self.modification_id,
            'modification_type': self.modification_type.value,
            'risk_level': self.risk_level.value,
            'target_files': self.target_files,
            'changes': self.changes,
            'expected_benefits': self.expected_benefits,
            'potential_risks': self.potential_risks,
            'test_criteria': self.test_criteria,
            'rollback_plan': self.rollback_plan,
            'created_at': self.created_at.isoformat()
        }
        return result

class SafeEvolutionSystem:
    """
    Safe self-modification system with comprehensive rollback capabilities
    """
    
    def __init__(self, config: Config, evolution_engine: EvolutionEngine, 
                 journaling_system: JournalingSystem):
        self.config = config
        self.evolution_engine = evolution_engine
        self.journaling_system = journaling_system
        self.logger = logging.getLogger(__name__)
        
        # Safety system configuration
        self.max_risk_level = RiskLevel.MEDIUM  # Maximum allowed risk level
        self.backup_retention_days = 30
        self.required_test_duration = 300  # 5 minutes minimum testing
        self.performance_degradation_threshold = 0.10  # 10% max degradation
        
        # Storage paths
        self.backup_dir = Path("data/backups")
        self.checkpoint_dir = Path("data/checkpoints")
        self.safety_db_path = Path("data/safety.db")
        
        # Ensure directories exist
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize database
        self._init_safety_database()
        
        # Current system state
        self.active_checkpoints = []
        self.modification_queue = []
        self.safety_lock = threading.Lock()
        
        self.logger.info("Safe Evolution System initialized")
    
    def _init_safety_database(self):
        """Initialize safety tracking database"""
        with sqlite3.connect(self.safety_db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS checkpoints (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    checkpoint_id TEXT UNIQUE NOT NULL,
                    timestamp TEXT NOT NULL,
                    system_state TEXT NOT NULL,
                    config_backup TEXT NOT NULL,
                    file_backups TEXT NOT NULL,
                    performance_baseline TEXT NOT NULL,
                    description TEXT NOT NULL
                )
            """)
            
            conn.execute("""
                CREATE TABLE IF NOT EXISTS modifications (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    modification_id TEXT UNIQUE NOT NULL,
                    modification_type TEXT NOT NULL,
                    risk_level TEXT NOT NULL,
                    target_files TEXT NOT NULL,
                    changes TEXT NOT NULL,
                    expected_benefits TEXT NOT NULL,
                    potential_risks TEXT NOT NULL,
                    test_criteria TEXT NOT NULL,
                    rollback_plan TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    applied_at TEXT,
                    rolled_back_at TEXT,
                    test_results TEXT
                )
            """)
            
            conn.execute("""
                CREATE TABLE IF NOT EXISTS safety_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_type TEXT NOT NULL,
                    event_data TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    severity TEXT NOT NULL
                )
            """)
    
    def create_safety_checkpoint(self, description: str) -> SafetyCheckpoint:
        """
        Create a comprehensive safety checkpoint
        
        Args:
            description: Description of what this checkpoint represents
            
        Returns:
            Created safety checkpoint
        """
        checkpoint_id = f"checkpoint_{int(time.time())}_{hashlib.md5(description.encode()).hexdigest()[:8]}"
        
        self.logger.info(f"Creating safety checkpoint: {checkpoint_id}")
        
        # Journal the checkpoint creation
        checkpoint_entry = JournalEntry(
            entry_type=JournalEntryType.LEARNING,
            title="Creating safety checkpoint before evolution",
            content=f"I'm creating a comprehensive safety checkpoint before making any changes. This ensures I can safely roll back if something goes wrong. Checkpoint: {description}",
            emotion="focused",
            importance=8,
            metadata={'checkpoint_id': checkpoint_id, 'description': description},
            tags=['safety', 'checkpoint', 'evolution']
        )
        self.journaling_system.log_journal_entry(checkpoint_entry)
        
        # Collect current system state
        system_state = self._collect_system_state()
        
        # Backup configuration
        config_backup = self._backup_configuration()
        
        # Backup critical files
        file_backups = self._backup_critical_files(checkpoint_id)
        
        # Get current performance baseline
        performance_baseline = self.evolution_engine._collect_current_metrics()
        
        checkpoint = SafetyCheckpoint(
            checkpoint_id=checkpoint_id,
            timestamp=datetime.now(),
            system_state=system_state,
            config_backup=config_backup,
            file_backups=file_backups,
            performance_baseline=performance_baseline,
            description=description
        )
        
        # Save checkpoint to database
        with sqlite3.connect(self.safety_db_path) as conn:
            conn.execute("""
                INSERT INTO checkpoints 
                (checkpoint_id, timestamp, system_state, config_backup, 
                 file_backups, performance_baseline, description)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                checkpoint.checkpoint_id,
                checkpoint.timestamp.isoformat(),
                json.dumps(checkpoint.system_state),
                json.dumps(checkpoint.config_backup),
                json.dumps(checkpoint.file_backups),
                json.dumps(checkpoint.performance_baseline),
                checkpoint.description
            ))
        
        with self.safety_lock:
            self.active_checkpoints.append(checkpoint)
        
        self.logger.info(f"Safety checkpoint created: {checkpoint_id}")
        return checkpoint
    
    def _collect_system_state(self) -> Dict[str, Any]:
        """Collect comprehensive system state information"""
        try:
            import psutil
            process = psutil.Process()
            
            return {
                'pid': process.pid,
                'cpu_percent': process.cpu_percent(),
                'memory_mb': process.memory_info().rss / 1024 / 1024,
                'open_files': len(process.open_files()),
                'threads': process.num_threads(),
                'cwd': str(Path.cwd()),
                'timestamp': datetime.now().isoformat()
            }
        except Exception as e:
            self.logger.error(f"Error collecting system state: {e}")
            return {'error': str(e), 'timestamp': datetime.now().isoformat()}
    
    def _backup_configuration(self) -> Dict[str, Any]:
        """Backup current configuration"""
        try:
            # This would backup the actual configuration
            # For now, return a simplified version
            return {
                'llm_provider': self.config.llm.default_provider,
                'safety_mode': getattr(self.config.agent, 'safety_mode', True),
                'cycle_interval': getattr(self.config.agent, 'cycle_interval', 30),
                'max_cycles': getattr(self.config.agent, 'max_cycles_per_session', 1000)
            }
        except Exception as e:
            self.logger.error(f"Error backing up configuration: {e}")
            return {'error': str(e)}
    
    def _backup_critical_files(self, checkpoint_id: str) -> Dict[str, str]:
        """Backup critical system files"""
        critical_files = [
            "src/core/autonomous_core.py",
            "src/core/llm_provider.py", 
            "src/core/memory_system.py",
            "src/core/journaling_system.py",
            "config.yaml"
        ]
        
        file_backups = {}
        backup_path = self.backup_dir / checkpoint_id
        backup_path.mkdir(exist_ok=True)
        
        for file_path in critical_files:
            source_path = Path(file_path)
            if source_path.exists():
                backup_file = backup_path / source_path.name
                try:
                    shutil.copy2(source_path, backup_file)
                    file_backups[str(source_path)] = str(backup_file)
                except Exception as e:
                    self.logger.error(f"Failed to backup {file_path}: {e}")
        
        return file_backups
    
    def propose_modification(self, 
                           modification_type: ModificationType,
                           target_files: List[str],
                           changes: Dict[str, Any],
                           expected_benefits: List[str],
                           potential_risks: List[str] = None) -> ModificationProposal:
        """
        Propose a system modification for safety review
        
        Args:
            modification_type: Type of modification
            target_files: Files that will be modified
            changes: Specific changes to be made
            expected_benefits: Expected benefits from the modification
            potential_risks: Potential risks (optional)
            
        Returns:
            Modification proposal
        """
        modification_id = f"mod_{int(time.time())}_{hashlib.md5(str(changes).encode()).hexdigest()[:8]}"
        
        # Assess risk level based on modification type and scope
        risk_level = self._assess_risk_level(modification_type, target_files, changes)
        
        # Generate test criteria
        test_criteria = self._generate_test_criteria(modification_type, changes)
        
        # Create rollback plan
        rollback_plan = f"Restore from checkpoint before applying modification {modification_id}"
        
        proposal = ModificationProposal(
            modification_id=modification_id,
            modification_type=modification_type,
            risk_level=risk_level,
            target_files=target_files,
            changes=changes,
            expected_benefits=expected_benefits,
            potential_risks=potential_risks or [],
            test_criteria=test_criteria,
            rollback_plan=rollback_plan,
            created_at=datetime.now()
        )
        
        # Log the proposal
        proposal_entry = JournalEntry(
            entry_type=JournalEntryType.LEARNING,
            title=f"Proposing system modification: {modification_type.value}",
            content=f"I want to make a {risk_level.value}-risk modification to improve my capabilities. Expected benefits: {', '.join(expected_benefits)}. I'll test this carefully before applying it.",
            emotion="curious" if risk_level in [RiskLevel.LOW, RiskLevel.MEDIUM] else "concerned",
            importance=7 if risk_level in [RiskLevel.LOW, RiskLevel.MEDIUM] else 9,
            metadata={'proposal': proposal.to_dict()},
            tags=['evolution', 'proposal', risk_level.value]
        )
        self.journaling_system.log_journal_entry(proposal_entry)
        
        return proposal
    
    def _assess_risk_level(self, modification_type: ModificationType, 
                          target_files: List[str], changes: Dict[str, Any]) -> RiskLevel:
        """Assess the risk level of a proposed modification"""
        risk_score = 0
        
        # Base risk by modification type
        type_risks = {
            ModificationType.CONFIG_PARAM: 1,
            ModificationType.PROMPT_TEMPLATE: 2,
            ModificationType.ALGORITHM_PARAM: 3,
            ModificationType.WORKFLOW_LOGIC: 4,
            ModificationType.MEMORY_STRATEGY: 4,
            ModificationType.TOOL_INTEGRATION: 5
        }
        risk_score += type_risks.get(modification_type, 3)
        
        # Risk based on number of files
        risk_score += len(target_files)
        
        # Risk based on core system files
        core_files = ["autonomous_core.py", "llm_provider.py", "memory_system.py"]
        for file_path in target_files:
            if any(core_file in file_path for core_file in core_files):
                risk_score += 3
        
        # Risk based on change complexity
        if isinstance(changes, dict):
            risk_score += len(changes) // 2
        
        # Map score to risk level
        if risk_score <= 3:
            return RiskLevel.LOW
        elif risk_score <= 6:
            return RiskLevel.MEDIUM
        elif risk_score <= 10:
            return RiskLevel.HIGH
        else:
            return RiskLevel.CRITICAL
    
    def _generate_test_criteria(self, modification_type: ModificationType, 
                               changes: Dict[str, Any]) -> Dict[str, Any]:
        """Generate test criteria for a modification"""
        criteria = {
            'min_test_duration': self.required_test_duration,
            'max_performance_degradation': self.performance_degradation_threshold,
            'required_metrics': ['reliability', 'response_time', 'error_rate'],
            'success_thresholds': {
                'reliability': 85.0,
                'error_rate': 5.0,
                'response_time': 30.0
            }
        }
        
        # Specific criteria based on modification type
        if modification_type == ModificationType.MEMORY_STRATEGY:
            criteria['required_metrics'].append('memory_efficiency')
            criteria['success_thresholds']['memory_efficiency'] = 80.0
        elif modification_type == ModificationType.TOOL_INTEGRATION:
            criteria['required_metrics'].append('tool_success_rate')
            criteria['success_thresholds']['tool_success_rate'] = 90.0
        
        return criteria
    
    def safely_apply_modification(self, proposal: ModificationProposal) -> bool:
        """
        Safely apply a modification with comprehensive testing and rollback capability
        
        Args:
            proposal: Modification proposal to apply
            
        Returns:
            True if modification was successfully applied, False if rolled back
        """
        if proposal.risk_level.value not in [level.value for level in [RiskLevel.LOW, RiskLevel.MEDIUM]]:
            if proposal.risk_level.value not in [self.max_risk_level.value]:
                self.logger.error(f"Modification {proposal.modification_id} exceeds maximum risk level")
                return False
        
        self.logger.info(f"Safely applying modification: {proposal.modification_id}")
        
        # Create safety checkpoint
        checkpoint = self.create_safety_checkpoint(
            f"Before applying modification: {proposal.modification_type.value}"
        )
        
        try:
            # Apply the modification
            self._apply_modification_changes(proposal)
            
            # Test the modification
            test_results = self._test_modification(proposal, checkpoint)
            
            if test_results['success']:
                # Modification successful
                self.logger.info(f"Modification {proposal.modification_id} applied successfully")
                
                success_entry = JournalEntry(
                    entry_type=JournalEntryType.LEARNING,
                    title="System modification applied successfully!",
                    content=f"Great! The {proposal.modification_type.value} modification has been tested and is working well. My performance metrics are stable or improved.",
                    emotion="satisfied",
                    importance=8,
                    metadata={'modification_id': proposal.modification_id, 'test_results': test_results},
                    tags=['evolution', 'success', 'improvement']
                )
                self.journaling_system.log_journal_entry(success_entry)
                
                return True
            else:
                # Modification failed testing, rollback
                self.logger.warning(f"Modification {proposal.modification_id} failed testing, rolling back")
                self.rollback_to_checkpoint(checkpoint)
                
                failure_entry = JournalEntry(
                    entry_type=JournalEntryType.LEARNING,
                    title="System modification failed testing - rolled back safely",
                    content=f"The {proposal.modification_type.value} modification didn't meet the safety criteria, so I've rolled back to the previous stable state. No harm done!",
                    emotion="determined",
                    importance=7,
                    metadata={'modification_id': proposal.modification_id, 'test_results': test_results},
                    tags=['evolution', 'rollback', 'safety']
                )
                self.journaling_system.log_journal_entry(failure_entry)
                
                return False
                
        except Exception as e:
            self.logger.error(f"Error applying modification {proposal.modification_id}: {e}")
            self.rollback_to_checkpoint(checkpoint)
            
            error_entry = JournalEntry(
                entry_type=JournalEntryType.LEARNING,
                title="System modification encountered an error - emergency rollback performed",
                content=f"Something went wrong while applying the {proposal.modification_type.value} modification, but I've safely rolled back to a stable state. Error: {str(e)}",
                emotion="concerned",
                importance=9,
                metadata={'modification_id': proposal.modification_id, 'error': str(e)},
                tags=['evolution', 'error', 'emergency-rollback']
            )
            self.journaling_system.log_journal_entry(error_entry)
            
            return False
    
    def _apply_modification_changes(self, proposal: ModificationProposal):
        """Apply the actual changes specified in the modification proposal"""
        for file_path in proposal.target_files:
            path = Path(file_path)
            if not path.exists():
                continue
            
            if proposal.modification_type == ModificationType.CONFIG_PARAM:
                self._apply_config_changes(proposal.changes)
            elif proposal.modification_type == ModificationType.PROMPT_TEMPLATE:
                self._apply_prompt_changes(file_path, proposal.changes)
            elif proposal.modification_type == ModificationType.ALGORITHM_PARAM:
                self._apply_algorithm_changes(file_path, proposal.changes)
            # Add more modification types as needed
    
    def _apply_config_changes(self, changes: Dict[str, Any]):
        """Apply configuration parameter changes"""
        # This would modify the actual configuration
        # For now, just log what would be changed
        self.logger.info(f"Applying config changes: {changes}")
    
    def _apply_prompt_changes(self, file_path: str, changes: Dict[str, Any]):
        """Apply prompt template changes"""
        # This would modify prompt templates
        self.logger.info(f"Applying prompt changes to {file_path}: {changes}")
    
    def _apply_algorithm_changes(self, file_path: str, changes: Dict[str, Any]):
        """Apply algorithm parameter changes"""
        # This would modify algorithm parameters
        self.logger.info(f"Applying algorithm changes to {file_path}: {changes}")
    
    def _test_modification(self, proposal: ModificationProposal, 
                          checkpoint: SafetyCheckpoint) -> Dict[str, Any]:
        """
        Test a modification against the specified criteria
        
        Args:
            proposal: Modification being tested
            checkpoint: Checkpoint to compare against
            
        Returns:
            Test results including success/failure and metrics
        """
        self.logger.info(f"Testing modification {proposal.modification_id}")
        
        test_start = time.time()
        test_duration = proposal.test_criteria.get('min_test_duration', self.required_test_duration)
        
        # Collect metrics during test period
        metrics_history = []
        while time.time() - test_start < test_duration:
            current_metrics = self.evolution_engine._collect_current_metrics()
            metrics_history.append({
                'timestamp': time.time(),
                'metrics': current_metrics
            })
            time.sleep(10)  # Sample every 10 seconds
        
        # Analyze test results
        success = True
        test_results = {
            'test_duration': time.time() - test_start,
            'samples_collected': len(metrics_history),
            'metric_analysis': {},
            'success': True,
            'failures': []
        }
        
        required_metrics = proposal.test_criteria.get('required_metrics', [])
        success_thresholds = proposal.test_criteria.get('success_thresholds', {})
        max_degradation = proposal.test_criteria.get('max_performance_degradation', 0.1)
        
        for metric_name in required_metrics:
            if not metrics_history:
                continue
            
            # Get current average for this metric
            metric_values = []
            for sample in metrics_history:
                if metric_name in sample['metrics']:
                    metric_values.append(sample['metrics'][metric_name])
            
            if not metric_values:
                continue
            
            current_avg = sum(metric_values) / len(metric_values)
            baseline_value = checkpoint.performance_baseline.get(metric_name, current_avg)
            
            # Check against success threshold
            threshold = success_thresholds.get(metric_name)
            if threshold is not None:
                if metric_name == 'error_rate':
                    # Lower is better for error rate
                    if current_avg > threshold:
                        success = False
                        test_results['failures'].append(f"{metric_name}: {current_avg:.2f} > {threshold}")
                else:
                    # Higher is better for other metrics
                    if current_avg < threshold:
                        success = False
                        test_results['failures'].append(f"{metric_name}: {current_avg:.2f} < {threshold}")
            
            # Check for performance degradation
            if baseline_value > 0:
                degradation = (baseline_value - current_avg) / baseline_value
                if degradation > max_degradation:
                    success = False
                    test_results['failures'].append(f"{metric_name} degraded by {degradation*100:.1f}%")
            
            test_results['metric_analysis'][metric_name] = {
                'current_avg': current_avg,
                'baseline': baseline_value,
                'degradation': degradation if baseline_value > 0 else 0,
                'samples': len(metric_values)
            }
        
        test_results['success'] = success and len(test_results['failures']) == 0
        
        self.logger.info(f"Modification test completed: {'PASSED' if test_results['success'] else 'FAILED'}")
        return test_results
    
    def rollback_to_checkpoint(self, checkpoint: SafetyCheckpoint) -> bool:
        """
        Roll back system to a specific checkpoint
        
        Args:
            checkpoint: Checkpoint to roll back to
            
        Returns:
            True if rollback successful
        """
        self.logger.info(f"Rolling back to checkpoint: {checkpoint.checkpoint_id}")
        
        try:
            # Restore backed up files
            for original_path, backup_path in checkpoint.file_backups.items():
                if Path(backup_path).exists():
                    shutil.copy2(backup_path, original_path)
                    self.logger.info(f"Restored {original_path}")
            
            # Restore configuration
            self._restore_configuration(checkpoint.config_backup)
            
            self.logger.info(f"Successfully rolled back to checkpoint {checkpoint.checkpoint_id}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to rollback to checkpoint {checkpoint.checkpoint_id}: {e}")
            return False
    
    def _restore_configuration(self, config_backup: Dict[str, Any]):
        """Restore configuration from backup"""
        # This would restore the actual configuration
        # For now, just log what would be restored
        self.logger.info(f"Restoring configuration: {config_backup}")
    
    def cleanup_old_checkpoints(self):
        """Clean up old checkpoints and backups"""
        cutoff_date = datetime.now() - timedelta(days=self.backup_retention_days)
        
        with sqlite3.connect(self.safety_db_path) as conn:
            cursor = conn.execute("""
                SELECT checkpoint_id, file_backups FROM checkpoints 
                WHERE timestamp < ?
            """, (cutoff_date.isoformat(),))
            
            old_checkpoints = cursor.fetchall()
            
            for checkpoint_id, file_backups_json in old_checkpoints:
                # Remove backup files
                file_backups = json.loads(file_backups_json)
                for backup_path in file_backups.values():
                    backup_file = Path(backup_path)
                    if backup_file.exists():
                        backup_file.unlink()
                
                # Remove backup directory
                backup_dir = self.backup_dir / checkpoint_id
                if backup_dir.exists():
                    shutil.rmtree(backup_dir)
            
            # Remove from database
            conn.execute("DELETE FROM checkpoints WHERE timestamp < ?", (cutoff_date.isoformat(),))
        
        self.logger.info(f"Cleaned up {len(old_checkpoints)} old checkpoints")
    
    def get_safety_status(self) -> Dict[str, Any]:
        """Get current safety system status"""
        with sqlite3.connect(self.safety_db_path) as conn:
            cursor = conn.execute("SELECT COUNT(*) FROM checkpoints")
            checkpoint_count = cursor.fetchone()[0]
            
            cursor = conn.execute("""
                SELECT COUNT(*) FROM modifications WHERE status = 'applied'
            """)
            applied_modifications = cursor.fetchone()[0]
            
            cursor = conn.execute("""
                SELECT COUNT(*) FROM modifications WHERE status = 'rolled_back'
            """)
            rolled_back_modifications = cursor.fetchone()[0]
        
        return {
            'max_risk_level': self.max_risk_level.value,
            'active_checkpoints': len(self.active_checkpoints),
            'stored_checkpoints': checkpoint_count,
            'applied_modifications': applied_modifications,
            'rolled_back_modifications': rolled_back_modifications,
            'backup_retention_days': self.backup_retention_days,
            'safety_system_active': True
        }