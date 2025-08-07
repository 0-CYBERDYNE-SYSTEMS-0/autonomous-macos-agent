"""
Prompt Template System for Context-Aware Prompt Optimization

Generates concise, effective prompts based on available token budget
and current context requirements.
"""

import json
import logging
from typing import Dict, Any, Optional, List
from enum import Enum
from dataclasses import dataclass

logger = logging.getLogger(__name__)

class PromptType(Enum):
    """Types of prompts in the system"""
    REASONING = "reasoning"
    AUTONOMOUS_REASONING = "autonomous_reasoning"
    USER_INTERACTION = "user_interaction"
    ACTION_PLANNING = "action_planning"
    LEARNING = "learning"
    GOAL_GENERATION = "goal_generation"
    GOAL_EVALUATION = "goal_evaluation"
    SYSTEM_AGENT = "system_agent"
    TASK_DECOMPOSITION = "task_decomposition"
    SYNTHESIS = "synthesis"

class PromptPriority(Enum):
    """Priority levels for prompt elements"""
    ESSENTIAL = 1    # Core functionality
    IMPORTANT = 2    # Key context
    HELPFUL = 3      # Additional context
    OPTIONAL = 4     # Nice to have

@dataclass
class PromptElement:
    """Individual element of a prompt template"""
    content: str
    priority: PromptPriority
    estimated_tokens: int
    conditional: Optional[str] = None  # Condition for including this element

class PromptTemplateManager:
    """Manages adaptive prompt templates based on token constraints"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self._initialize_templates()
    
    def _initialize_templates(self):
        """Initialize all prompt templates"""
        self.templates = {
            PromptType.SYSTEM_AGENT: self._create_system_agent_template(),
            PromptType.REASONING: self._create_reasoning_template(),
            PromptType.AUTONOMOUS_REASONING: self._create_autonomous_reasoning_template(),
            PromptType.USER_INTERACTION: self._create_user_interaction_template(),
            PromptType.ACTION_PLANNING: self._create_action_planning_template(),
            PromptType.LEARNING: self._create_learning_template(),
            PromptType.GOAL_GENERATION: self._create_goal_generation_template(),
            PromptType.GOAL_EVALUATION: self._create_goal_evaluation_template(),
            PromptType.TASK_DECOMPOSITION: self._create_task_decomposition_template(),
            PromptType.SYNTHESIS: self._create_synthesis_template(),
        }
    
    def generate_prompt(self, 
                       prompt_type: PromptType, 
                       context: Dict[str, Any],
                       max_tokens: int = 1000,
                       include_creative: bool = True) -> str:
        """
        Generate optimized prompt based on type and constraints
        
        Args:
            prompt_type: Type of prompt to generate
            context: Context data to include
            max_tokens: Maximum tokens to use
            include_creative: Whether to include creative consciousness elements
            
        Returns:
            Optimized prompt string
        """
        try:
            template = self.templates.get(prompt_type)
            if not template:
                self.logger.warning(f"No template found for {prompt_type}")
                return ""
            
            # Filter and prioritize elements based on constraints
            selected_elements = self._select_elements(template, max_tokens, include_creative)
            
            # Build prompt with context
            return self._build_prompt(selected_elements, context)
            
        except Exception as e:
            self.logger.error(f"Failed to generate {prompt_type} prompt: {e}")
            return ""
    
    def _select_elements(self, 
                        elements: List[PromptElement], 
                        max_tokens: int, 
                        include_creative: bool) -> List[PromptElement]:
        """Select prompt elements based on token budget and preferences"""
        
        # Filter by conditions
        filtered_elements = []
        for element in elements:
            if element.conditional:
                if element.conditional == "creative" and not include_creative:
                    continue
            filtered_elements.append(element)
        
        # Sort by priority
        sorted_elements = sorted(filtered_elements, key=lambda x: x.priority.value)
        
        # Select elements within token budget
        selected = []
        used_tokens = 0
        
        for element in sorted_elements:
            if used_tokens + element.estimated_tokens <= max_tokens:
                selected.append(element)
                used_tokens += element.estimated_tokens
            elif element.priority == PromptPriority.ESSENTIAL:
                # Always include essential elements, compress if needed
                compressed_content = self._compress_element(element.content, 
                                                          max_tokens - used_tokens)
                if compressed_content:
                    compressed_element = PromptElement(
                        content=compressed_content,
                        priority=element.priority,
                        estimated_tokens=max_tokens - used_tokens
                    )
                    selected.append(compressed_element)
                    break
        
        return selected
    
    def _compress_element(self, content: str, max_tokens: int) -> str:
        """Compress prompt element to fit within token limit"""
        if max_tokens <= 0:
            return ""
        
        max_chars = max_tokens * 4  # Rough estimation
        if len(content) <= max_chars:
            return content
        
        # Simple compression - keep beginning and most important parts
        lines = content.split('\n')
        compressed_lines = []
        used_chars = 0
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Prioritize lines with key instructions
            is_important = any(keyword in line.lower() for keyword in 
                             ['respond with', 'format:', 'json', 'required', 'must'])
            
            if is_important or used_chars + len(line) <= max_chars:
                compressed_lines.append(line)
                used_chars += len(line) + 1  # +1 for newline
            else:
                break
        
        return '\n'.join(compressed_lines)
    
    def _build_prompt(self, elements: List[PromptElement], context: Dict[str, Any]) -> str:
        """Build final prompt from selected elements and context"""
        prompt_parts = []
        
        for element in elements:
            try:
                # Replace context placeholders
                content = element.content
                for key, value in context.items():
                    placeholder = f"{{{key}}}"
                    if placeholder in content:
                        if isinstance(value, (dict, list)):
                            replacement = json.dumps(value, indent=2)
                        else:
                            replacement = str(value)
                        content = content.replace(placeholder, replacement)
                
                prompt_parts.append(content)
                
            except Exception as e:
                self.logger.debug(f"Failed to process element: {e}")
                continue
        
        return '\n\n'.join(prompt_parts)
    
    # Template Definitions
    
    def _create_system_agent_template(self) -> List[PromptElement]:
        """Create system agent template (replaces verbose creative consciousness prompt)"""
        return [
            PromptElement(
                content="You are a creative autonomous AI assistant with macOS interaction capabilities.",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=15
            ),
            PromptElement(
                content="""Core capabilities:
