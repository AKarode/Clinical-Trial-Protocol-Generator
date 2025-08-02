"""
Manages structured debates between agents for clinical trial protocol design
"""

from typing import Dict, List, Optional, Any
from datetime import datetime
import json
import logging
from ..models.debate import DebateRound, Argument, DebateResult
from .consensus import ConsensusBuilder

logger = logging.getLogger(__name__)

class DebateManager:
    """Orchestrates structured debates between protocol design agents"""
    
    def __init__(self):
        self.debate_history: List[DebateRound] = []
        self.current_debate_id: Optional[str] = None
        self.consensus_builder = ConsensusBuilder()
        self.max_rounds = 5
        self.consensus_threshold = 0.75
        self.timeout_seconds = 300  # 5 minutes per debate
    
    def run_debate(self, topic: str, description: str, agents: Dict[str, Any], 
                   max_rounds: int = None) -> DebateResult:
        """Run a complete debate on a protocol design topic"""
        
        max_rounds = max_rounds or self.max_rounds
        debate_id = f"debate_{int(datetime.now().timestamp())}"
        self.current_debate_id = debate_id
        
        logger.info(f"Starting debate {debate_id} on topic: {topic}")
        
        try:
            # Initialize debate
            debate_result = DebateResult(
                debate_id=debate_id,
                topic=topic,
                description=description,
                participants=[agent.role for agent in agents.values()],
                start_time=datetime.now(),
                end_time=datetime.now(),  # Will be updated later
                duration_seconds=0,
                rounds=[],
                consensus_score=0.0,
                final_decision="",
                status="in_progress",
                debate_quality_score=0.0,
                convergence_rate=0.0
            )
            
            # Round 1: Initial positions
            initial_round = self._conduct_initial_round(topic, description, agents)
            debate_result.rounds.append(initial_round)
            
            # Calculate initial consensus
            consensus_score = self.consensus_builder.calculate_consensus(initial_round.arguments)
            debate_result.consensus_score = consensus_score
            
            logger.info(f"Initial consensus score: {consensus_score:.2f}")
            
            # Continue with additional rounds if needed
            round_number = 2
            while (consensus_score < self.consensus_threshold and 
                   round_number <= max_rounds):
                
                logger.info(f"Starting round {round_number} (consensus: {consensus_score:.2f})")
                
                # Conduct debate round
                debate_round = self._conduct_debate_round(
                    topic, agents, round_number, debate_result.rounds[-1]
                )
                debate_result.rounds.append(debate_round)
                
                # Recalculate consensus
                all_arguments = []
                for round_data in debate_result.rounds:
                    all_arguments.extend(round_data.arguments)
                
                consensus_score = self.consensus_builder.calculate_consensus(all_arguments)
                debate_result.consensus_score = consensus_score
                
                round_number += 1
            
            # Finalize debate
            debate_result.end_time = datetime.now()
            debate_result.status = "completed"
            debate_result.finalize_debate()
            
            if consensus_score >= self.consensus_threshold:
                debate_result.final_decision = self._generate_consensus_decision(debate_result)
                logger.info(f"Consensus reached! Score: {consensus_score:.2f}")
            else:
                debate_result.final_decision = self._generate_majority_decision(debate_result)
                debate_result.status = "timeout"
                debate_result.finalize_debate()
                logger.warning(f"Debate timeout. Using majority decision. Score: {consensus_score:.2f}")
            
            # Store in history
            self.debate_history.append(debate_result.rounds[-1])  # Store last round for history
            
            return debate_result
            
        except Exception as e:
            logger.error(f"Debate failed: {str(e)}")
            return DebateResult(
                debate_id=debate_id,
                topic=topic,
                description=description,
                participants=[],
                start_time=datetime.now(),
                end_time=datetime.now(),
                duration_seconds=0,
                rounds=[],
                consensus_score=0.0,
                final_decision=f"Debate failed: {str(e)}",
                status="error",
                debate_quality_score=0.0,
                convergence_rate=0.0
            )
    
    def _conduct_initial_round(self, topic: str, description: str, 
                              agents: Dict[str, Any]) -> DebateRound:
        """Conduct the initial round where agents present their positions"""
        
        arguments = []
        
        for agent_name, agent in agents.items():
            try:
                logger.info(f"Getting initial position from {agent_name}")
                
                # Get agent's position
                position_data = agent.generate_position(topic, description)
                
                if not position_data.get('error'):
                    argument = Argument(
                        agent_id=agent_name,
                        agent_role=agent.role,
                        content=position_data.get('response', ''),
                        position_type="initial",
                        reasoning=f"Initial position from {agent.role}",
                        evidence=self._extract_evidence(position_data.get('response', '')),
                        strength=self._calculate_argument_strength(position_data),
                        timestamp=datetime.now(),
                        round_number=1
                    )
                    arguments.append(argument)
                else:
                    logger.error(f"Failed to get position from {agent_name}")
                    
            except Exception as e:
                logger.error(f"Error getting position from {agent_name}: {str(e)}")
        
        return DebateRound(
            round_number=1,
            topic=topic,
            arguments=arguments,
            consensus_score=0.0,  # Will be calculated by consensus builder
            timestamp=datetime.now()
        )
    
    def _conduct_debate_round(self, topic: str, agents: Dict[str, Any], 
                             round_number: int, previous_round: DebateRound) -> DebateRound:
        """Conduct a debate round where agents respond to previous arguments"""
        
        arguments = []
        previous_positions = [arg.model_dump() for arg in previous_round.arguments]
        
        for agent_name, agent in agents.items():
            try:
                logger.info(f"Getting round {round_number} response from {agent_name}")
                
                # Get agent's response to previous round
                response_data = agent.respond_to_debate(topic, previous_positions, round_number)
                
                if not response_data.get('error'):
                    argument = Argument(
                        agent_id=agent_name,
                        agent_role=agent.role,
                        content=response_data.get('response', ''),
                        position_type="response",
                        reasoning=f"Round {round_number} response from {agent.role}",
                        evidence=self._extract_evidence(response_data.get('response', '')),
                        strength=self._calculate_argument_strength(response_data),
                        timestamp=datetime.now(),
                        round_number=round_number,
                        responding_to=[arg.agent_id for arg in previous_round.arguments]
                    )
                    arguments.append(argument)
                    
            except Exception as e:
                logger.error(f"Error getting response from {agent_name}: {str(e)}")
        
        return DebateRound(
            round_number=round_number,
            topic=topic,
            arguments=arguments,
            consensus_score=0.0,  # Will be calculated by consensus builder
            timestamp=datetime.now()
        )
    
    def _extract_evidence(self, response: str) -> List[str]:
        """Extract evidence points from agent response"""
        evidence = []
        
        # Look for evidence sections
        if "EVIDENCE:" in response:
            evidence_section = response.split("EVIDENCE:")[1]
            if "RISKS:" in evidence_section:
                evidence_section = evidence_section.split("RISKS:")[0]
            
            # Split by numbered points or bullet points
            lines = evidence_section.strip().split('\n')
            for line in lines:
                line = line.strip()
                if line and (line.startswith(('1.', '2.', '3.', '4.', '5.', '-', '•'))):
                    evidence.append(line)
        
        return evidence[:5]  # Limit to 5 evidence points
    
    def _calculate_argument_strength(self, argument_data: Dict) -> float:
        """Calculate the strength of an argument based on various factors"""
        
        response = argument_data.get('response', '')
        
        # Base strength
        strength = 0.5
        
        # Increase strength based on content quality
        if len(response) > 200:
            strength += 0.1
        
        # Check for structured response
        structured_sections = ['REASONING:', 'POSITION:', 'EVIDENCE:', 'RISKS:']
        sections_present = sum(1 for section in structured_sections if section in response)
        strength += (sections_present / len(structured_sections)) * 0.2
        
        # Check for specific evidence
        if 'EVIDENCE:' in response and len(self._extract_evidence(response)) >= 3:
            strength += 0.1
        
        # Check for practical considerations
        practical_keywords = ['implementation', 'feasible', 'practical', 'cost', 'timeline']
        if any(keyword in response.lower() for keyword in practical_keywords):
            strength += 0.1
        
        return min(strength, 1.0)  # Cap at 1.0
    
    def _generate_consensus_decision(self, debate_result: DebateResult) -> str:
        """Generate a consensus decision when agents agree"""
        
        # Get the most recent arguments
        latest_round = debate_result.rounds[-1]
        
        # Find common themes
        common_themes = self.consensus_builder.find_common_themes(latest_round.arguments)
        
        decision = f"""
CONSENSUS REACHED (Score: {debate_result.consensus_score:.2f})

Based on collaborative analysis by {len(debate_result.participants)} specialized agents, 
the following decision has been reached for: {debate_result.topic}

AGREED APPROACH:
{common_themes.get('primary_approach', 'Consensus approach identified')}

KEY SUPPORTING EVIDENCE:
{chr(10).join(f"• {evidence}" for evidence in common_themes.get('shared_evidence', [])[:5])}

IMPLEMENTATION CONSIDERATIONS:
{common_themes.get('implementation_notes', 'Standard implementation approach')}

RISK MITIGATION:
{common_themes.get('risk_mitigation', 'Standard risk mitigation measures')}

This decision represents the collective expertise of medical, statistical, regulatory, 
and operational specialists working in collaboration.
        """
        
        return decision.strip()
    
    def _generate_majority_decision(self, debate_result: DebateResult) -> str:
        """Generate a majority decision when consensus isn't reached"""
        
        # Get weighted votes based on agent priority
        weighted_positions = self.consensus_builder.get_weighted_positions(
            debate_result.rounds[-1].arguments
        )
        
        majority_position = max(weighted_positions.items(), key=lambda x: x[1])
        
        decision = f"""
MAJORITY DECISION (Score: {debate_result.consensus_score:.2f})

While full consensus was not reached within the debate timeframe, 
the majority position for: {debate_result.topic}

MAJORITY POSITION:
{majority_position[0]}

DISSENTING OPINIONS NOTED:
Some agents raised alternative approaches that will be documented for future consideration.

RECOMMENDATION:
Proceed with majority position while monitoring for the concerns raised by dissenting agents.
This decision may be revisited based on implementation experience.
        """
        
        return decision.strip()
    
    def get_debate_summary(self, debate_id: str) -> Optional[Dict]:
        """Get a summary of a specific debate"""
        
        # In a real implementation, you'd search through stored debates
        # For now, return summary of current debate if it matches
        if debate_id == self.current_debate_id and self.debate_history:
            latest_round = self.debate_history[-1]
            
            return {
                "debate_id": debate_id,
                "topic": latest_round.topic,
                "total_rounds": latest_round.round_number,
                "participants": len(latest_round.arguments),
                "consensus_score": latest_round.consensus_score,
                "duration_minutes": 5,  # Placeholder
                "argument_count": len(latest_round.arguments),
                "evidence_points": sum(len(arg.evidence) for arg in latest_round.arguments)
            }
        
        return None
    
    def get_all_debate_summaries(self) -> List[Dict]:
        """Get summaries of all debates"""
        summaries = []
        
        for i, round_data in enumerate(self.debate_history):
            summaries.append({
                "debate_id": f"debate_{i}",
                "topic": round_data.topic,
                "round_number": round_data.round_number,
                "consensus_score": round_data.consensus_score,
                "timestamp": round_data.timestamp.isoformat(),
                "participants": len(round_data.arguments)
            })
        
        return summaries
    
    def reset_debates(self):
        """Reset all debate history"""
        self.debate_history.clear()
        self.current_debate_id = None
        logger.info("All debate history cleared")
