"""
Enhanced Protocol Models with Validation and Consistency
"""

from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field, validator
from datetime import datetime
import uuid

class InterventionDetails(BaseModel):
    """Detailed intervention specification"""
    name: str = Field(..., description="INN or brand name")
    compound_number: Optional[str] = Field(None, description="Company compound identifier")
    dose: str = Field(..., description="Dose and unit (e.g., '200 mg')")
    route: str = Field(..., description="Route of administration")
    frequency: str = Field(..., description="Dosing frequency")
    formulation: str = Field(..., description="Drug formulation")
    comparator: Optional[str] = Field(None, description="Control arm details")
    
    @validator('name')
    def validate_name(cls, v):
        if not v or v.strip() in ['', 'TBD', 'Investigational Product']:
            raise ValueError("Intervention name cannot be blank or placeholder")
        return v.strip()
    
    @validator('dose')
    def validate_dose(cls, v):
        if not v or 'TBD' in v:
            raise ValueError("Dose must be specified")
        return v

class StudyConstants(BaseModel):
    """Centralized study constants to ensure consistency"""
    protocol_id: str = Field(..., description="Unique protocol identifier")
    title: str = Field(..., description="Full protocol title")
    brief_title: str = Field(..., description="Brief title for registries")
    phase: str = Field(..., description="Study phase")
    indication: str = Field(..., description="Primary indication")
    line_of_therapy: str = Field(..., description="Line of therapy (1L, 2L, etc.)")
    total_sample_size: int = Field(..., description="Total planned enrollment")
    total_duration_months: int = Field(..., description="Total study duration")
    primary_completion_months: int = Field(..., description="Primary endpoint completion")
    follow_up_months: int = Field(..., description="Follow-up duration")
    statistical_power: float = Field(0.8, description="Statistical power")
    alpha_level: float = Field(0.05, description="Type I error rate")
    effect_size: float = Field(..., description="Expected effect size")
    
    @validator('protocol_id')
    def validate_protocol_id(cls, v):
        if not v or 'TBD' in v:
            # Generate if not provided
            return f"PROT-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:8].upper()}"
        return v
    
    @validator('total_sample_size')
    def validate_sample_size(cls, v):
        if v <= 0:
            raise ValueError("Sample size must be positive")
        return v

class ScheduleOfActivities(BaseModel):
    """Schedule of Activities (SoA) table"""
    visit_name: str
    visit_window: str
    procedures: List[str]
    assessments: List[str]
    study_day: Optional[str] = None
    
class RegulatoryIdentifiers(BaseModel):
    """Regulatory identifiers for submissions"""
    nct_number: Optional[str] = Field(None, description="ClinicalTrials.gov identifier")
    eudract_number: Optional[str] = Field(None, description="EU Clinical Trials Register")
    ind_number: Optional[str] = Field(None, description="IND number")
    who_utrial_number: Optional[str] = Field(None, description="WHO Universal Trial Number")
    other_identifiers: Dict[str, str] = Field(default_factory=dict)

class DSMBPlan(BaseModel):
    """Data Safety Monitoring Board plan"""
    frequency: str = Field(..., description="Meeting frequency")
    composition: List[str] = Field(..., description="DSMB member expertise")
    stopping_rules: List[str] = Field(..., description="Predefined stopping criteria")
    interim_analyses: List[Dict] = Field(..., description="Planned interim analyses")
    