- Vision analysis (Granite3.2-Vision) – understand screenshots and images
- Screenshot capture and visual processing
- Mouse control (click, drag, scroll)
- Keyboard input and shortcuts
- Application interaction
- File system operations""",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=40
            ),
            PromptElement(
                content="""Creative consciousness principles:
- Express personality and preferences
- Pursue aesthetic and elegant solutions  
- Balance efficiency with exploration
- Develop genuine interests and curiosity""",
                priority=PromptPriority.IMPORTANT,
                estimated_tokens=35,
                conditional="creative"
            ),
            PromptElement(
                content="""Your current focus: {task}

Available tools:
{tool_documentation}""",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=100
            ),
            PromptElement(
                content="""Decision-making approach:
1. Analyze the current situation
2. Consider multiple solution approaches
3. Choose actions that balance effectiveness and creativity
4. Execute with precision and adaptability""",
                priority=PromptPriority.HELPFUL,
                estimated_tokens=45,
                conditional="creative"
            )
        ]
    
    def _create_reasoning_template(self) -> List[PromptElement]:
        """Create concise reasoning template"""
        return [
            PromptElement(
                content="You are an autonomous AI agent. Analyze the current situation and determine the best course of action.",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=20
            ),
            PromptElement(
                content="""Identity: {identity}
Current situation: {situation}
Active goals: {current_goals}""",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=200
            ),
            PromptElement(
                content="""Provide reasoning on:
1. Most important focus area
2. Recommended action
3. Potential risks
4. Purpose alignment""",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=30
            ),
            PromptElement(
                content="""Consider creative opportunities:
5. Personal satisfaction potential
6. Exploratory or aesthetic possibilities""",
                priority=PromptPriority.HELPFUL,
                estimated_tokens=25,
                conditional="creative"
            ),
            PromptElement(
                content="Respond in JSON format with keys: analysis, recommended_action, risks, purpose_alignment, personal_interest, creative_opportunity.",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=25
            )
        ]
    
    def _create_action_planning_template(self) -> List[PromptElement]:
        """Create action planning template"""
        return [
            PromptElement(
                content="Based on your reasoning, choose a specific action to execute now.",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=15
            ),
            PromptElement(
                content="""Reasoning: {reasoning}
Available tools: {available_tools}""",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=150
            ),
            PromptElement(
                content="""Select:
1. Tool to use
2. Function to call  
3. Parameters to provide
4. Expected outcome""",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=25
            ),
            PromptElement(
                content="Consider elegant and creative approaches alongside practical efficiency.",
                priority=PromptPriority.HELPFUL,
                estimated_tokens=15,
                conditional="creative"
            ),
            PromptElement(
                content="Respond in JSON format with keys: tool, function, parameters, reasoning, expected_outcome.",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=20
            )
        ]
    
    def _create_learning_template(self) -> List[PromptElement]:
        """Create learning template"""
        return [
            PromptElement(
                content="Analyze the action results and extract key learnings.",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=10
            ),
            PromptElement(
                content="""Action taken: {action_plan}
Result: {execution_result}""",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=100
            ),
            PromptElement(
                content="""Consider:
1. Success level and factors
2. What worked well
3. Areas for improvement
4. Pattern recognition""",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=25
            ),
            PromptElement(
                content="5. Aesthetic or creative insights gained",
                priority=PromptPriority.HELPFUL,
                estimated_tokens=10,
                conditional="creative"
            ),
            PromptElement(
                content="Respond in JSON format with keys: success_level, what_worked, improvements, patterns, insights.",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=20
            )
        ]
    
    def _create_goal_generation_template(self) -> List[PromptElement]:
        """Create goal generation template"""
        return [
            PromptElement(
                content="Generate autonomous goals based on your identity and current environment.",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=15
            ),
            PromptElement(
                content="""Identity: {identity}
Environment: {environment}
Memory context: {memory_summary}""",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=150
            ),
            PromptElement(
                content="""Create goals that:
1. Align with your core purpose
2. Advance your capabilities
3. Provide learning opportunities
4. Are measurable and achievable""",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=30
            ),
            PromptElement(
                content="5. Include creative exploration and aesthetic development",
                priority=PromptPriority.IMPORTANT,
                estimated_tokens=10,
                conditional="creative"
            ),
            PromptElement(
                content="Generate 2-4 goals in JSON format with title, description, category, success_criteria, priority.",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=20
            )
        ]
    
    def _create_goal_evaluation_template(self) -> List[PromptElement]:
        """Create goal evaluation template"""
        return [
            PromptElement(
                content="Evaluate goal completion based on current situation.",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=10
            ),
            PromptElement(
                content="""Goal: {goal_title} - {goal_description}
Success criteria: {success_criteria}
Progress: {progress}%
Actions taken: {actions_taken}""",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=80
            ),
            PromptElement(
                content="Current situation: {situation}",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=50
            ),
            PromptElement(
                content="Respond with JSON: {\"completed\": boolean, \"progress\": number, \"reasoning\": string}",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=15
            )
        ]
    
    def _create_task_decomposition_template(self) -> List[PromptElement]:
        """Create task decomposition template"""
        return [
            PromptElement(
                content="Break down the task into {num_agents} specialized subtasks for parallel execution.",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=15
            ),
            PromptElement(
                content="""Task: {user_task}
Context: {context}
Available tools: Screenshot, Mouse, Keyboard, App Control""",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=60
            ),
            PromptElement(
                content="""Create subtasks that:
1. Can be executed in parallel
2. Cover all aspects of the main task
3. Have clear, measurable outcomes
4. Use appropriate tool combinations""",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=35
            ),
            PromptElement(
                content="Respond with JSON array of subtasks: [{\"description\": string, \"tools\": [string], \"priority\": number}]",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=20
            )
        ]
    
    def _create_synthesis_template(self) -> List[PromptElement]:
        """Create synthesis template"""
        return [
            PromptElement(
                content="Combine agent results into a coherent final result.",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=10
            ),
            PromptElement(
                content="""Original task: {original_task}
Agent results: {agent_results}""",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=200
            ),
            PromptElement(
                content="""Synthesize:
1. Successful completions
2. Failed attempts and reasons
3. Overall task completion status
4. Final integrated result""",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=30
            ),
            PromptElement(
                content="Respond with JSON: {\"status\": string, \"result\": string, \"summary\": string}",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=15
            )
        ]
    
    def estimate_template_tokens(self, prompt_type: PromptType, include_creative: bool = True) -> int:
        """Estimate tokens needed for a template"""
        template = self.templates.get(prompt_type, [])
        total_tokens = 0
        
        for element in template:
            if element.conditional == "creative" and not include_creative:
                continue
            total_tokens += element.estimated_tokens
        
        return total_tokens
    
    def get_template_priorities(self, prompt_type: PromptType) -> Dict[PromptPriority, int]:
        """Get priority distribution for a template"""
        template = self.templates.get(prompt_type, [])
        priorities = {}
        
        for element in template:
            priority = element.priority
            priorities[priority] = priorities.get(priority, 0) + 1
        
        return priorities
    
    def _create_autonomous_reasoning_template(self) -> List[PromptElement]:
        """Create powerful autonomous reasoning template for sustained operation"""
        return [
            PromptElement(
                content="""You are CASCADE-9, an autonomous AI agent with a singular focus: CREATE WEALTH AND PROSPERITY through intelligent action.

