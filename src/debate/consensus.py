"""
Consensus building algorithms for multi-agent debates
"""

from typing import Dict, List, Any, Tuple
import re
from collections import Counter, defaultdict
from ..models.debate import Argument
import logging

logger = logging.getLogger(__name__)

class ConsensusBuilder:
    """Builds consensus from multi-agent debate arguments"""
    
    def __init__(self):
        # Agent weights based on tier and priority
        self.agent_weights = {
            "P1": 0.35,  # Tier 1 agents
            "P2": 0.30,  # Tier 2 agents
            "P3": 0.20,  # Tier 3 agents
            "P4": 0.15   # Tier 4 agents
        }
        
        # Topic-specific expertise weights
        self.expertise_weights = {
            "endpoint": {"medical_monitor": 1.5, "regulatory": 1.3, "statistician": 1.4},
            "sample_size": {"statistician": 1.5, "budget_timeline": 1.2, "medical_monitor": 1.1},
            "safety": {"medical_monitor": 1.6, "regulatory": 1.4, "risk_management": 1.3},
            "feasibility": {"site_feasibility": 1.5, "patient_burden": 1.3, "budget_timeline": 1.2},
            "regulatory": {"regulatory": 1.6, "medical_monitor": 1.2, "risk_management": 1.1}
        }
    
    def calculate_consensus(self, arguments: List[Argument]) -> float:
        """Calculate consensus score from 0.0 to 1.0 with safety override"""
        
        if not arguments:
            return 0.0
        
        try:
            # Check for safety-critical rejections first
            safety_rejections = [arg for arg in arguments if hasattr(arg, 'safety_critical') and arg.safety_critical]
            if safety_rejections:
                logger.warning(f"Safety-critical issues found - consensus forced to 0.0")
                return 0.0
            
            # Check for any rejections from key safety agents
            rejections = [arg for arg in arguments if hasattr(arg, 'approval_status') and arg.approval_status == 'REJECTED']
            if rejections:
                # If medical monitor or regulatory rejects, consensus is very low
                critical_rejections = [r for r in rejections if hasattr(r, 'agent') and r.agent in ['Medical Monitor', 'Regulatory Affairs']]
                if critical_rejections:
                    logger.warning(f"Critical agent rejection found - consensus capped at 0.2")
                    return 0.2
            
            # Extract positions and their strengths
            positions = self._extract_positions(arguments)
            
            if not positions:
                return 0.0
            
            # Calculate position similarity matrix
            similarity_matrix = self._calculate_position_similarity(positions)
            
            # Weight by argument strength and agent priority
            weighted_similarities = self._apply_weights(similarity_matrix, arguments)
            
            # Calculate overall consensus score
            consensus_score = self._compute_consensus_score(weighted_similarities)
            
            logger.info(f"Calculated consensus score: {consensus_score:.3f}")
            return consensus_score
            
        except Exception as e:
            logger.error(f"Error calculating consensus: {str(e)}")
            return 0.0
    
    def _extract_positions(self, arguments: List[Argument]) -> List[Dict]:
        """Extract structured positions from arguments"""
        positions = []
        
        for arg in arguments:
            content = arg.content
            
            # Extract key position elements
            position_data = {
                "agent_id": arg.agent_id,
                "agent_role": arg.agent_role,
                "main_position": self._extract_main_position(content),
                "reasoning": self._extract_reasoning(content),
                "evidence": arg.evidence,
                "risks": self._extract_risks(content),
                "alternatives": self._extract_alternatives(content),
                "strength": arg.strength,
                "timestamp": arg.timestamp
            }
            
            positions.append(position_data)
        
        return positions
    
    def _extract_main_position(self, content: str) -> str:
        """Extract the main position from agent content"""
        
        # Look for POSITION: section
        if "POSITION:" in content:
            position_section = content.split("POSITION:")[1]
            
            # Get text until next section
            next_sections = ["EVIDENCE:", "RISKS:", "IMPLEMENTATION:", "ALTERNATIVES:"]
            for section in next_sections:
                if section in position_section:
                    position_section = position_section.split(section)[0]
                    break
            
            return position_section.strip()[:500]  # Limit length
        
        # Fallback: use first paragraph
        paragraphs = content.split('\n\n')
        return paragraphs[0].strip()[:500] if paragraphs else content[:500]
    
    def _extract_reasoning(self, content: str) -> str:
        """Extract reasoning from agent content"""
        
        if "REASONING:" in content:
            reasoning_section = content.split("REASONING:")[1]
            if "POSITION:" in reasoning_section:
                reasoning_section = reasoning_section.split("POSITION:")[0]
            return reasoning_section.strip()[:1000]
        
        return ""
    
    def _extract_risks(self, content: str) -> List[str]:
        """Extract risks from agent content"""
        risks = []
        
        if "RISKS:" in content:
            risks_section = content.split("RISKS:")[1]
            
            # Stop at next section
            next_sections = ["IMPLEMENTATION:", "ALTERNATIVES:", "RECOMMENDATION:"]
            for section in next_sections:
                if section in risks_section:
                    risks_section = risks_section.split(section)[0]
                    break
            
            # Extract risk points
            lines = risks_section.strip().split('\n')
            for line in lines:
                line = line.strip()
                if line and (line.startswith(('1.', '2.', '3.', '4.', '5.', '-', '•'))):
                    risks.append(line)
        
        return risks[:5]
    
    def _extract_alternatives(self, content: str) -> List[str]:
        """Extract alternative approaches from agent content"""
        alternatives = []
        
        if "ALTERNATIVES:" in content:
            alt_section = content.split("ALTERNATIVES:")[1]
            
            # Extract alternative points
            lines = alt_section.strip().split('\n')
            for line in lines:
                line = line.strip()
                if line and (line.startswith(('1.', '2.', '3.', '4.', '5.', '-', '•'))):
                    alternatives.append(line)
        
        return alternatives[:3]
    
    def _calculate_position_similarity(self, positions: List[Dict]) -> List[List[float]]:
        """Calculate similarity matrix between all positions"""
        
        n = len(positions)
        similarity_matrix = [[0.0 for _ in range(n)] for _ in range(n)]
        
        for i in range(n):
            for j in range(n):
                if i == j:
                    similarity_matrix[i][j] = 1.0
                else:
                    similarity = self._calculate_pairwise_similarity(positions[i], positions[j])
                    similarity_matrix[i][j] = similarity
                    similarity_matrix[j][i] = similarity  # Symmetric
        
        return similarity_matrix
    
    def _calculate_pairwise_similarity(self, pos1: Dict, pos2: Dict) -> float:
        """Calculate similarity between two positions"""
        
        similarity_score = 0.0
        
        # Compare main positions (40% weight)
        position_sim = self._text_similarity(pos1["main_position"], pos2["main_position"])
        similarity_score += position_sim * 0.4
        
        # Compare evidence overlap (30% weight)
        evidence_sim = self._evidence_similarity(pos1["evidence"], pos2["evidence"])
        similarity_score += evidence_sim * 0.3
        
        # Compare risk assessments (20% weight)
        risk_sim = self._text_list_similarity(pos1["risks"], pos2["risks"])
        similarity_score += risk_sim * 0.2
        
        # Compare alternatives (10% weight)
        alt_sim = self._text_list_similarity(pos1["alternatives"], pos2["alternatives"])
        similarity_score += alt_sim * 0.1
        
        return similarity_score
    
    def _text_similarity(self, text1: str, text2: str) -> float:
        """Calculate similarity between two text strings"""
        
        if not text1 or not text2:
            return 0.0
        
        # Simple keyword-based similarity
        words1 = set(re.findall(r'\w+', text1.lower()))
        words2 = set(re.findall(r'\w+', text2.lower()))
        
        if not words1 or not words2:
            return 0.0
        
        intersection = len(words1.intersection(words2))
        union = len(words1.union(words2))
        
        return intersection / union if union > 0 else 0.0
    
    def _evidence_similarity(self, evidence1: List[str], evidence2: List[str]) -> float:
        """Calculate similarity between evidence lists"""
        
        if not evidence1 or not evidence2:
            return 0.0
        
        # Calculate pairwise similarities
        max_similarities = []
        
        for ev1 in evidence1:
            similarities = [self._text_similarity(ev1, ev2) for ev2 in evidence2]
            if similarities:
                max_similarities.append(max(similarities))
        
        return sum(max_similarities) / len(max_similarities) if max_similarities else 0.0
    
    def _text_list_similarity(self, list1: List[str], list2: List[str]) -> float:
        """Calculate similarity between two lists of text"""
        
        if not list1 or not list2:
            return 0.0
        
        # Calculate average pairwise similarity
        similarities = []
        
        for text1 in list1:
            for text2 in list2:
                similarities.append(self._text_similarity(text1, text2))
        
        return sum(similarities) / len(similarities) if similarities else 0.0
    
    def _apply_weights(self, similarity_matrix: List[List[float]], 
                      arguments: List[Argument]) -> List[List[float]]:
        """Apply agent weights to similarity matrix"""
        
        n = len(arguments)
        weighted_matrix = [[0.0 for _ in range(n)] for _ in range(n)]
        
        for i in range(n):
            for j in range(n):
                # Get agent weights
                weight_i = self._get_agent_weight(arguments[i])
                weight_j = self._get_agent_weight(arguments[j])
                
                # Combined weight (geometric mean)
                combined_weight = (weight_i * weight_j) ** 0.5
                
                weighted_matrix[i][j] = similarity_matrix[i][j] * combined_weight
        
        return weighted_matrix
    
    def _get_agent_weight(self, argument: Argument) -> float:
        """Get weight for an agent based on priority and expertise"""
        
        # Base weight from agent priority (would need to be passed in or stored)
        base_weight = 0.25  # Default weight
        
        # Topic-specific expertise bonus
        expertise_bonus = 1.0
        
        # Argument strength bonus
        strength_bonus = argument.strength
        
        return base_weight * expertise_bonus * strength_bonus
    
    def _compute_consensus_score(self, weighted_matrix: List[List[float]]) -> float:
        """Compute final consensus score from weighted similarity matrix"""
        
        if not weighted_matrix:
            return 0.0
        
        n = len(weighted_matrix)
        
        # Calculate average pairwise similarity
        total_similarity = 0.0
        pair_count = 0
        
        for i in range(n):
            for j in range(i + 1, n):  # Upper triangle only
                total_similarity += weighted_matrix[i][j]
                pair_count += 1
        
        if pair_count == 0:
            return 1.0 if n == 1 else 0.0
        
        average_similarity = total_similarity / pair_count
        
        # Apply consensus threshold adjustment
        # Boost scores that are close to threshold
        adjusted_score = self._apply_consensus_curve(average_similarity)
        
        return max(0.0, min(1.0, adjusted_score))
    
    def _apply_consensus_curve(self, raw_score: float) -> float:
        """Apply a curve to make consensus more sensitive around threshold"""
        
        # S-curve to make consensus more binary around 0.75 threshold
        threshold = 0.75
        
        if raw_score < threshold:
            # Compress lower scores
            return raw_score * 0.8
        else:
            # Boost higher scores
            excess = raw_score - threshold
            return threshold + (excess * 1.5)
    
    def find_common_themes(self, arguments: List[Argument]) -> Dict[str, Any]:
        """Find common themes across arguments"""
        
        all_positions = [self._extract_main_position(arg.content) for arg in arguments]
        all_evidence = []
        all_risks = []
        
        for arg in arguments:
            all_evidence.extend(arg.evidence)
            all_risks.extend(self._extract_risks(arg.content))
        
        # Find most common keywords in positions
        position_words = []
        for pos in all_positions:
            position_words.extend(re.findall(r'\w+', pos.lower()))
        
        common_words = [word for word, count in Counter(position_words).most_common(10)
                       if count > 1 and len(word) > 3]
        
        return {
            "primary_approach": self._synthesize_approach(all_positions),
            "shared_evidence": self._find_shared_evidence(all_evidence),
            "common_risks": self._find_shared_evidence(all_risks),
            "key_themes": common_words,
            "implementation_notes": "Collaborative implementation approach recommended"
        }
    
    def _synthesize_approach(self, positions: List[str]) -> str:
        """Synthesize a unified approach from multiple positions"""
        
        # Find common action words
        action_words = ["recommend", "suggest", "propose", "implement", "use", "adopt"]
        
        approach_elements = []
        for pos in positions:
            for sentence in pos.split('.'):
                sentence = sentence.strip()
                if any(action in sentence.lower() for action in action_words):
                    approach_elements.append(sentence)
        
        if approach_elements:
            return f"Unified approach incorporating: {'; '.join(approach_elements[:3])}"
        else:
            return "Consensus approach based on collaborative agent analysis"
    
    def _find_shared_evidence(self, evidence_list: List[str]) -> List[str]:
        """Find evidence points that appear across multiple agents"""
        
        # Simple keyword matching
        evidence_keywords = defaultdict(list)
        
        for evidence in evidence_list:
            words = re.findall(r'\w+', evidence.lower())
            for word in words:
                if len(word) > 4:  # Only meaningful words
                    evidence_keywords[word].append(evidence)
        
        # Find evidence with shared keywords
        shared_evidence = []
        for word, evidence_items in evidence_keywords.items():
            if len(evidence_items) > 1:  # Mentioned by multiple agents
                shared_evidence.extend(evidence_items[:2])  # Take first 2
        
        return list(set(shared_evidence))[:5]  # Remove duplicates, limit to 5
    
    def get_weighted_positions(self, arguments: List[Argument]) -> Dict[str, float]:
        """Get positions weighted by agent priority and argument strength"""
        
        position_weights = defaultdict(float)
        
        for arg in arguments:
            position = self._extract_main_position(arg.content)
            weight = arg.strength * self._get_agent_weight(arg)
            
            # Truncate position for grouping
            position_key = position[:100] + "..." if len(position) > 100 else position
            position_weights[position_key] += weight
        
        return dict(position_weights)
    
    def analyze_consensus_quality(self, arguments: List[Argument]) -> Dict[str, Any]:
        """Analyze the quality and characteristics of consensus"""
        
        consensus_score = self.calculate_consensus(arguments)
        
        analysis = {
            "consensus_score": consensus_score,
            "consensus_quality": "high" if consensus_score > 0.8 else "medium" if consensus_score > 0.6 else "low",
            "participant_count": len(arguments),
            "evidence_diversity": len(set(ev for arg in arguments for ev in arg.evidence)),
            "argument_strength_avg": sum(arg.strength for arg in arguments) / len(arguments) if arguments else 0,
            "debate_depth": len([arg for arg in arguments if arg.position_type == "response"]),
            "areas_of_agreement": self.find_common_themes(arguments)["key_themes"][:5],
            "recommendations": []
        }
        
        # Add recommendations based on analysis
        if analysis["consensus_quality"] == "low":
            analysis["recommendations"].append("Consider additional debate rounds")
            analysis["recommendations"].append("Focus on areas of disagreement")
        
        if analysis["evidence_diversity"] < 10:
            analysis["recommendations"].append("Seek additional evidence sources")
        
        return analysis
