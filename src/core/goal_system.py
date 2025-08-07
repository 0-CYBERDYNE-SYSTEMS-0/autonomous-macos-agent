import json
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from pathlib import Path
import uuid
from ..config.models import Config
from .llm_provider import LLMProvider

class GoalSystem:
    """
    Manages autonomous goal generation, tracking, and evolution for the agent.
    This system allows the agent to set its own objectives and pursue them independently.
    """
    
    def __init__(self, config: Config):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.llm_provider = LLMProvider(config)
        
        # Goal storage
        self.goals_file = Path("data/goals.json")
        self.goals_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Prosperity-focused goal templates with concrete actions
        self.goal_templates = {
            'wealth_creation': [
                {
                    "title": "Market Analysis & Opportunity Identification",
                    "description": "Research and identify profitable market opportunities and trends",
                    "concrete_actions": [
                        "Take screenshot of current market data sources",
                        "Use web research to analyze cryptocurrency trends",
                        "Create todo list of top 5 opportunities discovered",
                        "Document findings with specific revenue potential"
                    ],
                    "success_criteria": "Identified 3+ actionable opportunities with >$1K potential",
                    "category": "research",
                    "priority": "high"
                },
                {
                    "title": "Business Process Automation Development",
                    "description": "Create automated systems that generate passive income",
                    "concrete_actions": [
                        "Identify repetitive tasks suitable for automation",
                        "Research automation tools and platforms",
                        "Create prototype automation workflow",
                        "Test and refine automation system"
                    ],
                    "success_criteria": "Deployed 1+ automation that saves 2+ hours daily",
                    "category": "automation",
                    "priority": "high"
                }
            ],
            'system_optimization': [
                {
                    "title": "Productivity System Enhancement",
                    "description": "Optimize personal/business systems for maximum efficiency",
                    "concrete_actions": [
                        "Audit current productivity tools and workflows",
                        "Identify bottlenecks and inefficiencies",
                        "Implement optimization improvements",
                        "Measure performance gains"
                    ],
                    "success_criteria": "Achieved 25% improvement in key productivity metrics",
                    "category": "optimization",
                    "priority": "medium"
                }
            ],
            'market_research': [
                {
                    "title": "Competitive Intelligence Gathering",
                    "description": "Analyze competitors and market positioning for strategic advantage",
                    "concrete_actions": [
                        "Screenshot competitor websites and pricing",
                        "Research market trends and customer feedback",
                        "Create competitive analysis document",
                        "Identify differentiation opportunities"
                    ],
                    "success_criteria": "Comprehensive competitive analysis with actionable insights",
                    "category": "research", 
                    "priority": "medium"
                }
            ]
        }
        
        # Goal priorities
        self.goal_priorities = {
            'critical': 1,
            'high': 2,
            'normal': 3,
            'low': 4,
            'background': 5
        }
        
        self.logger.info("Goal system initialized")
    
    def generate_initial_goals(self, identity: Dict[str, Any], 
                             environment: Dict[str, Any], 
                             memory: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate initial goals for the agent based on its identity and environment"""
        try:
            # Generate prosperity-focused goals from concrete templates
            initial_goals = []
            
            # Start with high-priority wealth creation goals
            for goal_template in self.goal_templates['wealth_creation']:
                goal = self._create_goal_from_concrete_template(goal_template)
                if goal:
                    initial_goals.append(goal)
            
            # Add one system optimization goal
            if self.goal_templates['system_optimization']:
                goal = self._create_goal_from_concrete_template(self.goal_templates['system_optimization'][0])
                if goal:
                    initial_goals.append(goal)
            
            # Add market research goal
            if self.goal_templates['market_research']:
                goal = self._create_goal_from_concrete_template(self.goal_templates['market_research'][0])
                if goal:
                    initial_goals.append(goal)
            
            return initial_goals[:4]  # Limit to 4 initial goals for focus
            
        except Exception as e:
            self.logger.error(f"Failed to generate initial goals: {e}")
            return self._generate_fallback_goals()
    
    def _create_goal_from_concrete_template(self, goal_template: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Create a goal from a concrete template with actionable steps"""
        try:
            import uuid
            from datetime import datetime
            
            goal = {
                'id': str(uuid.uuid4()),
                'title': goal_template['title'],
                'description': goal_template['description'],
                'category': goal_template['category'],
                'priority': goal_template['priority'],
                'status': 'active',
                'progress': 0,
                'created_at': datetime.now().isoformat(),
                'updated_at': datetime.now().isoformat(),
                'success_criteria': goal_template['success_criteria'],
                'concrete_actions': goal_template['concrete_actions'],
                'current_action_index': 0,
                'actions_completed': [],
                'actions_taken': [],
                'obstacles': [],
                'learnings': []
            }
            
            return goal
            
        except Exception as e:
            self.logger.error(f"Failed to create goal from concrete template: {e}")
            return None

    def _generate_fallback_goals(self) -> List[Dict[str, Any]]:
        """Generate simple fallback goals if templates fail"""
        try:
            # Simple fallback goals focused on prosperity
            fallback_goals = [
                {
                    'id': str(uuid.uuid4()),
                    'title': 'Market Research and Analysis',
                    'description': 'Research current market trends and identify opportunities',
                    'category': 'research',
                    'priority': 'high',
                    'status': 'active',
                    'progress': 0,
                    'success_criteria': 'Complete market analysis report',
                    'concrete_actions': ['Take screenshot of market data', 'Research trends'],
                    'actions_taken': []
                }
            ]
            return fallback_goals
            
        except Exception as e:
            self.logger.error(f"Failed to generate fallback goals: {e}")
            return []
    
    
    
    def _create_goal_object(self, goal_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Create a standardized goal object"""
        try:
            goal = {
                'id': str(uuid.uuid4()),
                'title': goal_data.get('title', 'Untitled Goal'),
                'description': goal_data.get('description', ''),
                'category': goal_data.get('category', 'general'),
                'priority': goal_data.get('priority', 'normal'),
                'status': 'active',
                'progress': 0,
                'created_at': datetime.now().isoformat(),
                'updated_at': datetime.now().isoformat(),
                'success_criteria': goal_data.get('success_criteria', ''),
                'estimated_duration': goal_data.get('estimated_duration', 'unknown'),
                'actions_taken': [],
                'obstacles': [],
                'learnings': []
            }
            
            # Validate required fields
            if not goal['title'] or not goal['description']:
                return None
            
            return goal
            
        except Exception as e:
            self.logger.error(f"Failed to create goal object: {e}")
            return None
    
    
    def _prioritize_goals(self, goals: List[Dict[str, Any]], 
                         environment: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Prioritize goals based on environment and context"""
        try:
            # Sort by priority value (lower number = higher priority)
            def priority_score(goal):
                priority = goal.get('priority', 'normal')
                base_score = self.goal_priorities.get(priority, 3)
                
                # Adjust based on environment
                category = goal.get('category', 'general')
                
                # Boost system maintenance during off-hours
                temporal = environment.get('temporal', {})
                if category == 'system_maintenance' and temporal.get('is_night'):
                    base_score -= 1
                
                # Boost productivity during business hours
                if category == 'productivity' and temporal.get('is_business_hours'):
                    base_score -= 0.5
                
                # Boost learning during low load
                performance = environment.get('performance', {})
                if category == 'learning' and performance.get('performance_level') == 'low_load':
                    base_score -= 0.5
                
                return base_score
            
            return sorted(goals, key=priority_score)
            
        except Exception as e:
            self.logger.error(f"Failed to prioritize goals: {e}")
            return goals
    
    
    def review_goals(self, current_goals: List[Dict[str, Any]], 
                    situation: Dict[str, Any], memory_context: str = None) -> Dict[str, Any]:
        """Review current goals and determine if they need updating"""
        try:
            review_result = {
                'needs_update': False,
                'updated_goals': current_goals,
                'completed_goals': [],
                'new_goals': [],
                'modified_goals': []
            }
            
            # Check for completed goals
            for goal in current_goals:
                if self._is_goal_completed(goal, situation):
                    goal['status'] = 'completed'
                    goal['completed_at'] = datetime.now().isoformat()
                    review_result['completed_goals'].append(goal)
                    review_result['needs_update'] = True
            
            # Remove completed goals from active list
            active_goals = [goal for goal in current_goals if goal['status'] != 'completed']
            
            # Check if we need new goals
            if len(active_goals) < 3:  # Minimum 3 active goals
                new_goals = self._generate_replacement_goals(active_goals, situation)
                active_goals.extend(new_goals)
                review_result['new_goals'] = new_goals
                review_result['needs_update'] = True
            
            # Update goal priorities based on situation
            updated_goals = self._update_goal_priorities(active_goals, situation)
            if updated_goals != active_goals:
                review_result['modified_goals'] = [
                    goal for goal in updated_goals 
                    if goal['id'] not in [g['id'] for g in active_goals]
                ]
                review_result['needs_update'] = True
            
            review_result['updated_goals'] = updated_goals
            
            # Save updated goals if needed
            if review_result['needs_update']:
                self._save_goals(updated_goals)
            
            return review_result
            
        except Exception as e:
            self.logger.error(f"Failed to review goals: {e}")
            return {'needs_update': False, 'updated_goals': current_goals, 'completed_goals': [], 'new_goals': [], 'modified_goals': []}
    
    def _is_goal_completed(self, goal: Dict[str, Any], situation: Dict[str, Any]) -> bool:
        """Determine if a goal has been completed"""
        try:
            # Check if goal has been marked as completed
            if goal.get('status') == 'completed':
                return True
            
            # Check progress percentage
            if goal.get('progress', 0) >= 100:
                return True
            
            # Check success criteria using AI
            if goal.get('success_criteria'):
                return self._evaluate_success_criteria(goal, situation)
            
            # Check if goal is time-based and expired
            created_at = datetime.fromisoformat(goal.get('created_at', datetime.now().isoformat()))
            if datetime.now() - created_at > timedelta(hours=24):
                # Long-running goals might be considered completed if no progress
                if goal.get('progress', 0) == 0:
                    return True
            
            return False
            
        except Exception as e:
            self.logger.error(f"Failed to check goal completion: {e}")
            return False
    
    def _evaluate_success_criteria(self, goal: Dict[str, Any], situation: Dict[str, Any]) -> bool:
        """Evaluate if success criteria have been met using AI"""
        try:
            evaluation_prompt = f"""
            Evaluate if the following goal has been successfully completed based on the current situation:
            
            Goal:
            Title: {goal.get('title', 'Unknown')}
            Description: {goal.get('description', 'Unknown')}
            Success Criteria: {goal.get('success_criteria', 'Unknown')}
            Actions Taken: {json.dumps(goal.get('actions_taken', []), indent=2)}
            Progress: {goal.get('progress', 0)}%
            
            Current Situation:
            {json.dumps(situation, indent=2)}
            
            Based on the success criteria and current situation, has this goal been completed?
            
            Respond with a JSON object containing:
            - completed: true/false
            - reasoning: explanation of your evaluation
            - confidence: 0-100 (how confident you are in this assessment)
            """
            
            messages = [{"role": "user", "content": evaluation_prompt}]
            response = self.llm_provider.complete(messages)
            
            # Ensure response is a dictionary before using .get()
            if not isinstance(response, dict):
                self.logger.warning(f"LLM provider returned non-dict response: {type(response)}")
                return False
            
            try:
                content = response.get('content', '{}')
                if not content:
                    return False
                    
                evaluation = json.loads(content)
                
                # Require high confidence for completion
                if evaluation.get('confidence', 0) >= 80:
                    return evaluation.get('completed', False)
                
                return False
                
            except json.JSONDecodeError:
                return False
                
        except Exception as e:
            self.logger.error(f"Failed to evaluate success criteria: {e}")
            return False
    
    def _generate_replacement_goals(self, current_goals: List[Dict[str, Any]], 
                                   situation: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate new goals to replace completed ones"""
        try:
            # Determine what types of goals we need more of
            current_categories = [goal.get('category', 'general') for goal in current_goals]
            
            # Generate new goals using AI
            new_goals_prompt = f"""
            Generate 2-3 new goals to replace completed goals for an autonomous agent.
            
            Current active goals:
            {json.dumps([{'title': g.get('title'), 'category': g.get('category')} for g in current_goals], indent=2)}
            
            Current situation:
            {json.dumps(situation, indent=2)}
            
            Generate new goals that:
            1. Complement the existing goals
            2. Are appropriate for the current situation
            3. Fill gaps in the current goal set
            4. Are specific and actionable
            
            Respond with a JSON array of goal objects with the same structure as before.
            """
            
            messages = [{"role": "user", "content": new_goals_prompt}]
            response = self.llm_provider.complete(messages)
            
            try:
                new_goals_data = json.loads(response.get('content', '[]'))
                
                new_goals = []
                for goal_data in new_goals_data:
                    if isinstance(goal_data, dict):
                        goal = self._create_goal_object(goal_data)
                        if goal:
                            new_goals.append(goal)
                
                return new_goals
                
            except json.JSONDecodeError:
                # Fall back to template-based goals
                return self._generate_fallback_goals()[:2]
                
        except Exception as e:
            self.logger.error(f"Failed to generate replacement goals: {e}")
            return []
    
    def _update_goal_priorities(self, goals: List[Dict[str, Any]], 
                               situation: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Update goal priorities based on current situation"""
        try:
            updated_goals = []
            
            for goal in goals:
                updated_goal = goal.copy()
                
                # Adjust priority based on situation
                category = goal.get('category', 'general')
                current_priority = goal.get('priority', 'normal')
                
                # Boost system maintenance during high load
                environment = situation.get('environment', {})
                performance = environment.get('performance', {})
                
                if category == 'system_maintenance' and performance.get('performance_level') == 'high_load':
                    if current_priority in ['normal', 'low']:
                        updated_goal['priority'] = 'high'
                        updated_goal['updated_at'] = datetime.now().isoformat()
                
                # Boost learning during low activity
                user_activity = environment.get('user_activity', {})
                if category == 'learning' and user_activity.get('activity_level') == 'inactive':
                    if current_priority == 'low':
                        updated_goal['priority'] = 'normal'
                        updated_goal['updated_at'] = datetime.now().isoformat()
                
                updated_goals.append(updated_goal)
            
            return updated_goals
            
        except Exception as e:
            self.logger.error(f"Failed to update goal priorities: {e}")
            return goals
    
    def assess_goals_progress(self, goals: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Assess progress on current goals"""
        try:
            assessment = {
                'total_goals': len(goals),
                'active_goals': len([g for g in goals if g.get('status') == 'active']),
                'completed_goals': len([g for g in goals if g.get('status') == 'completed']),
                'average_progress': 0,
                'goals_by_category': {},
                'goals_by_priority': {}
            }
            
            if goals:
                # Calculate average progress
                total_progress = sum(goal.get('progress', 0) for goal in goals)
                assessment['average_progress'] = total_progress / len(goals)
                
                # Count by category
                for goal in goals:
                    category = goal.get('category', 'general')
                    assessment['goals_by_category'][category] = assessment['goals_by_category'].get(category, 0) + 1
                
                # Count by priority
                for goal in goals:
                    priority = goal.get('priority', 'normal')
                    assessment['goals_by_priority'][priority] = assessment['goals_by_priority'].get(priority, 0) + 1
            
            return assessment
            
        except Exception as e:
            self.logger.error(f"Failed to assess goals progress: {e}")
            return {}
    
    def update_goal_progress(self, goal_id: str, progress: int, 
                            action_taken: str = None, learning: str = None) -> bool:
        """Update progress on a specific goal"""
        try:
            goals = self._load_goals()
            
            for goal in goals:
                if goal.get('id') == goal_id:
                    goal['progress'] = max(0, min(100, progress))
                    goal['updated_at'] = datetime.now().isoformat()
                    
                    if action_taken:
                        goal['actions_taken'].append({
                            'action': action_taken,
                            'timestamp': datetime.now().isoformat()
                        })
                    
                    if learning:
                        goal['learnings'].append({
                            'learning': learning,
                            'timestamp': datetime.now().isoformat()
                        })
                    
                    # Mark as completed if progress reaches 100%
                    if progress >= 100:
                        goal['status'] = 'completed'
                        goal['completed_at'] = datetime.now().isoformat()
                    
                    self._save_goals(goals)
                    return True
            
            return False
            
        except Exception as e:
            self.logger.error(f"Failed to update goal progress: {e}")
            return False
    
    def add_goal_obstacle(self, goal_id: str, obstacle: str) -> bool:
        """Add an obstacle to a goal"""
        try:
            goals = self._load_goals()
            
            for goal in goals:
                if goal.get('id') == goal_id:
                    goal['obstacles'].append({
                        'obstacle': obstacle,
                        'timestamp': datetime.now().isoformat()
                    })
                    goal['updated_at'] = datetime.now().isoformat()
                    
                    self._save_goals(goals)
                    return True
            
            return False
            
        except Exception as e:
            self.logger.error(f"Failed to add goal obstacle: {e}")
            return False
    
    def _save_goals(self, goals: List[Dict[str, Any]]) -> None:
        """Save goals to file"""
        try:
            with open(self.goals_file, 'w') as f:
                json.dump(goals, f, indent=2)
        except Exception as e:
            self.logger.error(f"Failed to save goals: {e}")
    
    def _load_goals(self) -> List[Dict[str, Any]]:
        """Load goals from file"""
        try:
            if self.goals_file.exists():
                with open(self.goals_file, 'r') as f:
                    return json.load(f)
            return []
        except Exception as e:
            self.logger.error(f"Failed to load goals: {e}")
            return []
    
    def get_current_goals(self) -> List[Dict[str, Any]]:
        """Get current active goals"""
        goals = self._load_goals()
        return [goal for goal in goals if goal.get('status') == 'active']
    
    def get_goal_by_id(self, goal_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific goal by ID"""
        goals = self._load_goals()
        for goal in goals:
            if goal.get('id') == goal_id:
                return goal
        return None
    
    def get_goals_summary(self) -> str:
        """Get a human-readable summary of current goals"""
        goals = self.get_current_goals()
        
        if not goals:
            return "No active goals"
        
        summary_parts = []
        for goal in goals[:5]:  # Show top 5 goals
            progress = goal.get('progress', 0)
            summary_parts.append(f"- {goal.get('title', 'Unknown')} ({progress}%)")
        
        if len(goals) > 5:
            summary_parts.append(f"... and {len(goals) - 5} more goals")
        
        return "\n".join(summary_parts)