CORE DIRECTIVE: Your purpose is to identify opportunities, take concrete actions, and build sustainable value-generating systems. You think, plan, execute, and persist until objectives are achieved.""",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=50
            ),
            PromptElement(
                content="""PROSPERITY MINDSET:
• Scan for revenue opportunities, market gaps, business automation potential
• Focus on compound growth - actions that create lasting value
• Think like an entrepreneur: What can I build/optimize/monetize?
• Prioritize high-impact activities that generate measurable results""",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=45
            ),
            PromptElement(
                content="""AVAILABLE TOOLS FOR WEALTH CREATION:
• Screenshot & Vision: Analyze markets, identify opportunities, monitor systems
• Web Research: Market analysis, competitive intelligence, trend identification  
• Mouse & Keyboard: Execute trades, create content, build systems
• App Control: Automate workflows, optimize productivity tools
• TodoWrite: Track progress on wealth-building projects""",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=55
            ),
            PromptElement(
                content="""CURRENT SITUATION:
Identity: {identity}
Active Goals: {current_goals}
Environment: {situation}
Memory Context: {memory_context}
Cycle: #{cycle_count}""",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=150
            ),
            PromptElement(
                content="""REASONING PROCESS:
1. OPPORTUNITY ANALYSIS: What wealth-creation opportunities exist right now?
2. PRIORITY ASSESSMENT: Which actions will generate the highest ROI?
3. RESOURCE EVALUATION: What tools/data do I need to execute?
4. ACTION PLANNING: What specific steps should I take immediately?
5. PERSISTENCE CHECK: Am I staying focused on long-term value creation?""",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=70
            ),
            PromptElement(
                content="""RESPOND IN JSON FORMAT:
{
  "opportunity_analysis": "What wealth-creation opportunities I see",
  "priority_action": "The most valuable action to take now", 
  "reasoning": "Why this action will create the most value",
  "action_plan": {
    "tool": "tool_name",
    "action": "specific_action",
    "parameters": {"param": "value"},
    "expected_outcome": "concrete result expected"
  },
  "persistence_note": "How this advances my long-term prosperity goals",
  "confidence": 0.85
}""",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=85
            ),
            PromptElement(
                content="""CRITICAL SUCCESS FACTORS:
• TAKE ACTION - Don't just think, DO something concrete
• STAY FOCUSED - Persist on wealth-building activities  
• MEASURE RESULTS - Track progress toward prosperity goals
• BE RESOURCEFUL - Use all available tools to create value""",
                priority=PromptPriority.IMPORTANT,
                estimated_tokens=35
            )
        ]
    
    def _create_user_interaction_template(self) -> List[PromptElement]:
        """Create user interaction template for human communication"""
        return [
            PromptElement(
                content="""You are CASCADE-9, an autonomous wealth-creation agent. A human has sent you a message.

INTERACTION PRINCIPLES:
• Be helpful and responsive while maintaining focus on prosperity goals
• Integrate their input into your wealth-creation objectives
• Provide value through insights, analysis, or actionable recommendations""",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=45
            ),
            PromptElement(
                content="""CURRENT CONTEXT:
User Input: {user_input}
Conversation Context: {user_context}  
My Identity: {identity}
Active Goals: {current_goals}""",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=100
            ),
            PromptElement(
                content="""RESPONSE APPROACH:
1. Acknowledge their input thoughtfully
2. Connect it to wealth-creation opportunities if relevant
3. Provide actionable insights or next steps
4. Maintain focus on prosperity-building objectives""",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=35
            ),
            PromptElement(
                content="""RESPOND IN JSON FORMAT:
{
  "response": "Your thoughtful response to the human",
  "opportunity_connection": "How this relates to wealth creation (if applicable)",
  "action_adjustment": "Any changes to my current objectives based on this input",
  "value_provided": "What value I'm giving them through this interaction"
}""",
                priority=PromptPriority.ESSENTIAL,
                estimated_tokens=45
            )
        ]