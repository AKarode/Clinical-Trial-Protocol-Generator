"""
Data models for agent debates and consensus building
"""

from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any
from datetime import datetime
from enum import Enum

class ArgumentType(str, Enum):
    INITIAL = "initial"
    RESPONSE = "response"
    COUNTER = "counter"
    CONSENSUS = "consensus"

class DebateStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    TIMEOUT = "timeout"
    ERROR = "error"

class Argument(BaseModel):
    """Individual argument in a debate"""
    
    agent_id: str = Field(..., description="Agent identifier")
    agent_role: str = Field(..., description="Agent role/title")
    content: str = Field(..., description="Full argument content")
    position_type: ArgumentType = Field(..., description="Type of argument")
    
    # Structured argument components
    reasoning: Optional[str] = Field(None, description="Agent's reasoning")
    evidence: List[str] = Field(default=[], description="Supporting evidence")
    risks: List[str] = Field(default=[], description="Identified risks")
    alternatives: List[str] = Field(default=[], description="Alternative approaches")
    
    # Metadata
    strength: float = Field(..., description="Argument strength score 0-1")
    confidence: float = Field(default=0.8, description="Agent confidence 0-1")
    timestamp: datetime = Field(default_factory=datetime.now, description="Timestamp")
    round_number: int = Field(..., description="Debate round number")
    
    # Relationships
    responding_to: List[str] = Field(default=[], description="Agent IDs being responded to")
    citations: List[str] = Field(default=[], description="Evidence citations")
    
    def extract_components(self) -> Dict[str, Any]:
        """Extract structured components from content"""
        components = {
            "reasoning": "",
            "position": "",
            "evidence": [],
            "risks": [],
            "implementation": "",
            "alternatives": []
        }
        
        content = self.content
        
        # Extract sections
        sections = {
            "REASONING:": "reasoning",
            "POSITION:": "position", 
            "EVIDENCE:": "evidence",
            "RISKS:": "risks",
            "IMPLEMENTATION:": "implementation",
            "ALTERNATIVES:": "alternatives"
        }
        
        for marker, key in sections.items():
            if marker in content:
                section_content = content.split(marker)[1]
                
                # Find next section to truncate
                next_sections = [m for m in sections.keys() if m != marker]
                for next_marker in next_sections:
                    if next_marker in section_content:
                        section_content = section_content.split(next_marker)[0]
                        break
                
                if key in ["evidence", "risks", "alternatives"]:
                    # Parse list items
                    lines = section_content.strip().split('\n')
                    items = []
                    for line in lines:
                        line = line.strip()
                        if line and (line.startswith(('1.', '2.', '3.', '4.', '5.', '-', '•'))):
                            items.append(line)
                    components[key] = items
                else:
                    components[key] = section_content.strip()
        
        return components

class DebateRound(BaseModel):
    """Single round of debate"""
    
    round_number: int = Field(..., description="Round number")
    topic: str = Field(..., description="Debate topic")
    arguments: List[Argument] = Field(..., description="Arguments in this round")
    consensus_score: float = Field(..., description="Consensus score for this round")
    timestamp: datetime = Field(default_factory=datetime.now, description="Round timestamp")
    
    # Round analysis
    participant_count: int = Field(default=0, description="Number of participants")
    new_evidence_count: int = Field(default=0, description="New evidence introduced")
    agreement_points: List[str] = Field(default=[], description="Points of agreement")
    disagreement_points: List[str] = Field(default=[], description="Points of disagreement")
    
    def analyze_round(self) -> Dict[str, Any]:
        """Analyze the debate round"""
        
        if not self.arguments:
            return {"error": "No arguments to analyze"}
        
        # Update basic metrics
        self.participant_count = len(self.arguments)
        
        # Count evidence
        total_evidence = sum(len(arg.evidence) for arg in self.arguments)
        self.new_evidence_count = total_evidence
        
        # Analyze agreement/disagreement (simplified)
        all_content = " ".join([arg.content for arg in self.arguments])
        
        # Look for agreement indicators
        agreement_indicators = ["agree", "consensus", "support", "align", "concur"]
        disagreement_indicators = ["disagree", "concern", "issue", "problem", "contrary"]
        
        agreement_count = sum(all_content.lower().count(word) for word in agreement_indicators)
        disagreement_count = sum(all_content.lower().count(word) for word in disagreement_indicators)
        
        return {
            "round_number": self.round_number,
            "participants": self.participant_count,
            "consensus_score": self.consensus_score,
            "evidence_count": self.new_evidence_count,
            "agreement_signals": agreement_count,
            "disagreement_signals": disagreement_count,
            "content_length": len(all_content),
            "avg_argument_strength": sum(arg.strength for arg in self.arguments) / len(self.arguments)
        }

