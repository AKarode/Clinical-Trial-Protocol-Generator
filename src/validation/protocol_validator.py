"""
Protocol Validation Engine
Implements comprehensive validation rules for clinical trial protocols
"""

import logging
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)

class ValidationSeverity(Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

@dataclass
class ValidationIssue:
    """Represents a validation issue found in the protocol"""
    severity: ValidationSeverity
    category: str
    issue: str
    location: str
    fix_suggestion: str
    regulatory_impact: str

class ProtocolValidator:
    """Comprehensive protocol validation engine"""
    
    def __init__(self):
        self.required_fields = [
            'title', 'protocol_id', 'intervention_name', 'indication', 
            'phase', 'sample_size', 'duration_months', 'primary_endpoints'
        ]
        
        # Historical cost benchmarks by indication (per patient)
        self.cost_benchmarks = {
            'oncology': {'min': 40000, 'max': 80000, 'median': 60000},
            'cardiovascular': {'min': 25000, 'max': 60000, 'median': 40000},
            'diabetes': {'min': 15000, 'max': 45000, 'median': 30000},
            'neurology': {'min': 50000, 'max': 100000, 'median': 75000},
            'default': {'min': 25000, 'max': 70000, 'median': 45000}
        }
        
        # Timeline benchmarks by phase (months)
        self.timeline_benchmarks = {
            'Phase I': {'min': 12, 'max': 36, 'median': 24},
            'Phase II': {'min': 18, 'max': 48, 'median': 30},
            'Phase III': {'min': 36, 'max': 84, 'median': 60},
            'Phase IV': {'min': 12, 'max': 60, 'median': 36}
        }
    
    def validate_protocol(self, protocol) -> List[ValidationIssue]:
        """Run comprehensive validation on protocol"""
        
        issues = []
        
        # 1. Required fields validation
        issues.extend(self._validate_required_fields(protocol))
        
        # 2. Cross-section consistency
        issues.extend(self._validate_consistency(protocol))
        
        # 3. Statistical validity
        issues.extend(self._validate_statistics(protocol))
        
        # 4. Medical logic
        issues.extend(self._validate_medical_logic(protocol))
        
        # 5. Cost and timeline realism
        issues.extend(self._validate_cost_timeline(protocol))
        
        # 6. Regulatory compliance
        issues.extend(self._validate_regulatory_compliance(protocol))
        
        return issues
    
    def _validate_required_fields(self, protocol) -> List[ValidationIssue]:
        """Validate no required fields are blank or contain placeholders"""
        
        issues = []
        
        for field in self.required_fields:
            value = getattr(protocol, field, None)
            
            if not value or str(value).strip() in ['', 'TBD', 'Not specified', 'Investigational Product']:
                issues.append(ValidationIssue(
                    severity=ValidationSeverity.CRITICAL,
                    category="Required Fields",
                    issue=f"Field '{field}' is blank or contains placeholder text",
                    location=f"Protocol.{field}",
                    fix_suggestion=f"Provide specific value for {field}",
                    regulatory_impact="Incomplete submission - will be rejected by regulators"
                ))
        
        # Check title for missing intervention name
        title = getattr(protocol, 'title', '')
        intervention = getattr(protocol, 'intervention_name', '')
        
        if intervention and intervention not in title:
            issues.append(ValidationIssue(
                severity=ValidationSeverity.HIGH,
                category="Required Fields",
                issue="Protocol title missing intervention name",
                location="Protocol.title",
                fix_suggestion=f"Include '{intervention}' in protocol title",
                regulatory_impact="Inconsistent identification across documents"
            ))
        
        return issues
    
    def _validate_consistency(self, protocol) -> List[ValidationIssue]:
        """Validate cross-section consistency"""
        
        issues = []
        
        # Duration consistency check
        timeline = getattr(protocol, 'timeline', None)
        if timeline:
            synopsis_duration = getattr(protocol, 'duration_months', 0)
            design_duration = getattr(timeline, 'total_duration_months', 0)
            
            if abs(synopsis_duration - design_duration) > 6:  # Allow 6-month variance
                issues.append(ValidationIssue(
                    severity=ValidationSeverity.HIGH,
                    category="Consistency",
                    issue=f"Duration mismatch: Synopsis ({synopsis_duration} mo) vs Design ({design_duration} mo)",
                    location="Synopsis vs Study Design",
                    fix_suggestion="Ensure all duration references use same source",
                    regulatory_impact="Internal contradictions erode reviewer trust"
                ))
        
        # Sample size consistency
        sample_size_obj = getattr(protocol, 'sample_size', None)
        if sample_size_obj:
            declared_n = getattr(sample_size_obj, 'total_sample_size', 0)
            calculated_n = self._calculate_sample_size(sample_size_obj)
            
            if calculated_n and abs(declared_n - calculated_n) / declared_n > 0.05:  # 5% tolerance
                issues.append(ValidationIssue(
                    severity=ValidationSeverity.HIGH,
                    category="Consistency",
                    issue=f"Sample size mismatch: Declared ({declared_n}) vs Calculated ({calculated_n})",
                    location="Sample Size section",
                    fix_suggestion="Recalculate sample size or update parameters",
                    regulatory_impact="Affects statistical justification"
                ))
        
        return issues
    
    def _validate_statistics(self, protocol) -> List[ValidationIssue]:
        """Validate statistical assumptions and calculations"""
        
        issues = []
        
        sample_size = getattr(protocol, 'sample_size', None)
        if not sample_size:
            return issues
        
        # Check power assumptions
        power = getattr(sample_size, 'power', None)
        if power and (power < 0.8 or power > 0.95):
            issues.append(ValidationIssue(
                severity=ValidationSeverity.MEDIUM,
                category="Statistics",
                issue=f"Unusual power assumption: {power:.0%}",
                location="Sample Size",
                fix_suggestion="Use standard power of 80-90%",
                regulatory_impact="May require additional justification"
            ))
        
        # Check alpha level
        alpha = getattr(sample_size, 'alpha', None)
        if alpha and alpha != 0.05:
            issues.append(ValidationIssue(
                severity=ValidationSeverity.MEDIUM,
                category="Statistics",
                issue=f"Non-standard alpha level: {alpha}",
                location="Sample Size",
                fix_suggestion="Use standard alpha of 0.05 unless justified",
                regulatory_impact="Requires statistical justification"
            ))
        
        return issues
    
    def _validate_medical_logic(self, protocol) -> List[ValidationIssue]:
        """Validate medical and scientific logic"""
        
        issues = []
        
        # Check phase consistency with population
        phase = getattr(protocol, 'phase', '')
        inclusion_criteria = getattr(protocol, 'inclusion_criteria', [])
        
        # Look for ECOG status in inclusion criteria
        ecog_mentioned = False
        first_line_mentioned = False
        
        for criterion in inclusion_criteria:
            criterion_text = getattr(criterion, 'criterion', '').lower()
            if 'ecog' in criterion_text:
                ecog_mentioned = True
                if any(status in criterion_text for status in ['2', '3', '4']):
                    if 'first-line' in getattr(protocol, 'title', '').lower():
                        issues.append(ValidationIssue(
                            severity=ValidationSeverity.HIGH,
                            category="Medical Logic",
                            issue="ECOG 2-4 patients inappropriate for first-line study",
                            location="Inclusion Criteria",
                            fix_suggestion="Restrict to ECOG 0-1 for first-line or clarify later-line",
                            regulatory_impact="Population-indication mismatch"
                        ))
            
            if 'first-line' in criterion_text or 'treatment-naive' in criterion_text:
                first_line_mentioned = True
        
        # Check intervention appropriateness
        intervention = getattr(protocol, 'intervention_name', '').lower()
        indication = getattr(protocol, 'indication', '').lower()
        
        if self._check_intervention_appropriateness(intervention, indication):
            issues.append(ValidationIssue(
                severity=ValidationSeverity.CRITICAL,
                category="Medical Logic",
                issue=f"Inappropriate intervention '{intervention}' for '{indication}'",
                location="Intervention",
                fix_suggestion="Select appropriate intervention for indication",
                regulatory_impact="Safety concern - study may be rejected"
            ))
        
        return issues
    
    def _validate_cost_timeline(self, protocol) -> List[ValidationIssue]:
        """Validate cost and timeline realism"""
        
        issues = []
        
        # Cost validation
        budget = getattr(protocol, 'budget_estimate', None)
        if budget:
            per_patient_cost = getattr(budget, 'per_patient_cost', 0)
            indication = getattr(protocol, 'indication', '').lower()
            
            # Determine cost category
            cost_category = 'default'
            if any(cancer in indication for cancer in ['cancer', 'oncology', 'tumor', 'carcinoma']):
                cost_category = 'oncology'
            elif any(cardio in indication for cardio in ['cardiovascular', 'heart', 'cardiac']):
                cost_category = 'cardiovascular'
            elif 'diabetes' in indication:
                cost_category = 'diabetes'
            elif any(neuro in indication for neuro in ['alzheimer', 'parkinson', 'neurology']):
                cost_category = 'neurology'
            
            benchmark = self.cost_benchmarks[cost_category]
            
            if per_patient_cost > benchmark['max'] * 1.5:
                issues.append(ValidationIssue(
                    severity=ValidationSeverity.HIGH,
                    category="Cost Realism",
                    issue=f"Per-patient cost ${per_patient_cost:,.0f} exceeds benchmark (${benchmark['max']:,.0f})",
                    location="Budget",
                    fix_suggestion=f"Review cost model - typical range ${benchmark['min']:,.0f}-${benchmark['max']:,.0f}",
                    regulatory_impact="Unrealistic budgets may indicate poor planning"
                ))
        
        # Timeline validation
        duration = getattr(protocol, 'duration_months', 0)
        phase = getattr(protocol, 'phase', '')
        
        if phase in self.timeline_benchmarks:
            benchmark = self.timeline_benchmarks[phase]
            
            if duration > benchmark['max'] * 1.2:
                issues.append(ValidationIssue(
                    severity=ValidationSeverity.MEDIUM,
                    category="Timeline Realism",
                    issue=f"Duration {duration} months exceeds typical {phase} range",
                    location="Timeline",
                    fix_suggestion=f"Consider typical {phase} duration: {benchmark['min']}-{benchmark['max']} months",
                    regulatory_impact="Extended timelines may indicate feasibility issues"
                ))
        
        return issues
    
    def _validate_regulatory_compliance(self, protocol) -> List[ValidationIssue]:
        """Validate regulatory compliance requirements"""
        
        issues = []
        
        # Check for required sections
        required_sections = [
            'study_design', 'inclusion_criteria', 'exclusion_criteria',
            'primary_endpoints', 'secondary_endpoints', 'statistical_plan'
        ]
        
        for section in required_sections:
            if not hasattr(protocol, section) or not getattr(protocol, section):
                issues.append(ValidationIssue(
                    severity=ValidationSeverity.CRITICAL,
                    category="Regulatory Compliance",
                    issue=f"Missing required section: {section}",
                    location=f"Protocol.{section}",
                    fix_suggestion=f"Add {section} section with appropriate content",
                    regulatory_impact="Protocol incomplete for regulatory submission"
                ))
        
        # Check monitoring plan
        if not hasattr(protocol, 'monitoring_plan') or not getattr(protocol, 'monitoring_plan'):
            issues.append(ValidationIssue(
                severity=ValidationSeverity.HIGH,
                category="Regulatory Compliance",
                issue="Missing Data Safety Monitoring Board (DSMB) plan",
                location="Monitoring section",
                fix_suggestion="Add DSMB charter and interim monitoring plan",
                regulatory_impact="FDA requires safety monitoring for Phase II/III trials"
            ))
        
        return issues
    
    def _calculate_sample_size(self, sample_size_obj) -> Optional[int]:
        """Calculate sample size from statistical parameters"""
        
        try:
            power = getattr(sample_size_obj, 'power', 0.8)
            alpha = getattr(sample_size_obj, 'alpha', 0.05)
            effect_size = getattr(sample_size_obj, 'effect_size', None)
            
            if not effect_size:
                return None
            
            # Simplified sample size calculation (would use actual statistical formulas)
            # This is a placeholder - real implementation would use scipy.stats
            import math
            
            z_alpha = 1.96  # for alpha = 0.05
            z_beta = 0.84   # for power = 0.8
            
            if isinstance(effect_size, (int, float)):
                # For continuous outcomes (Cohen's d)
                n_per_group = 2 * ((z_alpha + z_beta) / effect_size) ** 2
                return int(n_per_group * 2)  # Two groups
            
            return None
            
        except Exception:
            return None
    
    def _check_intervention_appropriateness(self, intervention: str, indication: str) -> bool:
        """Check if intervention is inappropriate for indication"""
        
        # Safety checks for obviously inappropriate combinations
        inappropriate_combinations = [
            ('fentanyl', 'cancer'),
            ('chemotherapy', 'diabetes'),
            ('insulin', 'cancer'),
            ('opioid', 'hypertension')
        ]
        
        for inappropriate_drug, inappropriate_indication in inappropriate_combinations:
            if inappropriate_drug in intervention and inappropriate_indication in indication:
                return True
        
        return False
    
    def generate_validation_report(self, issues: List[ValidationIssue]) -> Dict[str, Any]:
        """Generate structured validation report"""
        
        critical_count = len([i for i in issues if i.severity == ValidationSeverity.CRITICAL])
        high_count = len([i for i in issues if i.severity == ValidationSeverity.HIGH])
        medium_count = len([i for i in issues if i.severity == ValidationSeverity.MEDIUM])
        low_count = len([i for i in issues if i.severity == ValidationSeverity.LOW])
        
        # Calculate overall score
        total_points = len(issues) * 10  # Maximum possible issues
        penalty_points = (critical_count * 10 + high_count * 5 + 
                         medium_count * 2 + low_count * 1)
        
        score = max(0, (total_points - penalty_points) / total_points) if total_points > 0 else 1.0
        
        # Determine regulatory readiness
        if critical_count > 0:
            readiness = "RED - Not ready for submission"
        elif high_count > 3:
            readiness = "YELLOW - Needs significant revision"
        elif high_count > 0 or medium_count > 5:
            readiness = "YELLOW - Needs minor revision"
        else:
            readiness = "GREEN - Ready for submission"
        
        return {
            'overall_score': score,
            'regulatory_readiness': readiness,
            'issue_counts': {
                'critical': critical_count,
                'high': high_count,
                'medium': medium_count,
                'low': low_count
            },
            'issues_by_category': self._group_issues_by_category(issues),
            'total_issues': len(issues),
            'recommendations': self._generate_recommendations(issues)
        }
    
    def _group_issues_by_category(self, issues: List[ValidationIssue]) -> Dict[str, List[Dict]]:
        """Group issues by category"""
        
        categories = {}
        
        for issue in issues:
            if issue.category not in categories:
                categories[issue.category] = []
            
            categories[issue.category].append({
                'severity': issue.severity.value,
                'issue': issue.issue,
                'location': issue.location,
                'fix_suggestion': issue.fix_suggestion,
                'regulatory_impact': issue.regulatory_impact
            })
        
        return categories
    
    def _generate_recommendations(self, issues: List[ValidationIssue]) -> List[str]:
        """Generate actionable recommendations"""
        
        recommendations = []
        
        critical_issues = [i for i in issues if i.severity == ValidationSeverity.CRITICAL]
        if critical_issues:
            recommendations.append("Address all critical issues before proceeding - protocol not ready for submission")
        
        high_issues = [i for i in issues if i.severity == ValidationSeverity.HIGH]
        if high_issues:
            recommendations.append(f"Resolve {len(high_issues)} high-priority issues to improve regulatory acceptance")
        
        consistency_issues = [i for i in issues if i.category == "Consistency"]
        if consistency_issues:
            recommendations.append("Implement single source of truth for study parameters to eliminate contradictions")
        
        cost_issues = [i for i in issues if i.category == "Cost Realism"]
        if cost_issues:
            recommendations.append("Review budget model against historical benchmarks")
        
        return recommendations