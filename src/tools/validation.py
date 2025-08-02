"""
Validation utilities for clinical trial protocols and agents
"""

import json
import logging
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
from pydantic import BaseModel, Field, ValidationError
from ..models.protocol import ClinicalProtocol
from ..models.debate import DebateResult

logger = logging.getLogger(__name__)

class ValidationResult(BaseModel):
    """Result from validation checks"""
    is_valid: bool
    score: float = Field(ge=0.0, le=1.0)
    issues: List[str] = []
    warnings: List[str] = []
    recommendations: List[str] = []
    details: Dict[str, Any] = {}
    timestamp: datetime = Field(default_factory=datetime.now)

class ValidationCategory(BaseModel):
    """Category of validation checks"""
    category: str
    weight: float
    checks: List[str]
    score: float = 0.0
    issues: List[str] = []

class ProtocolValidator:
    """Comprehensive validator for clinical trial protocols"""
    
    def __init__(self):
        self.validation_categories = {
            "scientific_design": ValidationCategory(
                category="Scientific Design",
                weight=0.25,
                checks=[
                    "primary_endpoint_validity",
                    "secondary_endpoint_relevance", 
                    "study_design_appropriateness",
                    "statistical_plan_adequacy"
                ]
            ),
            "regulatory_compliance": ValidationCategory(
                category="Regulatory Compliance",
                weight=0.20,
                checks=[
                    "ich_gcp_compliance",
                    "regulatory_guidance_alignment",
                    "safety_monitoring_adequacy",
                    "data_integrity_requirements"
                ]
            ),
            "operational_feasibility": ValidationCategory(
                category="Operational Feasibility", 
                weight=0.20,
                checks=[
                    "site_feasibility",
                    "patient_recruitment_viability",
                    "budget_reasonableness",
                    "timeline_achievability"
                ]
            ),
            "patient_considerations": ValidationCategory(
                category="Patient Considerations",
                weight=0.15,
                checks=[
                    "patient_burden_assessment",
                    "inclusion_exclusion_balance",
                    "safety_profile_acceptable",
                    "informed_consent_considerations"
                ]
            ),
            "data_quality": ValidationCategory(
                category="Data Quality",
                weight=0.10,
                checks=[
                    "endpoint_measurability",
                    "data_collection_feasibility",
                    "missing_data_planning",
                    "statistical_analysis_alignment"
                ]
            ),
            "risk_management": ValidationCategory(
                category="Risk Management",
                weight=0.10,
                checks=[
                    "risk_identification_completeness",
                    "mitigation_strategy_adequacy", 
                    "contingency_planning",
                    "amendment_risk_assessment"
                ]
            )
        }
    
    def validate_protocol(self, protocol: ClinicalProtocol) -> ValidationResult:
        """Perform comprehensive protocol validation"""
        
        logger.info(f"Starting validation for protocol: {protocol.protocol_id}")
        
        try:
            # Validate each category
            category_results = {}
            overall_issues = []
            overall_warnings = []
            overall_recommendations = []
            
            for cat_name, category in self.validation_categories.items():
                result = self._validate_category(protocol, category)
                category_results[cat_name] = result
                
                overall_issues.extend(result.issues)
                overall_warnings.extend(result.warnings)
                overall_recommendations.extend(result.recommendations)
            
            # Calculate weighted overall score
            total_score = sum(
                result.score * self.validation_categories[cat_name].weight
                for cat_name, result in category_results.items()
            )
            
            # Determine if protocol is valid (score > 0.7 and no critical issues)
            critical_issues = [issue for issue in overall_issues if "CRITICAL" in issue]
            is_valid = total_score >= 0.7 and len(critical_issues) == 0
            
            validation_result = ValidationResult(
                is_valid=is_valid,
                score=total_score,
                issues=overall_issues,
                warnings=overall_warnings,
                recommendations=overall_recommendations,
                details={
                    "category_scores": {cat: result.score for cat, result in category_results.items()},
                    "category_details": {cat: result.details for cat, result in category_results.items()},
                    "validation_summary": self._generate_validation_summary(category_results, total_score)
                }
            )
            
            logger.info(f"Validation completed. Score: {total_score:.2f}, Valid: {is_valid}")
            return validation_result
            
        except Exception as e:
            logger.error(f"Validation failed: {str(e)}")
            return ValidationResult(
                is_valid=False,
                score=0.0,
                issues=[f"CRITICAL: Validation process failed - {str(e)}"],
                details={"error": str(e)}
            )
    
    def _validate_category(self, protocol: ClinicalProtocol, 
                          category: ValidationCategory) -> ValidationResult:
        """Validate a specific category"""
        
        issues = []
        warnings = []
        recommendations = []
        check_scores = []
        details = {}
        
        for check in category.checks:
            try:
                check_result = self._run_validation_check(protocol, check)
                check_scores.append(check_result["score"])
                
                if check_result.get("issues"):
                    issues.extend(check_result["issues"])
                if check_result.get("warnings"):
                    warnings.extend(check_result["warnings"])
                if check_result.get("recommendations"):
                    recommendations.extend(check_result["recommendations"])
                
                details[check] = check_result
                
            except Exception as e:
                logger.error(f"Check {check} failed: {str(e)}")
                check_scores.append(0.0)
                issues.append(f"Validation check '{check}' failed: {str(e)}")
        
        # Calculate category score
        category_score = sum(check_scores) / len(check_scores) if check_scores else 0.0
        
        return ValidationResult(
            is_valid=category_score >= 0.7,
            score=category_score,
            issues=issues,
            warnings=warnings,
            recommendations=recommendations,
            details=details
        )
    
    def _run_validation_check(self, protocol: ClinicalProtocol, check: str) -> Dict[str, Any]:
        """Run individual validation check"""
        
        if check == "primary_endpoint_validity":
            return self._check_primary_endpoint_validity(protocol)
        elif check == "secondary_endpoint_relevance":
            return self._check_secondary_endpoint_relevance(protocol)
        elif check == "study_design_appropriateness":
            return self._check_study_design_appropriateness(protocol)
        elif check == "statistical_plan_adequacy":
            return self._check_statistical_plan_adequacy(protocol)
        elif check == "ich_gcp_compliance":
            return self._check_ich_gcp_compliance(protocol)
        elif check == "regulatory_guidance_alignment":
            return self._check_regulatory_guidance_alignment(protocol)
        elif check == "safety_monitoring_adequacy":
            return self._check_safety_monitoring_adequacy(protocol)
        elif check == "site_feasibility":
            return self._check_site_feasibility(protocol)
        elif check == "patient_recruitment_viability":
            return self._check_patient_recruitment_viability(protocol)
        elif check == "budget_reasonableness":
            return self._check_budget_reasonableness(protocol)
        elif check == "timeline_achievability":
            return self._check_timeline_achievability(protocol)
        elif check == "patient_burden_assessment":
            return self._check_patient_burden_assessment(protocol)
        elif check == "inclusion_exclusion_balance":
            return self._check_inclusion_exclusion_balance(protocol)
        elif check == "safety_profile_acceptable":
            return self._check_safety_profile_acceptable(protocol)
        elif check == "endpoint_measurability":
            return self._check_endpoint_measurability(protocol)
        elif check == "risk_identification_completeness":
            return self._check_risk_identification_completeness(protocol)
        else:
            return {
                "score": 0.5,
                "issues": [f"Unknown validation check: {check}"],
                "details": {}
            }
    
    def _check_primary_endpoint_validity(self, protocol: ClinicalProtocol) -> Dict[str, Any]:
        """Check primary endpoint validity"""
        
        score = 1.0
        issues = []
        warnings = []
        recommendations = []
        
        if not protocol.primary_endpoints:
            issues.append("CRITICAL: No primary endpoint defined")
            score = 0.0
        else:
            primary_ep = protocol.primary_endpoints[0]
            
            # Check endpoint clarity
            if len(primary_ep.description) < 50:
                warnings.append("Primary endpoint description is brief - consider more detail")
                score -= 0.1
            
            # Check measurement method
            if not primary_ep.measurement_method:
                issues.append("Primary endpoint missing measurement method")
                score -= 0.2
            
            # Check timepoint
            if not primary_ep.timepoint:
                issues.append("Primary endpoint missing timepoint specification")
                score -= 0.2
            
            # Check regulatory guidance alignment
            if not primary_ep.regulatory_guidance:
                warnings.append("Consider adding regulatory guidance for primary endpoint")
                score -= 0.1
        
        # Multiple primary endpoints warning
        if len(protocol.primary_endpoints) > 1:
            warnings.append("Multiple primary endpoints may require multiplicity adjustment")
            recommendations.append("Consider hierarchical testing or single composite endpoint")
        
        return {
            "score": max(0.0, score),
            "issues": issues,
            "warnings": warnings,
            "recommendations": recommendations,
            "details": {
                "primary_endpoint_count": len(protocol.primary_endpoints),
                "has_measurement_method": bool(protocol.primary_endpoints[0].measurement_method) if protocol.primary_endpoints else False
            }
        }
    
    def _check_secondary_endpoint_relevance(self, protocol: ClinicalProtocol) -> Dict[str, Any]:
        """Check secondary endpoint relevance"""
        
        score = 1.0
        issues = []
        warnings = []
        recommendations = []
        
        secondary_count = len(protocol.secondary_endpoints)
        
        if secondary_count == 0:
            warnings.append("No secondary endpoints defined - consider supportive endpoints")
            score = 0.7
        elif secondary_count > 10:
            warnings.append("Large number of secondary endpoints may dilute focus")
            recommendations.append("Consider prioritizing most important secondary endpoints")
            score -= 0.1
        
        # Check for patient-reported outcomes
        has_pro = any("patient" in ep.name.lower() or "quality" in ep.name.lower() 
                     for ep in protocol.secondary_endpoints)
        if not has_pro and protocol.phase.value in ["Phase II", "Phase III"]:
            recommendations.append("Consider adding patient-reported outcome measures")
        
        return {
            "score": max(0.0, score),
            "issues": issues,
            "warnings": warnings,
            "recommendations": recommendations,
            "details": {
                "secondary_endpoint_count": secondary_count,
                "has_patient_reported_outcomes": has_pro
            }
        }
    
    def _check_study_design_appropriateness(self, protocol: ClinicalProtocol) -> Dict[str, Any]:
        """Check study design appropriateness"""
        
        score = 1.0
        issues = []
        warnings = []
        recommendations = []
        
        design = protocol.study_design
        phase = protocol.phase.value
        
        # Phase-specific design checks
        if phase == "Phase I":
            if design.randomization and not design.control_type:
                warnings.append("Randomization uncommon in Phase I without control group")
                score -= 0.1
        
        elif phase == "Phase II":
            if not design.randomization and design.control_type == "none":
                warnings.append("Single-arm design acceptable but consider control group")
                recommendations.append("Justify single-arm design with historical data")
        
        elif phase == "Phase III":
            if not design.randomization:
                issues.append("Phase III trials typically require randomization")
                score -= 0.3
            
            if design.control_type == "none":
                issues.append("Phase III trials require appropriate control group")
                score -= 0.3
        
        # Check blinding appropriateness
        if design.blinding == "none" and design.randomization:
            warnings.append("Consider blinding to reduce bias in randomized trials")
            score -= 0.1
        
        return {
            "score": max(0.0, score),
            "issues": issues,
            "warnings": warnings,
            "recommendations": recommendations,
            "details": {
                "design_type": design.design_type,
                "randomized": design.randomization,
                "blinded": design.blinding != "none",
                "has_control": design.control_type != "none"
            }
        }
    
    def _check_statistical_plan_adequacy(self, protocol: ClinicalProtocol) -> Dict[str, Any]:
        """Check statistical analysis plan adequacy"""
        
        score = 1.0
        issues = []
        warnings = []
        recommendations = []
        
        stat_plan = protocol.statistical_plan
        sample_size = protocol.sample_size
        
        # Check sample size justification
        if sample_size.total_sample_size < 10:
            warnings.append("Very small sample size - ensure adequate for objectives")
            score -= 0.2
        
        # Check power calculation
        if sample_size.power < 0.8:
            warnings.append("Statistical power below 80% - consider increasing sample size")
            score -= 0.1
        
        # Check alpha level
        if sample_size.alpha > 0.05:
            warnings.append("Alpha level above 0.05 may not be acceptable to regulators")
            score -= 0.1
        
        # Check missing data handling
        if "missing" not in stat_plan.missing_data_approach.lower():
            issues.append("Missing data approach not clearly specified")
            score -= 0.2
        
        # Check interim analysis plan
        if len(protocol.primary_endpoints) > 0 and not stat_plan.interim_analysis_plan:
            recommendations.append("Consider interim analysis plan for efficacy/futility")
        
        return {
            "score": max(0.0, score),
            "issues": issues,
            "warnings": warnings,
            "recommendations": recommendations,
            "details": {
                "sample_size": sample_size.total_sample_size,
                "power": sample_size.power,
                "alpha": sample_size.alpha,
                "has_interim_plan": bool(stat_plan.interim_analysis_plan)
            }
        }
    
    def _check_ich_gcp_compliance(self, protocol: ClinicalProtocol) -> Dict[str, Any]:
        """Check ICH GCP compliance elements"""
        
        score = 1.0
        issues = []
        warnings = []
        recommendations = []
        
        # Check if protocol has basic GCP elements (simplified check)
        if not protocol.inclusion_criteria:
            issues.append("CRITICAL: Inclusion criteria required for GCP compliance")
            score -= 0.3
        
        if not protocol.exclusion_criteria:
            issues.append("Exclusion criteria required for GCP compliance")
            score -= 0.2
        
        if not protocol.primary_endpoints:
            issues.append("CRITICAL: Primary objectives/endpoints required")
            score -= 0.3
        
        # Check safety monitoring
        if not hasattr(protocol, 'safety_monitoring_plan'):
            warnings.append("Explicit safety monitoring plan recommended")
            score -= 0.1
        
        return {
            "score": max(0.0, score),
            "issues": issues,
            "warnings": warnings,
            "recommendations": recommendations,
            "details": {
                "has_inclusion_criteria": len(protocol.inclusion_criteria) > 0,
                "has_exclusion_criteria": len(protocol.exclusion_criteria) > 0,
                "has_primary_endpoints": len(protocol.primary_endpoints) > 0
            }
        }
    
    def _check_regulatory_guidance_alignment(self, protocol: ClinicalProtocol) -> Dict[str, Any]:
        """Check alignment with regulatory guidance"""
        
        score = 0.8  # Default good score
        issues = []
        warnings = []
        recommendations = []
        
        phase = protocol.phase.value
        indication = protocol.indication.lower()
        
        # Phase-specific regulatory considerations
        if phase == "Phase III":
            if len(protocol.primary_endpoints) > 1:
                warnings.append("Multiple primary endpoints require regulatory discussion")
                recommendations.append("Consider Type A meeting with regulators")
        
        # Indication-specific considerations
        if "oncology" in indication or "cancer" in indication:
            has_os_or_pfs = any("survival" in ep.name.lower() or "progression" in ep.name.lower() 
                              for ep in protocol.primary_endpoints)
            if not has_os_or_pfs and phase == "Phase III":
                warnings.append("Oncology Phase III trials typically use survival endpoints")
                score -= 0.1
        
        return {
            "score": max(0.0, score),
            "issues": issues,
            "warnings": warnings,
            "recommendations": recommendations,
            "details": {
                "phase": phase,
                "indication": protocol.indication,
                "regulatory_considerations_identified": True
            }
        }
    
    def _check_safety_monitoring_adequacy(self, protocol: ClinicalProtocol) -> Dict[str, Any]:
        """Check safety monitoring adequacy"""
        
        score = 0.8  # Default score
        issues = []
        warnings = []
        recommendations = []
        
        # Check if DMC is mentioned for Phase III
        if protocol.phase.value == "Phase III":
            recommendations.append("Data Monitoring Committee (DMC) recommended for Phase III")
        
        # Check risk assessment
        if protocol.risk_assessment.overall_risk_score > 0.8:
            warnings.append("High risk protocol requires enhanced safety monitoring")
            recommendations.append("Consider more frequent safety reviews")
        
        return {
            "score": score,
            "issues": issues,
            "warnings": warnings,
            "recommendations": recommendations,
            "details": {
                "risk_score": protocol.risk_assessment.overall_risk_score,
                "phase": protocol.phase.value
            }
        }
    
    def _check_site_feasibility(self, protocol: ClinicalProtocol) -> Dict[str, Any]:
        """Check site feasibility"""
        
        score = 0.8
        issues = []
        warnings = []
        recommendations = []
        
        # Check site requirements
        if not protocol.site_requirements:
            warnings.append("Site requirements not specified")
            score -= 0.2
        
        # Check patient population vs target enrollment
        target = protocol.sample_size.total_sample_size
        if target > 1000:
            warnings.append("Large enrollment target requires many sites")
            recommendations.append("Ensure adequate site network available")
        
        return {
            "score": score,
            "issues": issues,
            "warnings": warnings,
            "recommendations": recommendations,
            "details": {
                "target_enrollment": target,
                "site_requirements_defined": len(protocol.site_requirements) > 0
            }
        }
    
    def _check_patient_recruitment_viability(self, protocol: ClinicalProtocol) -> Dict[str, Any]:
        """Check patient recruitment viability"""
        
        score = 0.8
        issues = []
        warnings = []
        recommendations = []
        
        # Check inclusion/exclusion balance
        inclusion_count = len(protocol.inclusion_criteria)
        exclusion_count = len(protocol.exclusion_criteria)
        
        if exclusion_count > inclusion_count * 2:
            warnings.append("High number of exclusion criteria may limit recruitment")
            score -= 0.1
        
        # Check enrollment timeline
        enrollment_months = protocol.timeline.enrollment_months
        target_enrollment = protocol.sample_size.total_sample_size
        
        if enrollment_months > 0:
            enrollment_rate = target_enrollment / enrollment_months
            if enrollment_rate > 50:  # More than 50 patients per month
                warnings.append("Aggressive enrollment timeline - verify feasibility")
                score -= 0.1
        
        return {
            "score": score,
            "issues": issues,
            "warnings": warnings,
            "recommendations": recommendations,
            "details": {
                "inclusion_criteria_count": inclusion_count,
                "exclusion_criteria_count": exclusion_count,
                "target_enrollment": target_enrollment,
                "enrollment_months": enrollment_months
            }
        }
    
    def _check_budget_reasonableness(self, protocol: ClinicalProtocol) -> Dict[str, Any]:
        """Check budget reasonableness"""
        
        score = 0.8
        issues = []
        warnings = []
        recommendations = []
        
        budget = protocol.budget_estimate
        per_patient_cost = budget.per_patient_cost
        total_budget = budget.total_budget
        
        # Rough reasonableness checks
        if per_patient_cost < 1000:
            warnings.append("Per-patient cost seems low - verify completeness")
            score -= 0.1
        elif per_patient_cost > 100000:
            warnings.append("High per-patient cost - ensure justification")
        
        # Check contingency
        if budget.contingency_percentage < 0.10:
            recommendations.append("Consider higher contingency percentage (10-20%)")
        
        return {
            "score": score,
            "issues": issues,
            "warnings": warnings,
            "recommendations": recommendations,
            "details": {
                "total_budget": total_budget,
                "per_patient_cost": per_patient_cost,
                "contingency_percentage": budget.contingency_percentage
            }
        }
    
    def _check_timeline_achievability(self, protocol: ClinicalProtocol) -> Dict[str, Any]:
        """Check timeline achievability"""
        
        score = 0.8
        issues = []
        warnings = []
        recommendations = []
        
        timeline = protocol.timeline
        total_months = timeline.total_duration_months
        
        # Check if timeline components add up
        component_sum = (timeline.startup_months + timeline.enrollment_months + 
                        timeline.treatment_months + timeline.followup_months + 
                        timeline.analysis_months)
        
        if component_sum > total_months * 1.2:  # Allow some overlap
            warnings.append("Timeline components don't align with total duration")
            score -= 0.1
        
        # Check for very aggressive timelines
        if timeline.startup_months < 3:
            warnings.append("Startup timeline may be aggressive")
            score -= 0.1
        
        return {
            "score": score,
            "issues": issues,
            "warnings": warnings,
            "recommendations": recommendations,
            "details": {
                "total_duration_months": total_months,
                "startup_months": timeline.startup_months,
                "enrollment_months": timeline.enrollment_months
            }
        }
    
    # Placeholder implementations for remaining checks
    def _check_patient_burden_assessment(self, protocol: ClinicalProtocol) -> Dict[str, Any]:
        return {"score": 0.8, "issues": [], "warnings": [], "recommendations": [], "details": {}}
    
    def _check_inclusion_exclusion_balance(self, protocol: ClinicalProtocol) -> Dict[str, Any]:
        return {"score": 0.8, "issues": [], "warnings": [], "recommendations": [], "details": {}}
    
    def _check_safety_profile_acceptable(self, protocol: ClinicalProtocol) -> Dict[str, Any]:
        return {"score": 0.8, "issues": [], "warnings": [], "recommendations": [], "details": {}}
    
    def _check_endpoint_measurability(self, protocol: ClinicalProtocol) -> Dict[str, Any]:
        return {"score": 0.8, "issues": [], "warnings": [], "recommendations": [], "details": {}}
    
    def _check_risk_identification_completeness(self, protocol: ClinicalProtocol) -> Dict[str, Any]:
        return {"score": 0.8, "issues": [], "warnings": [], "recommendations": [], "details": {}}
    
    def _generate_validation_summary(self, category_results: Dict, total_score: float) -> str:
        """Generate validation summary"""
        
        summary = f"Protocol Validation Summary\n"
        summary += f"Overall Score: {total_score:.2f}/1.0\n\n"
        
        for cat_name, result in category_results.items():
            summary += f"{cat_name}: {result.score:.2f}\n"
        
        summary += f"\nValidation completed at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        
        return summary