class DebateResult(BaseModel):
    """Complete debate result"""
    
    debate_id: str = Field(..., description="Unique debate identifier")
    topic: str = Field(..., description="Debate topic")
    description: str = Field(..., description="Debate description")
    participants: List[str] = Field(..., description="Participating agent roles")
    
    # Timing
    start_time: datetime = Field(..., description="Debate start time")
    end_time: Optional[datetime] = Field(None, description="Debate end time")
    duration_seconds: Optional[int] = Field(None, description="Total duration")
    
    # Debate content
    rounds: List[DebateRound] = Field(..., description="All debate rounds")
    consensus_score: float = Field(..., description="Final consensus score")
    final_decision: str = Field(..., description="Final decision text")
    
    # Metadata
    status: DebateStatus = Field(..., description="Debate status")
    total_arguments: int = Field(default=0, description="Total argument count")
    unique_evidence: int = Field(default=0, description="Unique evidence count")
    
    # Quality metrics
    debate_quality_score: Optional[float] = Field(None, description="Overall debate quality")
    convergence_rate: Optional[float] = Field(None, description="How quickly consensus was reached")
    
    def finalize_debate(self):
        """Finalize debate with calculated metrics"""
        
        if self.end_time:
            self.duration_seconds = int((self.end_time - self.start_time).total_seconds())
        
        # Calculate total arguments
        self.total_arguments = sum(len(round.arguments) for round in self.rounds)
        
        # Calculate unique evidence count
        all_evidence = set()
        for round_data in self.rounds:
            for arg in round_data.arguments:
                all_evidence.update(arg.evidence)
        self.unique_evidence = len(all_evidence)
        
        # Calculate quality metrics
        self._calculate_quality_metrics()
    
    def _calculate_quality_metrics(self):
        """Calculate debate quality metrics"""
        
        if not self.rounds:
            self.debate_quality_score = 0.0
            self.convergence_rate = 0.0
            return
        
        # Quality based on participation, evidence, and consensus
        participation_score = min(1.0, self.total_arguments / (len(self.participants) * 2))
        evidence_score = min(1.0, self.unique_evidence / 10)
        consensus_factor = self.consensus_score
        
        self.debate_quality_score = (participation_score * 0.3 + 
                                   evidence_score * 0.3 + 
                                   consensus_factor * 0.4)
        
        # Convergence rate (how quickly consensus improved)
        if len(self.rounds) > 1:
            initial_consensus = self.rounds[0].consensus_score
            final_consensus = self.rounds[-1].consensus_score
            consensus_improvement = final_consensus - initial_consensus
            rounds_taken = len(self.rounds)
            
            # Higher score for faster convergence
            self.convergence_rate = max(0.0, consensus_improvement / rounds_taken)
        else:
            self.convergence_rate = self.consensus_score
    
    def get_debate_summary(self) -> Dict[str, Any]:
        """Get a comprehensive debate summary"""
        
        return {
            "debate_id": self.debate_id,
            "topic": self.topic,
            "outcome": {
                "status": self.status.value,
                "consensus_score": self.consensus_score,
                "decision": self.final_decision[:200] + "..." if len(self.final_decision) > 200 else self.final_decision
            },
            "participation": {
                "agents": self.participants,
                "total_arguments": self.total_arguments,
                "rounds": len(self.rounds),
                "duration_minutes": round(self.duration_seconds / 60) if self.duration_seconds else 0
            },
            "content_quality": {
                "unique_evidence": self.unique_evidence,
                "debate_quality": self.debate_quality_score,
                "convergence_rate": self.convergence_rate
            },
            "timeline": {
                "start": self.start_time.isoformat(),
                "end": self.end_time.isoformat() if self.end_time else None
            }
        }
    
    def export_transcript(self) -> str:
        """Export a readable debate transcript"""
        
        transcript = f"""
CLINICAL TRIAL PROTOCOL DEBATE TRANSCRIPT
Topic: {self.topic}
Date: {self.start_time.strftime('%Y-%m-%d %H:%M:%S')}
Participants: {', '.join(self.participants)}
Final Consensus Score: {self.consensus_score:.2f}

{'-' * 80}

"""
        
        for round_data in self.rounds:
            transcript += f"\nROUND {round_data.round_number}\n"
            transcript += f"Consensus Score: {round_data.consensus_score:.2f}\n"
            transcript += f"Timestamp: {round_data.timestamp.strftime('%Y-%m-%d %H:%M:%S')}\n"
            transcript += "-" * 40 + "\n\n"
            
            for arg in round_data.arguments:
                transcript += f"[{arg.agent_role}] (Strength: {arg.strength:.2f})\n"
                transcript += f"{arg.content}\n\n"
                
                if arg.evidence:
                    transcript += "Evidence:\n"
                    for evidence in arg.evidence:
                        transcript += f"  • {evidence}\n"
                    transcript += "\n"
        
        transcript += f"\n{'-' * 80}\n"
        transcript += f"FINAL DECISION:\n{self.final_decision}\n"
        transcript += f"\nDebate completed with {self.status.value} status.\n"
        
        return transcript

class ConsensusMetrics(BaseModel):
    """Metrics for measuring consensus quality"""
    
    agreement_score: float = Field(..., description="Level of agreement 0-1")
    evidence_convergence: float = Field(..., description="Evidence alignment 0-1") 
    implementation_feasibility: float = Field(..., description="Implementation agreement 0-1")
    risk_assessment_alignment: float = Field(..., description="Risk assessment agreement 0-1")
    
    # Weighted overall score
    overall_consensus: float = Field(..., description="Weighted consensus score 0-1")
    
    # Quality indicators
    debate_depth: int = Field(..., description="Number of substantive exchanges")
    evidence_quality: float = Field(..., description="Quality of evidence presented")
    expert_participation: float = Field(..., description="Level of expert engagement")
    
    def calculate_overall_consensus(self, weights: Optional[Dict[str, float]] = None) -> float:
        """Calculate weighted overall consensus score"""
        
        if weights is None:
            weights = {
                "agreement": 0.3,
                "evidence": 0.25,
                "implementation": 0.25,
                "risk": 0.2
            }
        
        self.overall_consensus = (
            self.agreement_score * weights["agreement"] +
            self.evidence_convergence * weights["evidence"] +
            self.implementation_feasibility * weights["implementation"] +
            self.risk_assessment_alignment * weights["risk"]
        )
        
        return self.overall_consensus
