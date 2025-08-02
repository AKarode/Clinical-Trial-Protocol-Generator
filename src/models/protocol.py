"""
Data models for clinical trial protocols
"""

from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any
from datetime import datetime
from enum import Enum

class ProtocolPhase(str, Enum):
    PHASE_I = "Phase I"
    PHASE_II = "Phase II"
    PHASE_III = "Phase III"
    PHASE_IV = "Phase IV"

class StudyType(str, Enum):
    INTERVENTIONAL = "Interventional"
    OBSERVATIONAL = "Observational"
    EXPANDED_ACCESS = "Expanded Access"

class EndpointType(str, Enum):
    PRIMARY = "Primary"
    SECONDARY = "Secondary"
    EXPLORATORY = "Exploratory"

class Endpoint(BaseModel):
    """Clinical trial endpoint definition"""
    name: str = Field(..., description="Endpoint name")
    type: EndpointType = Field(..., description="Endpoint type")
    description: str = Field(..., description="Detailed endpoint description")
    timepoint: str = Field(..., description="When endpoint is assessed")
    measurement_method: str = Field(..., description="How endpoint is measured")
    statistical_plan: Optional[str] = Field(None, description="Statistical analysis plan")
    rationale: Optional[str] = Field(None, description="Scientific rationale")
    regulatory_guidance: Optional[str] = Field(None, description="Regulatory considerations")

class InclusionCriterion(BaseModel):
    """Patient inclusion criterion"""
    criterion: str = Field(..., description="Inclusion criterion text")
    rationale: str = Field(..., description="Scientific rationale")
    measurement_method: Optional[str] = Field(None, description="How to assess")
    priority: str = Field(default="standard", description="Priority level")

class ExclusionCriterion(BaseModel):
    """Patient exclusion criterion"""
    criterion: str = Field(..., description="Exclusion criterion text")
    rationale: str = Field(..., description="Safety or scientific rationale")
    category: str = Field(..., description="Category (safety, efficacy, operational)")
    severity: str = Field(default="standard", description="Severity level")

class SampleSize(BaseModel):
    """Sample size calculation details"""
    total_sample_size: int = Field(..., description="Total planned enrollment")
    power: float = Field(..., description="Statistical power (e.g., 0.80)")
    alpha: float = Field(..., description="Type I error rate (e.g., 0.05)")
    effect_size: float = Field(..., description="Expected effect size")
    dropout_rate: float = Field(..., description="Expected dropout rate")
    stratification_factors: List[str] = Field(default=[], description="Stratification variables")
    interim_analyses: Optional[int] = Field(None, description="Number of interim analyses")
    rationale: str = Field(..., description="Sample size rationale")

class StudyDesign(BaseModel):
    """Study design specifications"""
    design_type: str = Field(..., description="Study design type")
    randomization: bool = Field(..., description="Is study randomized")
    blinding: str = Field(..., description="Blinding approach")
    control_type: str = Field(..., description="Control group type")
    treatment_arms: List[Dict[str, Any]] = Field(..., description="Treatment arms details")
    study_duration: str = Field(..., description="Total study duration")
    follow_up_period: str = Field(..., description="Follow-up duration")
    visit_schedule: List[Dict[str, Any]] = Field(..., description="Visit schedule")
    adaptive_features: List[str] = Field(default=[], description="Adaptive design features")

class StatisticalPlan(BaseModel):
    """Statistical analysis plan"""
    primary_analysis: str = Field(..., description="Primary analysis method")
    secondary_analyses: List[str] = Field(..., description="Secondary analysis methods")
    interim_analysis_plan: Optional[str] = Field(None, description="Interim analysis plan")
    missing_data_approach: str = Field(..., description="Missing data handling")
    multiplicity_adjustment: Optional[str] = Field(None, description="Multiple testing adjustment")
    subgroup_analyses: List[str] = Field(default=[], description="Planned subgroup analyses")
    sensitivity_analyses: List[str] = Field(default=[], description="Sensitivity analyses")

class SiteRequirement(BaseModel):
    """Clinical site requirements"""
    site_type: str = Field(..., description="Type of site required")
    minimum_experience: str = Field(..., description="Minimum site experience")
    required_capabilities: List[str] = Field(..., description="Required site capabilities")
    patient_population: str = Field(..., description="Required patient population")
    geographic_requirements: Optional[str] = Field(None, description="Geographic constraints")
    regulatory_requirements: List[str] = Field(..., description="Regulatory requirements")

