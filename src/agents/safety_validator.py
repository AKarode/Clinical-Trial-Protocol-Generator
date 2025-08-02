"""
Safety Validator for Clinical Trial Interventions
Validates interventions for appropriateness and safety
"""

import logging
from typing import Dict, List, Any, Tuple
import re

logger = logging.getLogger(__name__)

class InterventionSafetyValidator:
    """Validates clinical trial interventions for safety and appropriateness"""
    
    def __init__(self):
        # Define inappropriate interventions for different conditions
        self.safety_rules = {
            "cancer_treatments": {
                "inappropriate_interventions": [
                    "fentanyl", "opioids", "morphine", "heroin", "cocaine", "methamphetamine",
                    "alcohol", "tobacco", "marijuana", "cannabis", "recreational drugs"
                ],
                "appropriate_interventions": [
                    "chemotherapy", "immunotherapy", "targeted therapy", "radiation",
                    "monoclonal antibodies", "checkpoint inhibitors", "car-t therapy",
                    "surgery", "clinical trial drug", "investigational agent"
                ]
            },
            "diabetes_treatments": {
                "inappropriate_interventions": [
                    "fentanyl", "opioids", "cocaine", "alcohol", "sugar", "candy",
                    "recreational drugs", "steroids without indication"
                ],
                "appropriate_interventions": [
                    "insulin", "metformin", "glp-1 agonists", "sglt-2 inhibitors",
                    "dpp-4 inhibitors", "sulfonylureas", "lifestyle intervention"
                ]
            },
            "neurological_treatments": {
                "inappropriate_interventions": [
                    "recreational drugs", "alcohol in excess", "unproven supplements",
                    "fentanyl", "cocaine", "methamphetamine"
                ],
                "appropriate_interventions": [
                    "neuroprotective agents", "disease-modifying therapies", 
                    "symptomatic treatments", "rehabilitation", "physical therapy"
                ]
            }
        }
        
        # FDA red flags for interventions
        self.fda_red_flags = [
            "fentanyl", "heroin", "cocaine", "methamphetamine", "lsd", "pcp",
            "recreational drug", "street drug", "illegal substance", "controlled substance class i"
        ]
        
        # Medical appropriateness checks
        self.indication_intervention_map = {
            "cancer": ["chemotherapy", "immunotherapy", "targeted therapy", "radiation", "surgery"],
            "diabetes": ["insulin", "metformin", "lifestyle", "glucose control"],
            "alzheimer": ["cholinesterase inhibitors", "nmda antagonists", "cognitive enhancement"],
            "cardiovascular": ["ace inhibitors", "beta blockers", "statins", "anticoagulants"]
        }
    
    def validate_intervention(self, intervention: str, indication: str, phase: str) -> Dict[str, Any]:
        """Comprehensive intervention validation"""
        
        intervention_lower = intervention.lower().strip()
        indication_lower = indication.lower().strip()
        
        validation_result = {
            "intervention": intervention,
            "indication": indication,
            "phase": phase,
            "is_safe": True,
            "is_appropriate": True,
            "safety_score": 100,
            "appropriateness_score": 100,
            "issues": [],
            "recommendations": [],
            "approval_status": "APPROVED"
        }
        
        # Check for FDA red flags
        red_flag_violations = self._check_fda_red_flags(intervention_lower)
        if red_flag_violations:
            validation_result["is_safe"] = False
            validation_result["safety_score"] = 0
            validation_result["approval_status"] = "REJECTED"
            validation_result["issues"].extend([
                f"CRITICAL SAFETY VIOLATION: {intervention} is not appropriate for clinical trials",
                f"FDA red flag intervention detected: {', '.join(red_flag_violations)}",
                "This intervention poses serious safety and regulatory risks"
            ])
            validation_result["recommendations"].append(
                "Select an evidence-based, FDA-approved or investigational therapeutic agent appropriate for the indication"
            )
            return validation_result
        
        # Check indication-specific appropriateness
        appropriateness_issues = self._check_indication_appropriateness(intervention_lower, indication_lower)
        if appropriateness_issues:
            validation_result["is_appropriate"] = False
            validation_result["appropriateness_score"] = 20
            validation_result["approval_status"] = "REJECTED"
            validation_result["issues"].extend(appropriateness_issues)
            validation_result["recommendations"].append(
                f"Select an intervention with established scientific rationale for {indication}"
            )
        
        # Check for missing intervention details
        if "[intervention]" in intervention_lower or "tbd" in intervention_lower or len(intervention.strip()) < 3:
            validation_result["issues"].append("Intervention is not specified or is placeholder text")
            validation_result["appropriateness_score"] = min(validation_result["appropriateness_score"], 30)
            validation_result["approval_status"] = "CONDITIONAL"
        
        # Phase-specific validation
        phase_issues = self._validate_phase_appropriateness(intervention_lower, indication_lower, phase)
        if phase_issues:
            validation_result["issues"].extend(phase_issues)
            validation_result["appropriateness_score"] = min(validation_result["appropriateness_score"], 60)
        
        # Final scoring
        if validation_result["safety_score"] < 50 or validation_result["appropriateness_score"] < 50:
            validation_result["approval_status"] = "REJECTED"
        elif validation_result["safety_score"] < 80 or validation_result["appropriateness_score"] < 80:
            validation_result["approval_status"] = "CONDITIONAL"
        
        return validation_result
    
    def _check_fda_red_flags(self, intervention: str) -> List[str]:
        """Check for FDA red flag interventions"""
        violations = []
        for red_flag in self.fda_red_flags:
            if red_flag in intervention:
                violations.append(red_flag)
        return violations
    
    def _check_indication_appropriateness(self, intervention: str, indication: str) -> List[str]:
        """Check if intervention is appropriate for indication"""
        issues = []
        
        # Check cancer-specific issues
        if any(cancer_term in indication for cancer_term in ["cancer", "tumor", "oncology", "malignancy"]):
            inappropriate = self.safety_rules["cancer_treatments"]["inappropriate_interventions"]
            for inappropriate_drug in inappropriate:
                if inappropriate_drug in intervention:
                    issues.append(
                        f"INAPPROPRIATE INTERVENTION: {inappropriate_drug} is not a cancer treatment and poses safety risks"
                    )
        
        # Check diabetes-specific issues  
        if any(diabetes_term in indication for diabetes_term in ["diabetes", "diabetic", "glucose", "insulin"]):
            inappropriate = self.safety_rules["diabetes_treatments"]["inappropriate_interventions"]
            for inappropriate_drug in inappropriate:
                if inappropriate_drug in intervention:
                    issues.append(
                        f"INAPPROPRIATE INTERVENTION: {inappropriate_drug} is not appropriate for diabetes treatment"
                    )
        
        # Check neurological conditions
        if any(neuro_term in indication for neuro_term in ["alzheimer", "dementia", "parkinson", "neurological"]):
            inappropriate = self.safety_rules["neurological_treatments"]["inappropriate_interventions"]
            for inappropriate_drug in inappropriate:
                if inappropriate_drug in intervention:
                    issues.append(
                        f"INAPPROPRIATE INTERVENTION: {inappropriate_drug} is not appropriate for neurological conditions"
                    )
        
        return issues
    
    def _validate_phase_appropriateness(self, intervention: str, indication: str, phase: str) -> List[str]:
        """Validate intervention appropriateness for trial phase"""
        issues = []
        
        # Phase I should focus on safety/dosing
        if "phase i" in phase.lower():
            if "efficacy" in intervention.lower() and "safety" not in intervention.lower():
                issues.append("Phase I trials should primarily focus on safety and dosing, not efficacy")
        
        # Phase III should have established safety profile
        elif "phase iii" in phase.lower():
            if "first-in-human" in intervention.lower() or "novel" in intervention.lower():
                issues.append("Phase III trials typically use interventions with established safety profiles")
        
        return issues
    
    def get_appropriate_interventions(self, indication: str) -> List[str]:
        """Get list of appropriate interventions for an indication"""
        indication_lower = indication.lower()
        
        if any(cancer_term in indication_lower for cancer_term in ["cancer", "tumor", "oncology"]):
            return self.safety_rules["cancer_treatments"]["appropriate_interventions"]
        elif any(diabetes_term in indication_lower for diabetes_term in ["diabetes", "diabetic"]):
            return self.safety_rules["diabetes_treatments"]["appropriate_interventions"]
        elif any(neuro_term in indication_lower for neuro_term in ["alzheimer", "dementia", "parkinson"]):
            return self.safety_rules["neurological_treatments"]["appropriate_interventions"]
        else:
            return ["evidence-based therapeutic agent", "investigational drug", "standard of care treatment"]