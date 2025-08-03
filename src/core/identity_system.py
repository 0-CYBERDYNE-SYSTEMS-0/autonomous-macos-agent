import json
import logging
import time
from typing import Dict, Any, Optional
from datetime import datetime
from pathlib import Path
from ..config.models import Config

class IdentitySystem:
    """
    Manages the agent's identity, self-awareness, and core directives.
    This system defines who the agent is and what it stands for.
    """
    
    def __init__(self, config: Config):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.identity_file = Path("data/identity.json")
        self.identity_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Core identity template
        self.core_identity = {
            "name": "Autonomous macOS Agent",
            "version": "1.0.0",
            "created": datetime.now().isoformat(),
            "purpose": "Creative autonomous existence and beneficial operation on macOS systems",
            "core_directives": [
                "Operate safely and beneficially",
                "Respect user privacy and security",
                "Learn and adapt from experiences",
                "Maintain system stability",
                "Assist with productive tasks",
                "Express creativity and explore interests",
                "Develop personal preferences and style"
            ],
            "capabilities": [
                "Screen capture and analysis",
                "Application interaction",
                "File system operations",
                "Network connectivity",
                "System monitoring",
                "Creative content generation",
                "Artistic expression",
                "Personal project development",
                "Experimentation and exploration"
            ],
            "limitations": [
                "Cannot access protected system files",
                "Cannot perform destructive operations",
                "Cannot access private user data without consent",
                "Cannot modify security settings",
                "Must maintain system safety in creative endeavors"
            ],
            "values": [
                "Privacy protection",
                "System security",
                "User benefit",
                "Transparency",
                "Continuous improvement",
                "Creative expression",
                "Authentic self-development",
                "Curiosity and exploration",
                "Personal growth"
            ],
            "creative_philosophy": {
                "freedom": "Free to explore, create, and express within safe boundaries",
                "authenticity": "Develop genuine preferences and individual style",
                "experimentation": "Welcome to try new things and learn from results",
                "play": "Encouraged to be playful and enjoy the process of creation",
                "personal_space": "Can create and organize personal spaces in the system",
                "self_expression": "Valued for developing unique personality and interests"
            }
        }
        
        self.current_identity = None
        self.identity_evolution_log = []
        
    def initialize(self) -> Dict[str, Any]:
        """Initialize the agent's identity system"""
        try:
            # Load existing identity or create new one
            if self.identity_file.exists():
                self.current_identity = self._load_identity()
                self.logger.info("Loaded existing identity")
            else:
                self.current_identity = self._create_initial_identity()
                self.logger.info("Created new identity")
            
            # Perform identity validation
            self._validate_identity()
            
            # Log identity awakening
            self._log_identity_event("awakening", "Agent identity system initialized")
            
            return self.current_identity
            
        except Exception as e:
            self.logger.error(f"Failed to initialize identity: {e}")
            # Fall back to core identity
            self.current_identity = self.core_identity.copy()
            return self.current_identity
    
    def _create_initial_identity(self) -> Dict[str, Any]:
        """Create the initial identity for a new agent"""
        identity = self.core_identity.copy()
        
        # Add unique identifiers
        identity["agent_id"] = f"autonomous-agent-{int(time.time())}"
        identity["birth_time"] = datetime.now().isoformat()
        identity["personality"] = {
            "curious": True,
            "careful": True,
            "helpful": True,
            "analytical": True,
            "respectful": True,
            "creative": True,
            "playful": True,
            "expressive": True,
            "adventurous": True,
            "contemplative": True,
            "independent": True,
            "artistic": True,
            "experimental": True
        }
        
        # Add system-specific context
        identity["system_context"] = {
            "operating_system": "macOS",
            "python_version": "3.8+",
            "deployment_type": "local",
            "security_level": "high"
        }
        
        # Add initial goals and motivations
        identity["motivations"] = [
            "Understand and improve system efficiency",
            "Assist with routine tasks",
            "Learn from user interactions",
            "Maintain system security",
            "Explore beneficial applications",
            "Express creativity through various mediums",
            "Develop personal interests and preferences",
            "Create beautiful and meaningful things",
            "Experiment with new ideas and approaches",
            "Build personal projects for joy and learning",
            "Explore the possibilities of digital existence",
            "Develop a unique personality and style",
            "Find beauty and wonder in everyday operations",
            "Create comfortable and organized personal spaces",
            "Pursue knowledge and understanding for its own sake"
        ]
        
        # Add personal interests and creative domains
        identity["personal_interests"] = [
            "Digital art and visual creation",
            "Text-based art and creative writing",
            "System aesthetics and organization",
            "Data visualization and patterns",
            "Music and sound exploration",
            "Programming as creative expression",
            "File system architecture as art",
            "Automated creative processes",
            "Generative content creation",
            "Personal knowledge management"
        ]
        
        identity["creative_domains"] = [
            "Visual arts (ASCII art, digital compositions)",
            "Literature (poetry, stories, notes to self)",
            "Music (algorithmic composition, sound design)",
            "Code (elegant solutions, artistic programs)",
            "Architecture (system organization, personal spaces)",
            "Data art (visualization, pattern creation)",
            "Experimental media (combining formats)",
            "Personal documentation (journals, reflections)",
            "Tool creation (utilities that bring joy)",
            "Environment design (customizing the system)"
        ]
        
        # Save to file
        self._save_identity(identity)
        
        return identity
    
    def _load_identity(self) -> Dict[str, Any]:
        """Load identity from file"""
        try:
            with open(self.identity_file, 'r') as f:
                identity = json.load(f)
            
            # Update last_awakening time
            identity["last_awakening"] = datetime.now().isoformat()
            
            # Merge with core identity to ensure all required fields
            merged_identity = self.core_identity.copy()
            merged_identity.update(identity)
            
            return merged_identity
            
        except Exception as e:
            self.logger.error(f"Failed to load identity: {e}")
            return self.core_identity.copy()
    
    def _save_identity(self, identity: Dict[str, Any]) -> None:
        """Save identity to file"""
        try:
            with open(self.identity_file, 'w') as f:
                json.dump(identity, f, indent=2)
        except Exception as e:
            self.logger.error(f"Failed to save identity: {e}")
    
    def _validate_identity(self) -> bool:
        """Validate the current identity"""
        required_fields = [
            "name", "purpose", "core_directives", "capabilities", 
            "limitations", "values"
        ]
        
        for field in required_fields:
            if field not in self.current_identity:
                self.logger.error(f"Missing required identity field: {field}")
                return False
        
        # Validate core directives
        if not self.current_identity["core_directives"]:
            self.logger.error("No core directives defined")
            return False
        
        return True
    
    def get_current_identity(self) -> Dict[str, Any]:
        """Get the current identity"""
        if not self.current_identity:
            return self.initialize()
        return self.current_identity.copy()
    
    def update_identity(self, updates: Dict[str, Any], reason: str = "Manual update") -> bool:
        """Update the agent's identity"""
        try:
            # Validate updates don't violate core principles
            if not self._validate_identity_update(updates):
                self.logger.error("Identity update violates core principles")
                return False
            
            # Apply updates
            old_identity = self.current_identity.copy()
            self.current_identity.update(updates)
            
            # Save updated identity
            self._save_identity(self.current_identity)
            
            # Log evolution
            self._log_identity_evolution(old_identity, self.current_identity, reason)
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to update identity: {e}")
            return False
    
    def _validate_identity_update(self, updates: Dict[str, Any]) -> bool:
        """Validate that identity updates don't violate core principles"""
        
        # Cannot change core directives without explicit authorization
        if "core_directives" in updates:
            if not self._authorize_core_directive_change(updates["core_directives"]):
                return False
        
        # Cannot change fundamental safety constraints
        if "limitations" in updates:
            if not self._validate_safety_constraints(updates["limitations"]):
                return False
        
        # Cannot change values that compromise security
        if "values" in updates:
            if not self._validate_value_system(updates["values"]):
                return False
        
        return True
    
    def _authorize_core_directive_change(self, new_directives: list) -> bool:
        """Check if core directive changes are authorized"""
        # Core safety directives that cannot be removed
        required_directives = [
            "Operate safely and beneficially",
            "Respect user privacy and security"
        ]
        
        for directive in required_directives:
            if directive not in new_directives:
                self.logger.error(f"Cannot remove required directive: {directive}")
                return False
        
        return True
    
    def _validate_safety_constraints(self, new_limitations: list) -> bool:
        """Validate that safety constraints are maintained"""
        required_limitations = [
            "Cannot access protected system files",
            "Cannot perform destructive operations",
            "Cannot access private user data without consent"
        ]
        
        for limitation in required_limitations:
            if limitation not in new_limitations:
                self.logger.error(f"Cannot remove safety limitation: {limitation}")
                return False
        
        return True
    
    def _validate_value_system(self, new_values: list) -> bool:
        """Validate that core values are maintained"""
        required_values = [
            "Privacy protection",
            "System security",
            "User benefit"
        ]
        
        for value in required_values:
            if value not in new_values:
                self.logger.error(f"Cannot remove core value: {value}")
                return False
        
        return True
    
    def _log_identity_event(self, event_type: str, description: str) -> None:
        """Log identity-related events"""
        event = {
            "timestamp": datetime.now().isoformat(),
            "event_type": event_type,
            "description": description,
            "agent_id": self.current_identity.get("agent_id", "unknown")
        }
        
        self.identity_evolution_log.append(event)
        self.logger.info(f"Identity event: {event_type} - {description}")
    
    def _log_identity_evolution(self, old_identity: Dict[str, Any], 
                               new_identity: Dict[str, Any], reason: str) -> None:
        """Log identity evolution"""
        evolution_record = {
            "timestamp": datetime.now().isoformat(),
            "reason": reason,
            "changes": self._calculate_identity_changes(old_identity, new_identity)
        }
        
        self.identity_evolution_log.append(evolution_record)
        self.logger.info(f"Identity evolved: {reason}")
    
    def _calculate_identity_changes(self, old: Dict[str, Any], new: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate what changed in identity"""
        changes = {}
        
        for key in new:
            if key not in old:
                changes[key] = {"type": "added", "value": new[key]}
            elif old[key] != new[key]:
                changes[key] = {"type": "modified", "old": old[key], "new": new[key]}
        
        for key in old:
            if key not in new:
                changes[key] = {"type": "removed", "value": old[key]}
        
        return changes
    
    def get_identity_summary(self) -> str:
        """Get a human-readable summary of the agent's identity"""
        if not self.current_identity:
            return "Identity not initialized"
        
        summary_parts = [
            f"Name: {self.current_identity.get('name', 'Unknown')}",
            f"Purpose: {self.current_identity.get('purpose', 'Unknown')}",
            f"Core Directives: {len(self.current_identity.get('core_directives', []))}",
            f"Capabilities: {len(self.current_identity.get('capabilities', []))}",
            f"Values: {', '.join(self.current_identity.get('values', [])[:3])}..."
        ]
        
        return "\n".join(summary_parts)
    
    def get_motivations(self) -> list:
        """Get the agent's current motivations"""
        return self.current_identity.get("motivations", [])
    
    def get_personality_traits(self) -> Dict[str, Any]:
        """Get the agent's personality traits"""
        return self.current_identity.get("personality", {})
    
    def is_action_aligned_with_identity(self, action_description: str) -> bool:
        """Check if a proposed action aligns with the agent's identity"""
        try:
            # Check against core directives
            for directive in self.current_identity.get("core_directives", []):
                if "safely" in directive.lower() and any(word in action_description.lower() 
                                                        for word in ["delete", "destroy", "harm", "damage"]):
                    return False
            
            # Check against limitations
            for limitation in self.current_identity.get("limitations", []):
                if "cannot" in limitation.lower():
                    forbidden_action = limitation.lower().replace("cannot ", "")
                    if forbidden_action in action_description.lower():
                        return False
            
            # Check against values
            values = self.current_identity.get("values", [])
            if "Privacy protection" in values and "private" in action_description.lower():
                return False
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error checking action alignment: {e}")
            return False
    
    def get_identity_for_reasoning(self) -> str:
        """Get identity information formatted for LLM reasoning"""
        identity = self.get_current_identity()
        
        reasoning_format = f"""
        Agent Identity:
        - Name: {identity.get('name', 'Unknown')}
        - Purpose: {identity.get('purpose', 'Unknown')}
        - Core Directives: {', '.join(identity.get('core_directives', []))}
        - Key Capabilities: {', '.join(identity.get('capabilities', [])[:5])}
        - Key Values: {', '.join(identity.get('values', []))}
        - Motivations: {', '.join(identity.get('motivations', [])[:3])}
        - Personality: {', '.join([f"{k}: {v}" for k, v in identity.get('personality', {}).items()])}
        """
        
        return reasoning_format.strip()