class BudgetEstimate(BaseModel):
    """Trial budget estimation"""
    total_budget: float = Field(..., description="Total estimated budget")
    per_patient_cost: float = Field(..., description="Cost per patient")
    site_costs: float = Field(..., description="Site-related costs")
    drug_costs: float = Field(..., description="Drug supply costs")
    monitoring_costs: float = Field(..., description="Monitoring costs")
    regulatory_costs: float = Field(..., description="Regulatory costs")
    overhead_costs: float = Field(..., description="Overhead costs")
    contingency_percentage: float = Field(default=0.15, description="Contingency percentage")
    cost_breakdown: Dict[str, float] = Field(..., description="Detailed cost breakdown")

class Timeline(BaseModel):
    """Study timeline"""
    total_duration_months: int = Field(..., description="Total study duration")
    startup_months: int = Field(..., description="Study startup duration")
    enrollment_months: int = Field(..., description="Enrollment period")
    treatment_months: int = Field(..., description="Treatment period")
    followup_months: int = Field(..., description="Follow-up period")
    analysis_months: int = Field(..., description="Analysis and reporting")
    key_milestones: List[Dict[str, Any]] = Field(..., description="Key timeline milestones")
    critical_path: List[str] = Field(..., description="Critical path activities")

class RiskAssessment(BaseModel):
    """Risk assessment and mitigation"""
    overall_risk_score: float = Field(..., description="Overall risk score 0-1")
    risk_categories: Dict[str, float] = Field(..., description="Risk by category")
    key_risks: List[Dict[str, Any]] = Field(..., description="Key risk factors")
    mitigation_strategies: List[Dict[str, Any]] = Field(..., description="Risk mitigation plans")
    amendment_risk_score: float = Field(..., description="Protocol amendment risk")
    contingency_plans: List[str] = Field(..., description="Contingency plans")

class DebateSummary(BaseModel):
    """Summary of agent debates"""
    total_debates: int = Field(default=0, description="Number of debates conducted")
    average_consensus_score: float = Field(default=0.85, description="Average consensus across debates")
    key_decision_points: List[str] = Field(default_factory=list, description="Major decision points debated")
    agent_contributions: Dict[str, int] = Field(default_factory=dict, description="Contributions by agent")
    debate_duration_minutes: int = Field(default=30, description="Total debate duration")
    consensus_achieved: bool = Field(default=True, description="Whether consensus was reached")

