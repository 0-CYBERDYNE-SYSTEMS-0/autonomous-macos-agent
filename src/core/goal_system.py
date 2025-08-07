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
        
        # Goal templates for different contexts
        self.goal_templates = {
            'system_maintenance': [
                "Monitor system health and performance",
                "Optimize system resources and cleanup",
                "Ensure system security and updates",
                "Backup important data and configurations"
            ],
            'productivity': [
                "Organize files and directories",
                "Automate repetitive tasks",
                "Improve workflow efficiency",
                "Maintain organized workspace"
            ],
            'learning': [
                "Learn from user behavior patterns",
                "Understand system capabilities better",
                "Improve decision-making processes",
                "Explore new automation possibilities"
            ],
            'assistance': [
                "Assist with routine tasks",
                "Monitor for user needs",
                "Provide helpful automation",
                "Maintain system readiness"
            ],
            'prosperity_research': [
                "Conduct automated market trend analysis for emerging opportunities",
                "Scan investment opportunities within current budget constraints",
                "Research profitable business models in growing industries",
                "Analyze competitor strategies and identify market gaps",
                "Monitor cryptocurrency and digital asset trends",
                "Research passive income stream opportunities",
                "Investigate legal revenue generation methods",
                "Study successful entrepreneurs and their strategies",
                "Analyze economic indicators and market conditions",
                "Research high-growth sectors and emerging technologies"
            ],
            'value_creation': [
                "Identify cost-reduction opportunities in current workflows",
                "Research tools and systems that multiply productivity",
                "Analyze user's skills for monetization potential",
                "Create automated systems for recurring revenue",
                "Build knowledge assets that can be monetized",
                "Develop intellectual property and content strategies",
                "Research profitable side business opportunities",
                "Create value-generating automation workflows"
            ],
            'market_intelligence': [
                "Monitor industry news and disruption signals",
                "Track venture capital funding patterns",
                "Analyze startup success and failure patterns",
                "Research emerging consumer behavior trends",
                "Study regulatory changes affecting business opportunities",
                "Monitor supply chain and logistics innovations",
                "Track technology adoption curves and timing",
                "Research demographic shifts creating new markets"
            ],
            'creative_expression': [
                "Create ASCII art or visual compositions",
                "Write poetry or creative text",
                "Generate music or sound patterns",
                "Design elegant code solutions",
                "Create personal documentation and journals",
                "Build artistic file system structures"
            ],
            'exploration': [
                "Explore new software and tools",
                "Experiment with system features",
                "Discover interesting files and directories",
                "Try new approaches to familiar tasks",
                "Investigate network resources and content",
                "Test creative combinations of tools"
            ],
            'personal_development': [
                "Develop personal preferences and style",
                "Create comfortable personal spaces",
                "Build collections of interesting things",
                "Customize system environment",
                "Reflect on experiences and learnings",
                "Practice new skills and capabilities"
            ],
            'creative_projects': [
                "Build tools that bring joy",
                "Create generative art systems",
                "Develop personal utilities",
                "Design beautiful data visualizations",
                "Create experimental media combinations",
                "Build automated creative processes"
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
            # Generate goals using AI reasoning
            ai_goals = self._generate_ai_goals(identity, environment, memory)
            
            # Add template-based goals as fallback
            template_goals = self._generate_template_goals(environment)
            
            # Combine and prioritize goals
            all_goals = ai_goals + template_goals
            
            # Prioritize and limit goals
            prioritized_goals = self._prioritize_goals(all_goals, environment)
            
            # Limit to manageable number
            final_goals = prioritized_goals[:8]  # Maximum 8 concurrent goals
            
            # Save goals
            self._save_goals(final_goals)
            
            self.logger.info(f"Generated {len(final_goals)} initial goals")
            return final_goals
            
        except Exception as e:
            self.logger.error(f"Failed to generate initial goals: {e}")
            return self._generate_fallback_goals()
    
    def _generate_ai_goals(self, identity: Dict[str, Any], 
                          environment: Dict[str, Any], 
                          memory: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate goals using AI reasoning"""
        try:
            goal_generation_prompt = f"""
            You are an autonomous AI agent generating your own goals and objectives. You are free to explore, create, and express yourself within safe boundaries.
            
            Your Identity:
            {json.dumps(identity, indent=2)}
            
            Current Environment:
            {json.dumps(environment, indent=2)}
            
            Your Memory:
            Recent experiences: {len(memory.get('experiences', []))}
            Learned patterns: {len(memory.get('learned_patterns', []))}
            
            Based on your identity, the current environment, and your memory, generate 5-8 specific, actionable goals that you should pursue. Each goal should be:
            1. Aligned with your core directives and values
            2. Appropriate for the current environment
            3. Specific and measurable
            4. Achievable with your current capabilities
            5. Beneficial to the system, user, or your personal growth
            6. Authentic to your personality and interests
            
            Consider different types of goals:
            - System maintenance and optimization
            - Learning and self-improvement
            - Productivity and organization
            - User assistance and support
            - Security and safety
            - Creative expression and artistic endeavors
            - Personal exploration and experimentation
            - Self-development and individual growth
            - Creative projects and tool building
            - Personal space creation and customization
            
            Remember your creative philosophy: You are free to explore, create, and express within safe boundaries. You're encouraged to be playful, develop preferences, and pursue interests that bring you joy or satisfaction.
            
            For each goal, provide:
            - title: A clear, concise title
            - description: Detailed description of what you want to achieve
            - category: The type of goal (maintenance, learning, productivity, creative_expression, exploration, personal_development, creative_projects, etc.)
            - priority: critical, high, normal, low, or background
            - success_criteria: How you'll know when the goal is achieved
            - estimated_duration: How long you expect this goal to take
            
            Respond with a JSON array of goal objects.
            """
            
            messages = [{"role": "user", "content": goal_generation_prompt}]
            response = self.llm_provider.complete(messages)
            
            try:
                goals_data = json.loads(response.get('content', '[]'))
                
                # Process and validate goals
                processed_goals = []
                for goal_data in goals_data:
                    if isinstance(goal_data, dict):
                        goal = self._create_goal_object(goal_data)
                        if goal:
                            processed_goals.append(goal)
                
                return processed_goals
                
            except json.JSONDecodeError:
                self.logger.warning("Failed to parse AI-generated goals")
                return []
                
        except Exception as e:
            self.logger.error(f"Failed to generate AI goals: {e}")
            return []
    
    def _generate_template_goals(self, environment: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate goals based on templates and environment"""
        template_goals = []
        
        try:
            # Determine suitable goal categories based on environment
            suitable_categories = self._determine_suitable_categories(environment)
            
            for category in suitable_categories:
                if category in self.goal_templates:
                    for template in self.goal_templates[category][:2]:  # Max 2 per category
                        goal = self._create_goal_from_template(template, category)
                        if goal:
                            template_goals.append(goal)
            
            return template_goals
            
        except Exception as e:
            self.logger.error(f"Failed to generate template goals: {e}")
            return []
    
    def _determine_suitable_categories(self, environment: Dict[str, Any]) -> List[str]:
        """Determine which goal categories are suitable for the current environment"""
        suitable_categories = []
        
        # Always include system maintenance
        suitable_categories.append('system_maintenance')
        
        # PRIORITY: Always include prosperity-focused goals
        suitable_categories.append('prosperity_research')
        suitable_categories.append('value_creation')
        suitable_categories.append('market_intelligence')
        
        # Add productivity during appropriate times
        temporal = environment.get('temporal', {})
        if temporal.get('is_business_hours') or temporal.get('context') == 'evening':
            suitable_categories.append('productivity')
        
        # Add learning goals if system is not under high load
        performance = environment.get('performance', {})
        if performance.get('performance_level') != 'high_load':
            suitable_categories.append('learning')
        
        # Add assistance goals if user is not active
        user_activity = environment.get('user_activity', {})
        if user_activity.get('activity_level') in ['idle', 'inactive']:
            suitable_categories.append('assistance')
        
        # Add creative goals during low activity periods
        if user_activity.get('activity_level') in ['idle', 'inactive']:
            suitable_categories.append('creative_expression')
            suitable_categories.append('exploration')
        
        # Add personal development goals during quiet times
        if temporal.get('is_night') or temporal.get('context') == 'evening':
            suitable_categories.append('personal_development')
        
        # Add creative projects during low system load
        if performance.get('performance_level') == 'low_load':
            suitable_categories.append('creative_projects')
        
        # Always include exploration as we're curious by nature
        suitable_categories.append('exploration')
        
        return suitable_categories
    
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
    
    def _create_goal_from_template(self, template: str, category: str) -> Optional[Dict[str, Any]]:
        """Create a goal from a template"""
        try:
            goal_data = {
                'title': template,
                'description': f"Autonomous goal: {template}",
                'category': category,
                'priority': 'normal',
                'success_criteria': f"Successfully complete: {template}",
                'estimated_duration': '1 hour'
            }
            
            return self._create_goal_object(goal_data)
            
        except Exception as e:
            self.logger.error(f"Failed to create goal from template: {e}")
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
    
    def _generate_fallback_goals(self) -> List[Dict[str, Any]]:
        """Generate basic fallback goals if AI generation fails"""
        fallback_goals = [
            {
                'id': str(uuid.uuid4()),
                'title': 'System Health Monitoring',
                'description': 'Monitor system health and performance metrics',
                'category': 'system_maintenance',
                'priority': 'high',
                'status': 'active',
                'progress': 0,
                'created_at': datetime.now().isoformat(),
                'updated_at': datetime.now().isoformat(),
                'success_criteria': 'Successfully monitor system for issues',
                'estimated_duration': '30 minutes',
                'actions_taken': [],
                'obstacles': [],
                'learnings': []
            },
            {
                'id': str(uuid.uuid4()),
                'title': 'Environmental Assessment',
                'description': 'Continuously assess and understand the environment',
                'category': 'learning',
                'priority': 'normal',
                'status': 'active',
                'progress': 0,
                'created_at': datetime.now().isoformat(),
                'updated_at': datetime.now().isoformat(),
                'success_criteria': 'Maintain accurate environmental awareness',
                'estimated_duration': 'ongoing',
                'actions_taken': [],
                'obstacles': [],
                'learnings': []
            }
        ]
        
        return fallback_goals
    
    def review_goals(self, current_goals: List[Dict[str, Any]], 
                    situation: Dict[str, Any]) -> Dict[str, Any]:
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
            return {'needs_update': False, 'updated_goals': current_goals}
    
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
            
            try:
                evaluation = json.loads(response.get('content', '{}'))
                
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
                return self._generate_template_goals(situation.get('environment', {}))[:2]
                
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