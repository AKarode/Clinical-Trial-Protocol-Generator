"""
Review Coordinator for Protocol Review Process
Coordinates all expert agents to review generated protocols
"""

from typing import Dict, List, Optional, Any
from datetime import datetime
import logging
from .agent_factory import AgentFactory
from ..models.protocol import ClinicalProtocol
from ..models.debate import DebateResult, Argument, ArgumentType

logger = logging.getLogger(__name__)

class ProtocolReviewCoordinator:
    """Coordinates comprehensive protocol review by all expert agents"""
    
    def __init__(self):
        self.agent_factory = AgentFactory()
        self.review_results = {}
        self.amendment_risks = []
        self.consensus_score = 0.0
        
    def conduct_comprehensive_review(self, protocol: ClinicalProtocol, 
                                   selected_agents: List[str] = None) -> Dict[str, Any]:
        """Conduct comprehensive review of generated protocol by all agents"""
        
        try:
            logger.info(f"Starting comprehensive review of protocol {protocol.protocol_id}")
            
            # Create all required agents
            if selected_agents is None:
                # Use all high-priority agents for comprehensive review
                selected_agents = [
                    'medical_monitor', 'statistician', 'regulatory',
                    'site_feasibility', 'patient_burden', 'budget_timeline',
                    'data_management', 'technology_innovation', 'supply_chain',
                    'ethics_diversity', 'risk_management', 'competitive_intelligence'
                ]
            
            agents = self.agent_factory.create_selected_agents(selected_agents)
            logger.info(f"Created {len(agents)} agents for review")
            
            # Conduct systematic reviews by focus area
            review_areas = {
                "endpoints_and_design": ["medical_monitor", "statistician", "regulatory"],
                "feasibility_and_operations": ["site_feasibility", "patient_burden", "budget_timeline"],
                "implementation_and_technology": ["data_management", "technology_innovation", "supply_chain"],
                "risk_and_compliance": ["ethics_diversity", "risk_management", "regulatory"],
                "competitive_positioning": ["competitive_intelligence", "medical_monitor"]
            }
            
            comprehensive_results = {}
            all_amendment_risks = []
            
            for area, agent_names in review_areas.items():
                logger.info(f"Reviewing {area}")
                area_results = self._conduct_area_review(protocol, agents, agent_names, area)
                comprehensive_results[area] = area_results
                
                # Collect amendment risks
                area_risks = area_results.get('amendment_risks', [])
                all_amendment_risks.extend(area_risks)
            
            # Calculate overall consensus and amendment risk
            overall_consensus = self._calculate_overall_consensus(comprehensive_results)
            amendment_risk_score = self._calculate_amendment_risk(all_amendment_risks)
            
            # Generate comprehensive recommendations
            recommendations = self._generate_recommendations(comprehensive_results, all_amendment_risks)
            
            # Create final review summary
            review_summary = {
                "protocol_id": protocol.protocol_id,
                "review_timestamp": datetime.now().isoformat(),
                "participating_agents": selected_agents,
                "review_areas": list(review_areas.keys()),
                "overall_consensus": overall_consensus,
                "amendment_risk_score": amendment_risk_score,
                "total_risks_identified": len(all_amendment_risks),
                "high_priority_risks": len([r for r in all_amendment_risks if r.get('priority') == 'high']),
                "detailed_results": comprehensive_results,
                "amendment_risks": all_amendment_risks,
                "recommendations": recommendations,
                "cost_impact_estimate": self._estimate_cost_impact(all_amendment_risks),
                "review_quality_score": self._calculate_review_quality(comprehensive_results)
            }
            
            logger.info(f"Review completed. Consensus: {overall_consensus:.2f}, Amendment risk: {amendment_risk_score:.2f}")
            return review_summary
            
        except Exception as e:
            logger.error(f"Comprehensive review failed: {str(e)}")
            raise
    
    def _conduct_area_review(self, protocol: ClinicalProtocol, agents: Dict, 
                           agent_names: List[str], area: str) -> Dict[str, Any]:
        """Conduct review for a specific focus area"""
        
        area_agents = {name: agents[name] for name in agent_names if name in agents}
        if not area_agents:
            return {"error": f"No agents available for {area}"}
        
        # Define area-specific review focus
        review_focus = {
            "endpoints_and_design": {
                "focus": "Clinical endpoints, statistical design, regulatory acceptability",
                "key_questions": [
                    "Are the endpoints appropriate and regulatory-acceptable?",
                    "Is the statistical design robust for the intended analysis?",
                    "Are there regulatory risks that could require amendments?"
                ]
            },
            "feasibility_and_operations": {
                "focus": "Site feasibility, patient recruitment, budget and timeline",
                "key_questions": [
                    "Is the protocol feasible for clinical sites?",
                    "Will patient burden affect recruitment and retention?",
                    "Are budget and timeline estimates realistic?"
                ]
            },
            "implementation_and_technology": {
                "focus": "Data management, technology integration, supply chain",
                "key_questions": [
                    "Is the data collection strategy optimal?",
                    "Can technology enhance the protocol?",
                    "Are there supply chain risks?"
                ]
            },
            "risk_and_compliance": {
                "focus": "Ethics, diversity, risk management, regulatory compliance",
                "key_questions": [
                    "Does the protocol meet ethical standards?",
                    "Is the patient population diverse and representative?",
                    "What are the major risk factors?"
                ]
            },
            "competitive_positioning": {
                "focus": "Competitive landscape and differentiation",
                "key_questions": [
                    "How does this protocol compare to competitors?",
                    "Are there competitive advantages or risks?"
                ]
            }
        }
        
        area_config = review_focus.get(area, {"focus": "General review", "key_questions": []})
        
        # Get reviews from each agent in the area
        agent_reviews = {}
        amendment_risks = []
        
        for agent_name, agent in area_agents.items():
            try:
                # Create comprehensive review prompt
                review_prompt = self._create_review_prompt(protocol, area_config, agent.role)
                
                # Get agent's review
                agent_review = agent.validate_protocol_element({
                    "protocol": protocol.model_dump(),
                    "focus_area": area,
                    "review_prompt": review_prompt
                })
                
                agent_reviews[agent_name] = agent_review
                
                # Extract amendment risks from review
                risks = self._extract_amendment_risks(agent_review, agent_name, area)
                amendment_risks.extend(risks)
                
            except Exception as e:
                logger.error(f"Review failed for {agent_name}: {str(e)}")
                agent_reviews[agent_name] = {"error": str(e)}
        
        # Calculate area consensus
        area_consensus = self._calculate_area_consensus(agent_reviews)
        
        return {
            "area": area,
            "focus": area_config["focus"],
            "participating_agents": list(area_agents.keys()),
            "agent_reviews": agent_reviews,
            "area_consensus": area_consensus,
            "amendment_risks": amendment_risks,
            "key_findings": self._summarize_area_findings(agent_reviews, area),
            "recommendations": self._generate_area_recommendations(agent_reviews, area)
        }
    
    def _create_review_prompt(self, protocol: ClinicalProtocol, area_config: Dict, agent_role: str) -> str:
        """Create detailed review prompt for specific area and agent"""
        
        prompt = f"""
As a {agent_role}, conduct a comprehensive review of this clinical trial protocol focusing on {area_config['focus']}.

PROTOCOL SUMMARY:
- Title: {protocol.title}
- Phase: {protocol.phase.value}
- Indication: {protocol.indication}
- Sample Size: {protocol.sample_size.total_sample_size}
- Primary Endpoint: {protocol.primary_endpoints[0].name if protocol.primary_endpoints else 'Not specified'}

KEY REVIEW QUESTIONS:
{chr(10).join(['- ' + q for q in area_config['key_questions']])}

REVIEW REQUIREMENTS:
1. PROTOCOL ASSESSMENT: Rate the protocol elements from your expertise (1-10 scale)
2. AMENDMENT RISKS: Identify specific elements that could require future amendments
3. COST IMPACT: Estimate potential cost impact of identified issues
4. RECOMMENDATIONS: Provide specific, actionable recommendations
5. APPROVAL STATUS: Provide overall recommendation (APPROVE/CONDITIONAL/REJECT)

Focus on identifying issues that could lead to costly protocol amendments and regulatory delays.
Be specific about what needs to be changed and why.
"""
        
        return prompt
    
    def _extract_amendment_risks(self, agent_review: Dict, agent_name: str, area: str) -> List[Dict]:
        """Extract potential amendment risks from agent review"""
        
        risks = []
        review_content = agent_review.get('validation', '')
        
        # Parse common risk indicators from review text
        risk_indicators = [
            "amendment", "change", "modify", "revise", "issue", "concern", 
            "problem", "risk", "challenge", "regulatory", "feasibility"
        ]
        
        # Look for issues mentioned in the review
        if any(indicator in review_content.lower() for indicator in risk_indicators):
            # Extract specific risks (simplified - would use NLP in production)
            risk_severity = "medium"
            if "major" in review_content.lower() or "significant" in review_content.lower():
                risk_severity = "high"
            elif "minor" in review_content.lower() or "small" in review_content.lower():
                risk_severity = "low"
            
            risks.append({
                "risk_id": f"{agent_name}_{area}_{len(risks)+1}",
                "agent": agent_name,
                "area": area,
                "severity": risk_severity,
                "description": f"Potential {area} issues identified by {agent_name}",
                "likelihood": 0.6,  # Default likelihood
                "cost_impact": self._estimate_risk_cost_impact(risk_severity),
                "timeline_impact_days": self._estimate_timeline_impact(risk_severity)
            })
        
        return risks
    
    def _estimate_risk_cost_impact(self, severity: str) -> int:
        """Estimate cost impact of amendment risk"""
        impact_mapping = {
            "low": 50000,
            "medium": 200000,
            "high": 500000
        }
        return impact_mapping.get(severity, 200000)
    
    def _estimate_timeline_impact(self, severity: str) -> int:
        """Estimate timeline impact in days"""
        impact_mapping = {
            "low": 30,
            "medium": 90,
            "high": 180
        }
        return impact_mapping.get(severity, 90)
    
    def _calculate_area_consensus(self, agent_reviews: Dict) -> float:
        """Calculate consensus score for a review area"""
        
        if not agent_reviews:
            return 0.0
        
        # Extract approval ratings (simplified)
        scores = []
        for review in agent_reviews.values():
            if not review.get('error'):
                # Parse validation score if present
                validation = review.get('validation', '')
                if 'VALIDATION_SCORE:' in validation:
                    try:
                        score_line = validation.split('VALIDATION_SCORE:')[1].split('\n')[0]
                        score = float(score_line.strip()) / 100.0  # Convert to 0-1 scale
                        scores.append(score)
                    except:
                        scores.append(0.7)  # Default score
                else:
                    scores.append(0.7)  # Default score
        
        return sum(scores) / len(scores) if scores else 0.0
    
    def _calculate_overall_consensus(self, comprehensive_results: Dict) -> float:
        """Calculate overall consensus across all review areas"""
        
        area_scores = []
        area_weights = {
            "endpoints_and_design": 0.30,
            "feasibility_and_operations": 0.25,
            "implementation_and_technology": 0.20,
            "risk_and_compliance": 0.15,
            "competitive_positioning": 0.10
        }
        
        for area, results in comprehensive_results.items():
            if not results.get('error'):
                consensus = results.get('area_consensus', 0.0)
                weight = area_weights.get(area, 0.2)
                area_scores.append(consensus * weight)
        
        return sum(area_scores) if area_scores else 0.0
    
    def _calculate_amendment_risk(self, amendment_risks: List[Dict]) -> float:
        """Calculate overall amendment risk score"""
        
        if not amendment_risks:
            return 0.1  # Low risk if no issues found
        
        # Calculate weighted risk based on severity and likelihood
        total_risk = 0.0
        for risk in amendment_risks:
            severity_weight = {"low": 0.3, "medium": 0.6, "high": 1.0}.get(risk.get('severity', 'medium'), 0.6)
            likelihood = risk.get('likelihood', 0.5)
            total_risk += severity_weight * likelihood
        
        # Normalize to 0-1 scale
        max_possible_risk = len(amendment_risks) * 1.0
        normalized_risk = min(1.0, total_risk / max_possible_risk) if max_possible_risk > 0 else 0.0
        
        return normalized_risk
    
    def _generate_recommendations(self, comprehensive_results: Dict, amendment_risks: List[Dict]) -> List[Dict]:
        """Generate comprehensive recommendations based on all reviews"""
        
        recommendations = []
        
        # High-priority recommendations from high-severity risks
        high_risks = [r for r in amendment_risks if r.get('severity') == 'high']
        for risk in high_risks:
            recommendations.append({
                "priority": "high",
                "area": risk.get('area'),
                "recommendation": f"Address {risk.get('description')} to prevent costly amendments",
                "rationale": "High-severity risk identified by expert review",
                "estimated_savings": risk.get('cost_impact', 0)
            })
        
        # Area-specific recommendations
        for area, results in comprehensive_results.items():
            if results.get('area_consensus', 0) < 0.7:  # Low consensus areas need attention
                recommendations.append({
                    "priority": "medium",
                    "area": area,
                    "recommendation": f"Improve consensus in {area} through additional specification",
                    "rationale": f"Low consensus score ({results.get('area_consensus', 0):.2f}) indicates potential issues",
                    "estimated_savings": 100000
                })
        
        # Cost optimization recommendations
        total_risk_cost = sum(r.get('cost_impact', 0) for r in amendment_risks)
        if total_risk_cost > 1000000:
            recommendations.append({
                "priority": "high",
                "area": "overall",
                "recommendation": "Conduct additional protocol optimization to reduce amendment risk",
                "rationale": f"Total estimated amendment cost risk: ${total_risk_cost:,}",
                "estimated_savings": int(total_risk_cost * 0.7)  # 70% of risk cost
            })
        
        return recommendations
    
    def _summarize_area_findings(self, agent_reviews: Dict, area: str) -> List[str]:
        """Summarize key findings from area review"""
        
        findings = []
        
        for agent_name, review in agent_reviews.items():
            if not review.get('error'):
                validation = review.get('validation', '')
                
                # Extract key points (simplified)
                if 'ISSUES_FOUND:' in validation:
                    issues = validation.split('ISSUES_FOUND:')[1].split('RECOMMENDATIONS:')[0].strip()
                    if issues and issues != "None":
                        findings.append(f"{agent_name}: {issues}")
        
        if not findings:
            findings.append(f"No major issues identified in {area}")
        
        return findings
    
    def _generate_area_recommendations(self, agent_reviews: Dict, area: str) -> List[str]:
        """Generate recommendations for specific area"""
        
        recommendations = []
        
        for agent_name, review in agent_reviews.items():
            if not review.get('error'):
                validation = review.get('validation', '')
                
                # Extract recommendations (simplified)
                if 'RECOMMENDATIONS:' in validation:
                    recs = validation.split('RECOMMENDATIONS:')[1].split('APPROVAL_STATUS:')[0].strip()
                    if recs and recs != "None":
                        recommendations.append(f"{agent_name}: {recs}")
        
        return recommendations
    
    def _estimate_cost_impact(self, amendment_risks: List[Dict]) -> Dict[str, Any]:
        """Estimate total cost impact of identified risks"""
        
        total_cost_risk = sum(r.get('cost_impact', 0) for r in amendment_risks)
        total_timeline_risk = sum(r.get('timeline_impact_days', 0) for r in amendment_risks)
        
        # Calculate potential savings from preventing amendments
        prevention_savings = int(total_cost_risk * 0.8)  # Assume 80% of risk costs can be prevented
        
        return {
            "total_amendment_cost_risk": total_cost_risk,
            "total_timeline_risk_days": total_timeline_risk,
            "potential_prevention_savings": prevention_savings,
            "roi_of_upfront_review": prevention_savings / max(500000, 1),  # Assume $500K review cost
            "cost_breakdown": {
                "high_severity_risks": sum(r.get('cost_impact', 0) for r in amendment_risks if r.get('severity') == 'high'),
                "medium_severity_risks": sum(r.get('cost_impact', 0) for r in amendment_risks if r.get('severity') == 'medium'),
                "low_severity_risks": sum(r.get('cost_impact', 0) for r in amendment_risks if r.get('severity') == 'low')
            }
        }
    
    def _calculate_review_quality(self, comprehensive_results: Dict) -> float:
        """Calculate quality score of the review process"""
        
        # Quality factors
        coverage_score = len(comprehensive_results) / 5.0  # 5 review areas
        participation_score = sum(1 for r in comprehensive_results.values() if not r.get('error')) / len(comprehensive_results)
        
        # Depth score based on findings
        depth_score = 0.0
        for results in comprehensive_results.values():
            if results.get('amendment_risks'):
                depth_score += len(results['amendment_risks']) / 10.0  # Normalize
        depth_score = min(1.0, depth_score / len(comprehensive_results))
        
        overall_quality = (coverage_score * 0.3 + participation_score * 0.4 + depth_score * 0.3)
        return min(1.0, overall_quality)
    
    def get_review_summary_for_display(self, review_results: Dict) -> Dict[str, Any]:
        """Format review results for UI display"""
        
        return {
            "protocol_id": review_results.get('protocol_id'),
            "overall_score": f"{review_results.get('overall_consensus', 0):.1%}",
            "amendment_risk": f"{review_results.get('amendment_risk_score', 0):.1%}",
            "total_risks": review_results.get('total_risks_identified', 0),
            "high_priority_risks": review_results.get('high_priority_risks', 0),
            "potential_savings": f"${review_results.get('cost_impact_estimate', {}).get('potential_prevention_savings', 0):,}",
            "review_quality": f"{review_results.get('review_quality_score', 0):.1%}",
            "top_recommendations": review_results.get('recommendations', [])[:3],
            "areas_reviewed": len(review_results.get('detailed_results', {})),
            "agents_participated": len(review_results.get('participating_agents', []))
        }