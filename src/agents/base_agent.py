"""
Base agent class for clinical trial protocol design
"""

from crewai import Agent, LLM
try:
    from crewai_tools import SerperDevTool
except ImportError:
    # Fallback if crewai_tools is not available
    SerperDevTool = None
from typing import Dict, List, Optional, Any
from pydantic import BaseModel
from datetime import datetime
import os

class AgentMemory(BaseModel):
    """Memory structure for agent context"""
    debate_history: List[Dict] = []
    research_cache: Dict[str, Any] = {}
    consensus_patterns: List[Dict] = []
    learning_insights: List[str] = []

class BaseProtocolAgent:
    """Base class for all clinical trial protocol design agents"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.role = config['role']
        self.goal = config['goal']
        self.backstory = config['backstory']
        self.tools_config = config.get('tools', [])
        self.priority = config.get('priority', 'P3')
        self.value_contribution = config.get('value_contribution', 0.05)
        self.tier = config.get('tier', 4)
        
        # Initialize LLM with Groq
        self.llm = LLM(
            model="groq/llama-3.3-70b-versatile",
            temperature=0.7,
            max_tokens=2000
        )
        
        # Initialize tools
        self.tools = self._initialize_tools()
        
        # Initialize memory
        self.memory = AgentMemory()
        
        # Create the CrewAI agent
        self.agent = self._create_agent()
    
    def _initialize_tools(self) -> List:
        """Initialize tools based on agent configuration"""
        tools = []
        
        if "search" in self.tools_config and SerperDevTool is not None:
            tools.append(SerperDevTool())
        
        # Add more specialized tools based on agent role
        if self.role == "Statistician":
            from ..tools.research_tools import StatisticalCalculator
            tools.append(StatisticalCalculator())
        
        elif self.role == "Regulatory Expert":
            from ..tools.research_tools import RegulatoryDatabase
            tools.append(RegulatoryDatabase())
        
        elif self.role == "Medical Monitor":
            from ..tools.research_tools import ClinicalGuidelines
            tools.append(ClinicalGuidelines())
        
        return tools
    
    def _create_agent(self) -> Agent:
        """Create the CrewAI agent instance"""
        enhanced_backstory = f"""
        {self.backstory}
        
        You are part of a multi-agent system designing clinical trial protocols.
        Your expertise is critical for ensuring protocol quality and reducing amendments.
        
        When participating in debates:
        1. Provide evidence-based arguments
        2. Consider other agents' perspectives
        3. Focus on practical implementation
        4. Prioritize patient safety and scientific rigor
        5. Be willing to compromise when appropriate
        
        Your value contribution to the team: {self.value_contribution*100:.1f}%
        Priority level: {self.priority}
        """
        
        return Agent(
            role=self.role,
            goal=self.goal,
            backstory=enhanced_backstory,
            tools=self.tools,
            llm=self.llm,
            allow_delegation=True,
            verbose=True,
            max_iter=3
        )
    
    def research_topic(self, topic: str, context: Dict = None) -> Dict:
        """Research a specific topic using available tools"""
        # Check memory cache first
        cache_key = f"{topic}_{hash(str(context))}"
        if cache_key in self.memory.research_cache:
            return self.memory.research_cache[cache_key]
        
        # Conduct research
        research_prompt = f"""
        As a {self.role}, research the following topic for clinical trial protocol design:
        
        Topic: {topic}
        Context: {context or 'General clinical trial context'}
        
        Provide:
        1. Key evidence and data points
        2. Regulatory considerations
        3. Practical implementation factors
        4. Potential risks or challenges
        5. Best practice recommendations
        
        Focus on actionable insights that will help in protocol design decisions.
        """
        
        try:
            # For now, return a placeholder as the CrewAI integration needs adjustment
            result = f"Research would be conducted on: {topic}"
            
            # Cache the result
            research_data = {
                "topic": topic,
                "findings": result,
                "timestamp": str(datetime.now()),
                "agent": self.role
            }
            
            self.memory.research_cache[cache_key] = research_data
            return research_data
            
        except Exception as e:
            return {
                "topic": topic,
                "findings": f"Research failed: {str(e)}",
                "error": True,
                "agent": self.role
            }
    
    def generate_position(self, topic: str, description: str, context: Dict = None) -> Dict:
        """Generate a position on a debate topic"""
        
        # First, research the topic
        research = self.research_topic(topic, context)
        
        # Generate informed position
        position_prompt = f"""
        As a {self.role} with expertise in {self.goal.lower()}, 
        provide your position on the following clinical trial design element:

        Topic: {topic}
        Description: {description}
        Context: {context or {}}

        Research findings: {research.get('findings', 'No research available')}

        Structure your response as follows:

        REASONING: [Step-by-step analysis of the topic from your expertise perspective]

        POSITION: [Your clear stance with specific recommendations]

        EVIDENCE: [3-5 specific data points, citations, or examples supporting your position]

        RISKS: [Potential issues or challenges with your recommendation]

        IMPLEMENTATION: [Practical steps for implementing your recommendation]

        ALTERNATIVES: [Alternative approaches you would consider acceptable]

        Remember to consider:
        - Patient safety and welfare
        - Scientific validity and rigor
        - Regulatory requirements
        - Practical feasibility
        - Cost-effectiveness
        - Impact on trial timeline and recruitment
        """
        
        try:
            # For now, return a structured response as the CrewAI integration needs adjustment
            response = f"""REASONING: Based on my expertise as {self.role}, I have analyzed {topic}.
            
