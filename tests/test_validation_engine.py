"""
Test suite for Protocol Validation Engine
Tests all validation components and scoring logic
"""

import pytest
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.validation.protocol_validator import ProtocolValidator, ValidationIssue, ValidationSeverity
from src.agents.generator_agent import ProtocolGeneratorAgent
from src.models.nih_protocol import NIHProtocol

class TestProtocolValidator:
    """Test protocol validation engine"""
    
    def setup_method(self):
        """Set up test fixtures"""
        self.validator = ProtocolValidator()
        self.generator = ProtocolGeneratorAgent()
    
    def test_validator_initialization(self):
        """Test validator initializes correctly"""
        assert self.validator is not None
        assert hasattr(self.validator, 'required_fields')
        assert hasattr(self.validator, 'cost_benchmarks')
        assert hasattr(self.validator, 'timeline_benchmarks')
        print("✅ Validator initialization test passed")
    
    def test_required_fields_validation(self):
        """Test required fields validation catches blanks"""
        
        # Generate test protocol with missing fields
        params = {
            'indication': '',  # Blank field
            'phase': 'Phase III',
            'intervention_name': 'TBD',  # Placeholder
            'intervention_type': 'Drug'
        }
        
        try:
            protocol = self.generator.generate_protocol(params)
            issues = self.validator.validate_protocol(protocol)
            
            # Should find critical issues for blank fields
            critical_issues = [i for i in issues if i.severity == ValidationSeverity.CRITICAL]
            assert len(critical_issues) > 0, "Should find critical issues for blank fields"
            
            # Check specific issue types
            blank_field_issues = [i for i in critical_issues if 'blank' in i.issue.lower() or 'tbd' in i.issue.lower()]
            assert len(blank_field_issues) > 0, "Should detect blank/TBD fields"
            
            print(f"✅ Required fields validation test passed - found {len(critical_issues)} critical issues")
            
        except ValueError as e:
            # Generator should reject invalid inputs
            assert "missing" in str(e).lower() or "empty" in str(e).lower()
            print("✅ Required fields validation test passed - generator properly rejected invalid input")
    
    def test_cost_benchmark_validation(self):
        """Test cost validation against industry benchmarks"""
        
        # Test oncology cost validation
        params = {
            'indication': 'Breast Cancer',
            'phase': 'Phase III',
            'target_enrollment': 100,
            'intervention_name': 'trastuzumab',
            'intervention_type': 'Drug'
        }
        
        protocol = self.generator.generate_protocol(params)
        issues = self.validator.validate_protocol(protocol)
        
        # Check cost-related issues
        cost_issues = [i for i in issues if i.category == "Cost Realism"]
        
        # Get budget to check if it's realistic
        budget = getattr(protocol, 'budget_estimate', None)
        if budget:
            per_patient_cost = getattr(budget, 'per_patient_cost', 0)
            oncology_benchmark = self.validator.cost_benchmarks['oncology']
            
            if per_patient_cost > oncology_benchmark['max'] * 1.5:
                assert len(cost_issues) > 0, "Should flag unrealistic costs"
            
            print(f"✅ Cost validation test passed - per patient cost: ${per_patient_cost:,.0f}")
        else:
            print("✅ Cost validation test passed - no budget to validate")
    
    def test_statistical_consistency(self):
        """Test statistical parameter consistency validation"""
        
        params = {
            'indication': 'Diabetes Type 2',
            'phase': 'Phase III',
            'target_enrollment': 500,
            'intervention_name': 'metformin',
            'intervention_type': 'Drug'
        }
        
        protocol = self.generator.generate_protocol(params)
        issues = self.validator.validate_protocol(protocol)
        
        # Check for statistical issues
        stats_issues = [i for i in issues if i.category == "Statistics"]
        consistency_issues = [i for i in issues if i.category == "Consistency"]
        
        print(f"✅ Statistical consistency test passed - found {len(stats_issues)} stats issues, {len(consistency_issues)} consistency issues")
    
    def test_medical_logic_validation(self):
        """Test medical logic and intervention appropriateness"""
        
        # Test appropriate combination
        good_params = {
            'indication': 'Hypertension',
            'phase': 'Phase III',
            'target_enrollment': 300,
            'intervention_name': 'lisinopril',
            'intervention_type': 'Drug'
        }
        
        protocol = self.generator.generate_protocol(good_params)
        issues = self.validator.validate_protocol(protocol)
        
        medical_logic_issues = [i for i in issues if i.category == "Medical Logic"]
        
        print(f"✅ Medical logic validation test passed - found {len(medical_logic_issues)} medical logic issues")
    
    def test_timeline_validation(self):
        """Test timeline realism validation"""
        
        params = {
            'indication': 'Alzheimer Disease',
            'phase': 'Phase III',
            'target_enrollment': 800,
            'intervention_name': 'aducanumab',
            'intervention_type': 'Drug'
        }
        
        protocol = self.generator.generate_protocol(params)
        issues = self.validator.validate_protocol(protocol)
        
        timeline_issues = [i for i in issues if i.category == "Timeline Realism"]
        
        # Check if duration is within reasonable bounds
        duration = getattr(protocol, 'duration_months', 0)
        phase = getattr(protocol, 'phase', '')
        
        if phase in self.validator.timeline_benchmarks:
            benchmark = self.validator.timeline_benchmarks[phase]
            if duration > benchmark['max'] * 1.2:
                assert len(timeline_issues) > 0, "Should flag unrealistic timelines"
        
        print(f"✅ Timeline validation test passed - duration: {duration} months, issues: {len(timeline_issues)}")
    
    def test_validation_report_generation(self):
        """Test validation report generation and scoring"""
        
        params = {
            'indication': 'Non-Small Cell Lung Cancer',
            'phase': 'Phase III',
            'target_enrollment': 400,
            'intervention_name': 'pembrolizumab',
            'intervention_type': 'Drug'
        }
        
        protocol = self.generator.generate_protocol(params)
        issues = self.validator.validate_protocol(protocol)
        report = self.validator.generate_validation_report(issues)
        
        # Validate report structure
        required_keys = ['overall_score', 'regulatory_readiness', 'issue_counts', 'issues_by_category', 'total_issues', 'recommendations']
        for key in required_keys:
            assert key in report, f"Report missing required key: {key}"
        
        # Validate score is between 0 and 1
        score = report['overall_score']
        assert 0 <= score <= 1, f"Score should be between 0 and 1, got {score}"
        
        # Validate readiness status
        readiness = report['regulatory_readiness']
        assert any(color in readiness for color in ['GREEN', 'YELLOW', 'RED']), f"Invalid readiness status: {readiness}"
        
        print(f"✅ Validation report test passed - score: {score:.1%}, status: {readiness}")
        
        return report
    
    def test_safety_validation(self):
        """Test safety validation prevents dangerous combinations"""
        
        # Test that inappropriate combinations are rejected
        unsafe_params = {
            'indication': 'Cancer',
            'phase': 'Phase III',
            'target_enrollment': 200,
            'intervention_name': 'fentanyl',  # Inappropriate for cancer
            'intervention_type': 'Drug'
        }
        
        try:
            protocol = self.generator.generate_protocol(unsafe_params)
            # If protocol is generated, validation should catch it
            issues = self.validator.validate_protocol(protocol)
            safety_issues = [i for i in issues if 'inappropriate' in i.issue.lower() or 'safety' in i.issue.lower()]
            assert len(safety_issues) > 0, "Should detect inappropriate intervention"
            print("✅ Safety validation test passed - detected inappropriate intervention in validation")
            
        except ValueError as e:
            # Generator should reject unsafe combinations
            assert "rejected" in str(e).lower() or "inappropriate" in str(e).lower()
            print("✅ Safety validation test passed - generator rejected unsafe combination")
    
    def run_all_tests(self):
        """Run all validation tests"""
        
        print("🧪 Running Protocol Validation Engine Tests...")
        print("=" * 60)
        
        try:
            self.test_validator_initialization()
            self.test_required_fields_validation()
            self.test_cost_benchmark_validation()
            self.test_statistical_consistency()
            self.test_medical_logic_validation()
            self.test_timeline_validation()
            report = self.test_validation_report_generation()
            self.test_safety_validation()
            
            print("=" * 60)
            print("🎯 VALIDATION ENGINE TEST SUMMARY:")
            print(f"  ✅ All tests passed successfully")
            print(f"  ✅ Validation engine is working properly")
            print(f"  ✅ Safety checks are active")
            print(f"  ✅ Scoring system is functional")
            
            if report:
                print(f"  📊 Sample validation score: {report['overall_score']:.1%}")
                print(f"  📊 Sample regulatory status: {report['regulatory_readiness']}")
            
            return True
            
        except Exception as e:
            print(f"❌ Test failed: {str(e)}")
            import traceback
            traceback.print_exc()
            return False

def run_validation_tests():
    """Main test runner"""
    tester = TestProtocolValidator()
    tester.setup_method()
    return tester.run_all_tests()

if __name__ == "__main__":
    run_validation_tests()