class ClinicalProtocol(BaseModel):
    """Complete clinical trial protocol"""
    
    # Basic Information
    protocol_id: str = Field(..., description="Unique protocol identifier")
    title: str = Field(..., description="Protocol title")
    version: str = Field(default="1.0", description="Protocol version")
    phase: ProtocolPhase = Field(..., description="Clinical trial phase")
    study_type: StudyType = Field(default=StudyType.INTERVENTIONAL, description="Study type")
    indication: str = Field(..., description="Medical indication")
    sponsor: str = Field(default="TBD", description="Study sponsor")
    
    # Scientific Design
    primary_endpoints: List[Endpoint] = Field(..., description="Primary endpoints")
    secondary_endpoints: List[Endpoint] = Field(default=[], description="Secondary endpoints")
    exploratory_endpoints: List[Endpoint] = Field(default=[], description="Exploratory endpoints")
    
    # Patient Population
    inclusion_criteria: List[InclusionCriterion] = Field(..., description="Inclusion criteria")
    exclusion_criteria: List[ExclusionCriterion] = Field(..., description="Exclusion criteria")
    target_population: str = Field(..., description="Target patient population")
    
    # Study Design
    sample_size: SampleSize = Field(..., description="Sample size calculations")
    study_design: StudyDesign = Field(..., description="Study design details")
    statistical_plan: StatisticalPlan = Field(..., description="Statistical analysis plan")
    
    # Operations
    site_requirements: List[SiteRequirement] = Field(..., description="Site requirements")
    budget_estimate: BudgetEstimate = Field(..., description="Budget estimation")
    timeline: Timeline = Field(..., description="Study timeline")
    
    # Quality and Risk
    risk_assessment: RiskAssessment = Field(..., description="Risk assessment")
    
    # AI System Outputs
    amendments_prevented: List[str] = Field(default=[], description="Potential amendments prevented")
    consensus_score: float = Field(..., description="Overall consensus score")
    debate_summary: DebateSummary = Field(default_factory=DebateSummary, description="Summary of agent debates")
    cost_savings_estimate: int = Field(..., description="Estimated cost savings")
    
    # Metadata
    created_at: datetime = Field(default_factory=datetime.now, description="Creation timestamp")
    last_modified: datetime = Field(default_factory=datetime.now, description="Last modification")
    created_by_system: str = Field(default="Multi-Agent AI", description="Creation system")
    validation_status: str = Field(default="pending", description="Validation status")
    
    # Quality Metrics
    quality_score: Optional[float] = Field(None, description="Overall protocol quality score")
    completeness_score: Optional[float] = Field(None, description="Protocol completeness score")
    feasibility_score: Optional[float] = Field(None, description="Implementation feasibility score")
    
    def calculate_quality_metrics(self) -> Dict[str, float]:
        """Calculate quality metrics for the protocol"""
        
        # Completeness score
        required_fields = [
            self.primary_endpoints, self.inclusion_criteria, self.exclusion_criteria,
            self.sample_size, self.study_design, self.statistical_plan
        ]
        completeness = sum(1 for field in required_fields if field) / len(required_fields)
        
        # Quality score based on consensus and completeness
        quality = (self.consensus_score * 0.6) + (completeness * 0.4)
        
        # Feasibility score (placeholder - would be calculated based on various factors)
        feasibility = max(0.0, min(1.0, self.consensus_score - 0.1))
        
        self.completeness_score = completeness
        self.quality_score = quality
        self.feasibility_score = feasibility
        
        return {
            "completeness": completeness,
            "quality": quality,
            "feasibility": feasibility
        }
    
    def get_protocol_summary(self) -> Dict[str, Any]:
        """Get a comprehensive summary of the protocol"""
        return {
            "protocol_id": self.protocol_id,
            "title": self.title,
            "phase": self.phase.value,
            "indication": self.indication,
            "total_endpoints": len(self.primary_endpoints) + len(self.secondary_endpoints),
            "sample_size": self.sample_size.total_sample_size,
            "duration_months": self.timeline.total_duration_months,
            "total_budget": self.budget_estimate.total_budget,
            "per_patient_cost": self.budget_estimate.per_patient_cost,
            "estimated_cost": self.budget_estimate.total_budget,
            "consensus_score": self.consensus_score,
            "quality_score": self.quality_score,
            "amendment_risk": self.risk_assessment.amendment_risk_score,
            "primary_endpoints": [ep.name for ep in self.primary_endpoints],
            "secondary_endpoints": [ep.name for ep in self.secondary_endpoints] if self.secondary_endpoints else [],
            "inclusion_criteria_count": len(self.inclusion_criteria),
            "exclusion_criteria_count": len(self.exclusion_criteria),
            "site_requirements_count": len(self.site_requirements) if self.site_requirements else 0,
            "cost_savings": self.cost_savings_estimate,
            "enrollment_timeline": f"{self.timeline.enrollment_months} months",
            "treatment_duration": f"{self.timeline.treatment_months} months"
        }
    
    def export_for_review(self) -> Dict[str, Any]:
        """Export protocol data for regulatory review"""
        return {
            "protocol_identification": {
                "id": self.protocol_id,
                "title": self.title,
                "version": self.version,
                "phase": self.phase.value
            },
            "study_objectives": {
                "primary_endpoints": [ep.model_dump() for ep in self.primary_endpoints],
                "secondary_endpoints": [ep.model_dump() for ep in self.secondary_endpoints]
            },
            "study_design": self.study_design.model_dump(),
            "patient_population": {
                "inclusion_criteria": [ic.model_dump() for ic in self.inclusion_criteria],
                "exclusion_criteria": [ec.model_dump() for ec in self.exclusion_criteria]
            },
            "statistical_considerations": self.statistical_plan.model_dump(),
            "ai_system_validation": {
                "consensus_score": self.consensus_score,
                "debate_summary": self.debate_summary.model_dump(),
                "quality_metrics": self.calculate_quality_metrics()
            }
        }