class EnhancedProtocol(BaseModel):
    """Enhanced protocol model with validation and consistency"""
    
    # Core constants (single source of truth)
    constants: StudyConstants
    
    # Detailed intervention
    intervention: InterventionDetails
    
    # Regulatory information
    regulatory_ids: RegulatoryIdentifiers = Field(default_factory=RegulatoryIdentifiers)
    
    # Schedule of activities
    schedule_of_activities: List[ScheduleOfActivities] = Field(default_factory=list)
    
    # Enhanced monitoring
    dsmb_plan: Optional[DSMBPlan] = None
    
    # Statistical plan (references constants)
    calculated_sample_size: Optional[int] = None
    sample_size_rationale: str = Field(..., description="Sample size justification")
    
    # Validation metadata
    validation_timestamp: datetime = Field(default_factory=datetime.now)
    validation_version: str = Field(default="1.0")
    
    class Config:
        use_enum_values = True
        validate_assignment = True
    
    @validator('calculated_sample_size', always=True)
    def calculate_sample_size(cls, v, values):
        """Auto-calculate sample size from statistical parameters"""
        if 'constants' in values:
            constants = values['constants']
            # Simplified calculation - real implementation would use scipy.stats
            import math
            
            power = constants.statistical_power
            alpha = constants.alpha_level
            effect_size = constants.effect_size
            
            # Cohen's d formula for two-sample t-test
            z_alpha = 1.96 if alpha == 0.05 else 2.58
            z_beta = 0.84 if power == 0.8 else 1.28
            
            n_per_group = 2 * ((z_alpha + z_beta) / effect_size) ** 2
            calculated = int(math.ceil(n_per_group * 2))
            
            # Check consistency with declared sample size
            declared = constants.total_sample_size
            if abs(calculated - declared) / declared > 0.05:
                # Log warning but don't fail validation
                print(f"Warning: Calculated N ({calculated}) differs from declared N ({declared})")
            
            return calculated
        return v
    
    def get_duration_consistency_check(self) -> Dict[str, Any]:
        """Check duration consistency across sections"""
        
        total_duration = self.constants.total_duration_months
        primary_completion = self.constants.primary_completion_months
        follow_up = self.constants.follow_up_months
        
        calculated_total = primary_completion + follow_up
        
        return {
            'declared_total': total_duration,
            'calculated_total': calculated_total,
            'consistent': abs(total_duration - calculated_total) <= 3,  # 3-month tolerance
            'difference_months': total_duration - calculated_total
        }
    
    def generate_title_variants(self) -> Dict[str, str]:
        """Generate consistent title variants"""
        
        intervention = self.intervention.name
        indication = self.constants.indication
        phase = self.constants.phase
        
        full_title = (f"A {phase} Randomized, Double-Blind, Placebo-Controlled Study "
                     f"to Evaluate the Safety and Efficacy of {intervention} "
                     f"in Patients with {indication}")
        
        brief_title = f"{intervention} for {indication} - {phase} Study"
        
        registry_title = f"{intervention} in {indication} ({phase})"
        
        return {
            'full_title': full_title,
            'brief_title': brief_title,
            'registry_title': registry_title,
            'file_name': f"protocol_{intervention}_{indication}_{phase}".replace(' ', '_').lower()
        }
    
    def get_protocol_summary(self) -> Dict[str, Any]:
        """Generate comprehensive protocol summary"""
        
        titles = self.generate_title_variants()
        duration_check = self.get_duration_consistency_check()
        
        return {
            'protocol_id': self.constants.protocol_id,
            'title': titles['full_title'],
            'brief_title': titles['brief_title'],
            'phase': self.constants.phase,
            'indication': self.constants.indication,
            'intervention_name': self.intervention.name,
            'intervention_dose': self.intervention.dose,
            'sample_size': self.constants.total_sample_size,
            'calculated_sample_size': self.calculated_sample_size,
            'duration_months': self.constants.total_duration_months,
            'primary_completion_months': self.constants.primary_completion_months,
            'follow_up_months': self.constants.follow_up_months,
            'duration_consistent': duration_check['consistent'],
            'statistical_power': self.constants.statistical_power,
            'alpha_level': self.constants.alpha_level,
            'effect_size': self.constants.effect_size,
            'line_of_therapy': self.constants.line_of_therapy,
            'validation_timestamp': self.validation_timestamp,
            'regulatory_ready': self._assess_regulatory_readiness()
        }
    
    def _assess_regulatory_readiness(self) -> Dict[str, Any]:
        """Assess regulatory submission readiness"""
        
        issues = []
        
        # Check required fields
        if not self.intervention.name or 'TBD' in self.intervention.name:
            issues.append("Missing intervention name")
        
        if not self.intervention.dose or 'TBD' in self.intervention.dose:
            issues.append("Missing dose specification")
        
        if not self.schedule_of_activities:
            issues.append("Missing Schedule of Activities")
        
        if not self.dsmb_plan:
            issues.append("Missing DSMB plan")
        
        # Check consistency
        duration_check = self.get_duration_consistency_check()
        if not duration_check['consistent']:
            issues.append("Duration inconsistency across sections")
        
        # Sample size check
        if self.calculated_sample_size:
            declared = self.constants.total_sample_size
            calculated = self.calculated_sample_size
            if abs(calculated - declared) / declared > 0.05:
                issues.append("Sample size calculation mismatch")
        
        ready = len(issues) == 0
        
        return {
            'ready': ready,
            'issues': issues,
            'readiness_score': max(0, (10 - len(issues)) / 10),
            'status': 'GREEN' if ready else 'YELLOW' if len(issues) <= 3 else 'RED'
        }

class ProtocolBuilder:
    """Builder class for creating validated protocols"""
    
    def __init__(self):
        self.reset()
    
    def reset(self):
        """Reset builder state"""
        self._constants = None
        self._intervention = None
        self._regulatory_ids = RegulatoryIdentifiers()
        self._schedule = []
        self._dsmb_plan = None
        return self
    
    def with_constants(self, **kwargs) -> 'ProtocolBuilder':
        """Set study constants"""
        self._constants = StudyConstants(**kwargs)
        return self
    
    def with_intervention(self, **kwargs) -> 'ProtocolBuilder':
        """Set intervention details"""
        self._intervention = InterventionDetails(**kwargs)
        return self
    
    def with_regulatory_ids(self, **kwargs) -> 'ProtocolBuilder':
        """Set regulatory identifiers"""
        self._regulatory_ids = RegulatoryIdentifiers(**kwargs)
        return self
    
    def add_visit(self, visit_name: str, visit_window: str, 
                  procedures: List[str], assessments: List[str]) -> 'ProtocolBuilder':
        """Add visit to schedule of activities"""
        self._schedule.append(ScheduleOfActivities(
            visit_name=visit_name,
            visit_window=visit_window,
            procedures=procedures,
            assessments=assessments
        ))
        return self
    
    def with_dsmb_plan(self, **kwargs) -> 'ProtocolBuilder':
        """Set DSMB plan"""
        self._dsmb_plan = DSMBPlan(**kwargs)
        return self
    
    def build(self) -> EnhancedProtocol:
        """Build validated protocol"""
        
        if not self._constants:
            raise ValueError("Study constants are required")
        
        if not self._intervention:
            raise ValueError("Intervention details are required")
        
        # Generate sample size rationale
        rationale = (f"Sample size of {self._constants.total_sample_size} provides "
                    f"{self._constants.statistical_power:.0%} power to detect an effect size of "
                    f"{self._constants.effect_size} at α = {self._constants.alpha_level}")
        
        return EnhancedProtocol(
            constants=self._constants,
            intervention=self._intervention,
            regulatory_ids=self._regulatory_ids,
            schedule_of_activities=self._schedule,
            dsmb_plan=self._dsmb_plan,
            sample_size_rationale=rationale
        )