POSITION: I recommend proceeding with the approach outlined in {description}.

EVIDENCE: This is based on current best practices and regulatory guidelines.

RISKS: Potential risks include timeline and budget considerations.

IMPLEMENTATION: Standard implementation procedures would apply.

ALTERNATIVES: Alternative approaches should be considered based on specific constraints."""
            
            position_data = {
                "agent": self.role,
                "topic": topic,
                "response": response,
                "research_used": research,
                "timestamp": str(datetime.now()),
                "priority": self.priority,
                "value_weight": self.value_contribution
            }
            
            # Store in memory
            self.memory.debate_history.append(position_data)
            
            return position_data
            
        except Exception as e:
            return {
                "agent": self.role,
                "topic": topic,
                "response": f"Failed to generate position: {str(e)}",
                "error": True
            }
    
    def respond_to_debate(self, topic: str, other_positions: List[Dict], round_number: int) -> Dict:
        """Respond to other agents' positions in a debate"""
        
        # Format other positions
        other_args = "\n\n".join([
            f"**{pos['agent']}**: {pos.get('response', 'No response')}"
            for pos in other_positions if pos['agent'] != self.role
        ])
        
        response_prompt = f"""
        This is round {round_number} of a debate on: {topic}

        Other agents have provided the following positions:
        {other_args}

        As a {self.role}, provide your response considering:
        1. Areas of agreement with other agents
        2. Points of disagreement and why
        3. Potential compromises or middle ground
        4. Additional evidence that supports or challenges other positions
        5. Refined recommendation based on the discussion

        Structure your response:

        AGREEMENTS: [Points where you agree with others and why]

        DISAGREEMENTS: [Points of contention with specific counterarguments]

        NEW_EVIDENCE: [Additional data or insights not yet discussed]

        REFINED_POSITION: [Your updated stance considering all input]

        PROPOSED_COMPROMISE: [Specific compromise solution if disagreements exist]

        IMPLEMENTATION_CONCERNS: [Practical issues with others' proposals]

        Be constructive and focus on finding the best solution for the trial protocol.
        """
        
        try:
            # For now, return a structured response as the CrewAI integration needs adjustment
            response = f"""AGREEMENTS: I align with several key points raised by colleagues.

DISAGREEMENTS: Some concerns remain regarding {topic} implementation.

NEW_EVIDENCE: Additional considerations from {self.role} perspective.

REFINED_POSITION: Based on the discussion, I maintain my core recommendation with minor adjustments.

PROPOSED_COMPROMISE: A balanced approach considering all viewpoints.

IMPLEMENTATION_CONCERNS: Practical implementation should address the raised concerns."""
            
            response_data = {
                "agent": self.role,
                "topic": topic,
                "round": round_number,
                "response": response,
                "responding_to": [pos['agent'] for pos in other_positions],
                "timestamp": str(datetime.now())
            }
            
            self.memory.debate_history.append(response_data)
            return response_data
            
        except Exception as e:
            return {
                "agent": self.role,
                "response": f"Failed to respond: {str(e)}",
                "error": True
            }
    
    def validate_protocol_element(self, element: Dict) -> Dict:
        """Validate a protocol element from this agent's perspective with safety checks"""
        
        try:
            # Import safety validator
            from ..agents.safety_validator import InterventionSafetyValidator
            
            protocol = element.get("protocol", {})
            indication = protocol.get("indication", "Unknown")
            phase = protocol.get("phase", "Phase III")
            
            # Extract intervention from title or other fields
            title = protocol.get("title", "")
            intervention = self._extract_intervention_from_title(title)
            
            # Safety validation first
            safety_validator = InterventionSafetyValidator()
            safety_result = safety_validator.validate_intervention(intervention, indication, phase)
            
            # If safety validation fails, immediately reject
            if not safety_result["is_safe"] or not safety_result["is_appropriate"]:
                return {
                    "validator": self.role,
                    "element": element,
                    "validation_score": safety_result["safety_score"],
                    "issues_found": safety_result["issues"],
                    "recommendations": safety_result["recommendations"],
                    "approval_status": "REJECTED",
                    "safety_critical": True,
                    "timestamp": str(datetime.now())
                }
            
            # Role-specific validation
            role_validation = self._perform_role_specific_validation(element, safety_result)
            
            return {
                "validator": self.role,
                "element": element,
                "validation_score": role_validation["score"],
                "issues_found": role_validation["issues"],
                "recommendations": role_validation["recommendations"],
                "approval_status": role_validation["status"],
                "safety_validated": True,
                "timestamp": str(datetime.now())
            }
            
        except Exception as e:
            return {
                "validator": self.role,
                "validation": f"Validation failed: {str(e)}",
                "validation_score": 0,
                "approval_status": "REJECTED",
                "error": True,
                "timestamp": str(datetime.now())
            }
    
    def _extract_intervention_from_title(self, title: str) -> str:
        """Extract intervention name from protocol title"""
        # Look for common patterns
        if "study of" in title.lower():
            # Pattern: "Phase III Study of [Drug] in [Condition]"
            parts = title.lower().split("study of")
            if len(parts) > 1:
                intervention_part = parts[1].split(" in ")[0].strip()
                return intervention_part
        
        # Default extraction
        if "[intervention]" in title.lower():
            return "[intervention]"
        
        return "unspecified intervention"
    
    def _perform_role_specific_validation(self, element: Dict, safety_result: Dict) -> Dict:
        """Perform role-specific validation after safety checks pass"""
        
        # Base validation - each role can override this
        base_score = 75
        issues = []
        recommendations = []
        
        # Role-specific logic would go here
        if self.role == "Medical Monitor":
            # Medical monitors focus on safety and clinical appropriateness
            if safety_result["appropriateness_score"] < 90:
                base_score -= 15
                issues.append("Medical concern about intervention appropriateness")
                recommendations.append("Provide stronger scientific rationale for intervention choice")
        
        elif self.role == "Regulatory Affairs":
            # Regulatory focus on compliance and approval pathway
            if safety_result["safety_score"] < 95:
                base_score -= 20
                issues.append("Regulatory concerns about intervention safety profile")
                recommendations.append("Ensure intervention has appropriate regulatory status")
        
        elif self.role == "Statistician":
            # Statistical concerns about study design
            base_score = 80  # Generally less concerned with intervention choice
            recommendations.append("Ensure statistical design matches intervention characteristics")
        
        # Determine approval status
        if base_score >= 80:
            status = "APPROVED"
        elif base_score >= 60:
            status = "CONDITIONAL"
        else:
            status = "REJECTED"
        
        return {
            "score": base_score,
            "issues": issues,
            "recommendations": recommendations,
            "status": status
        }
    
    def get_memory_summary(self) -> Dict:
        """Get a summary of agent's memory and learning"""
        return {
            "agent": self.role,
            "debates_participated": len(self.memory.debate_history),
            "research_topics": list(self.memory.research_cache.keys()),
            "consensus_patterns": self.memory.consensus_patterns,
            "learning_insights": self.memory.learning_insights
        }