class AgentValidator:
    """Validator for agent performance and outputs"""
    
    def __init__(self):
        self.validation_criteria = {
            "response_quality": 0.3,
            "evidence_quality": 0.25,
            "expertise_alignment": 0.2,
            "collaboration_effectiveness": 0.15,
            "consistency": 0.1
        }
    
    def validate_agent_response(self, agent_id: str, response: str, 
                               topic: str, expected_expertise: str) -> ValidationResult:
        """Validate individual agent response"""
        
        issues = []
        warnings = []
        recommendations = []
        scores = {}
        
        # Check response length
        if len(response) < 100:
            issues.append("Response too brief - lacks detail")
            scores["response_quality"] = 0.3
        elif len(response) > 5000:
            warnings.append("Response very long - consider being more concise")
            scores["response_quality"] = 0.8
        else:
            scores["response_quality"] = 1.0
        
        # Check for structured response
        required_sections = ["POSITION:", "EVIDENCE:", "REASONING:"]
        sections_present = sum(1 for section in required_sections if section in response)
        scores["structure"] = sections_present / len(required_sections)
        
        if scores["structure"] < 0.7:
            warnings.append("Response lacks recommended structure")
        
        # Check evidence quality (simplified)
        evidence_indicators = ["study", "data", "research", "trial", "evidence"]
        evidence_count = sum(1 for indicator in evidence_indicators 
                           if indicator in response.lower())
        scores["evidence_quality"] = min(1.0, evidence_count / 5)
        
        # Check expertise alignment (simplified keyword matching)
        expertise_keywords = {
            "medical": ["safety", "efficacy", "clinical", "patient", "medical"],
            "statistical": ["power", "sample size", "analysis", "statistical", "significance"],
            "regulatory": ["fda", "guidance", "compliance", "regulatory", "approval"]
        }
        
        relevant_keywords = expertise_keywords.get(expected_expertise.lower(), [])
        keyword_count = sum(1 for keyword in relevant_keywords 
                          if keyword in response.lower())
        scores["expertise_alignment"] = min(1.0, keyword_count / len(relevant_keywords)) if relevant_keywords else 0.5
        
        # Calculate overall score
        overall_score = sum(scores.values()) / len(scores)
        
        return ValidationResult(
            is_valid=overall_score >= 0.6,
            score=overall_score,
            issues=issues,
            warnings=warnings,
            recommendations=recommendations,
            details={
                "response_length": len(response),
                "structure_score": scores["structure"],
                "evidence_score": scores["evidence_quality"],
                "expertise_score": scores["expertise_alignment"],
                "individual_scores": scores
            }
        )
    
    def validate_debate_quality(self, debate_result: DebateResult) -> ValidationResult:
        """Validate overall debate quality"""
        
        issues = []
        warnings = []
        recommendations = []
        
        # Check participation
        if len(debate_result.participants) < 3:
            warnings.append("Limited participation in debate")
        
        # Check consensus achievement
        if debate_result.consensus_score < 0.6:
            issues.append("Low consensus achieved")
            recommendations.append("Consider additional debate rounds or expert input")
        
        # Check debate duration
        if debate_result.duration_seconds and debate_result.duration_seconds < 60:
            warnings.append("Very brief debate - may lack depth")
        
        # Check evidence diversity
        if debate_result.unique_evidence < 5:
            warnings.append("Limited evidence presented")
            recommendations.append("Encourage agents to provide more supporting evidence")
        
        overall_score = (
            min(1.0, len(debate_result.participants) / 5) * 0.2 +
            debate_result.consensus_score * 0.4 +
            min(1.0, debate_result.unique_evidence / 10) * 0.2 +
            (debate_result.debate_quality_score or 0.7) * 0.2
        )
        
        return ValidationResult(
            is_valid=overall_score >= 0.7,
            score=overall_score,
            issues=issues,
            warnings=warnings,
            recommendations=recommendations,
            details={
                "participants": len(debate_result.participants),
                "consensus_score": debate_result.consensus_score,
                "unique_evidence": debate_result.unique_evidence,
                "debate_quality": debate_result.debate_quality_score
            }
        )
    
    def validate_agent_performance(self, agent_id: str, 
                                 performance_metrics: Dict[str, Any]) -> ValidationResult:
        """Validate agent performance metrics"""
        
        # Extract key metrics
        response_rate = performance_metrics.get("response_rate", 0.0)
        avg_response_quality = performance_metrics.get("avg_response_quality", 0.0)
        expertise_consistency = performance_metrics.get("expertise_consistency", 0.0)
        collaboration_score = performance_metrics.get("collaboration_score", 0.0)
        
        issues = []
        warnings = []
        recommendations = []
        
        # Check response rate
        if response_rate < 0.8:
            issues.append("Low response rate - agent may be failing")
        elif response_rate < 0.9:
            warnings.append("Response rate could be improved")
        
        # Check response quality
        if avg_response_quality < 0.6:
            issues.append("Poor average response quality")
            recommendations.append("Review agent prompts and training")
        
        # Check expertise consistency
        if expertise_consistency < 0.7:
            warnings.append("Agent responses lack consistency with stated expertise")
        
        # Calculate overall performance score
        performance_score = (
            response_rate * 0.3 +
            avg_response_quality * 0.4 +
            expertise_consistency * 0.2 +
            collaboration_score * 0.1
        )
        
        return ValidationResult(
            is_valid=performance_score >= 0.7,
            score=performance_score,
            issues=issues,
            warnings=warnings,
            recommendations=recommendations,
            details={
                "response_rate": response_rate,
                "avg_response_quality": avg_response_quality,
                "expertise_consistency": expertise_consistency,
                "collaboration_score": collaboration_score,
                "performance_score": performance_score
            }
        )
