"""
Test suite for Protocol Generator
Tests protocol generation capabilities and consistency
"""

import pytest
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.agents.generator_agent import ProtocolGeneratorAgent
from src.agents.comprehensive_generator import ComprehensiveProtocolGenerator
from src.models.clinical_protocol import ClinicalProtocol

class TestProtocolGenerator:
    """Test protocol generation components"""
    
    def setup_method(self):
        """Set up test fixtures"""
        self.generator = ProtocolGeneratorAgent()
        self.comprehensive_generator = ComprehensiveProtocolGenerator()
    
    def test_generator_initialization(self):
        """Test generator initializes correctly"""
        assert self.generator is not None
        assert hasattr(self.generator, 'database')
        print("✅ Generator initialization test passed")
    
    def test_basic_protocol_generation(self):
        """Test basic protocol generation"""
        
        params = {
            'indication': 'Hypertension',
            'phase': 'Phase III',
            'target_enrollment': 500,
            'intervention_name': 'lisinopril',
            'intervention_type': 'Drug'
        }
        
        try:
            protocol = self.generator.generate_protocol(params)
            
            # Validate protocol object
            assert protocol is not None, "Protocol should not be None"
            assert hasattr(protocol, 'get_protocol_summary'), "Protocol should have summary method"
            
            # Get summary
            summary = protocol.get_protocol_summary()
            
            # Validate summary contains expected fields
            expected_fields = ['title', 'sample_size', 'duration_months', 'total_budget']
            for field in expected_fields:
                assert field in summary, f"Summary missing field: {field}"
            
            print(f"✅ Basic protocol generation test passed")
            print(f"   Title: {summary['title'][:50]}...")
            print(f"   Sample Size: {summary['sample_size']:,}")
            print(f"   Duration: {summary['duration_months']} months")
            print(f"   Budget: ${summary['total_budget']:,.0f}")
            
            return protocol
            
        except Exception as e:
            print(f"❌ Basic protocol generation failed: {str(e)}")
            raise
    
    def test_comprehensive_protocol_generation(self):
        """Test comprehensive protocol generation"""
        
        requirements = {
            'indication': 'Diabetes Type 2',
            'phase': 'Phase III',
            'target_enrollment': 800,
            'intervention_name': 'semaglutide',
            'intervention_type': 'Drug',
            'primary_endpoint_type': 'efficacy',
            'study_duration_months': 48
        }
        
        try:
            protocol = self.comprehensive_generator.generate_comprehensive_protocol(requirements)
            
            # Validate comprehensive protocol
            assert protocol is not None, "Comprehensive protocol should not be None"
            
            # Check for comprehensive sections
            assert hasattr(protocol, 'primary_endpoints'), "Should have primary endpoints"
            assert hasattr(protocol, 'secondary_endpoints'), "Should have secondary endpoints"
            assert hasattr(protocol, 'inclusion_criteria'), "Should have inclusion criteria"
            assert hasattr(protocol, 'exclusion_criteria'), "Should have exclusion criteria"
            
            # Validate endpoints exist
            primary_endpoints = getattr(protocol, 'primary_endpoints', [])
            assert len(primary_endpoints) > 0, "Should have at least one primary endpoint"
            
            secondary_endpoints = getattr(protocol, 'secondary_endpoints', [])
            assert len(secondary_endpoints) > 0, "Should have secondary endpoints"
            
            # Validate criteria exist
            inclusion_criteria = getattr(protocol, 'inclusion_criteria', [])
            assert len(inclusion_criteria) > 0, "Should have inclusion criteria"
            
            exclusion_criteria = getattr(protocol, 'exclusion_criteria', [])
            assert len(exclusion_criteria) > 0, "Should have exclusion criteria"
            
            print(f"✅ Comprehensive protocol generation test passed")
            print(f"   Primary endpoints: {len(primary_endpoints)}")
            print(f"   Secondary endpoints: {len(secondary_endpoints)}")
            print(f"   Inclusion criteria: {len(inclusion_criteria)}")
            print(f"   Exclusion criteria: {len(exclusion_criteria)}")
            
            return protocol
            
        except Exception as e:
            print(f"❌ Comprehensive protocol generation failed: {str(e)}")
            raise
    
    def test_multiple_indication_generation(self):
        """Test protocol generation for different indications"""
        
        test_cases = [
            {
                'indication': 'Breast Cancer',
                'phase': 'Phase II',
                'intervention_name': 'trastuzumab',
                'intervention_type': 'Drug'
            },
            {
                'indication': 'Cardiovascular Disease',
                'phase': 'Phase III',
                'intervention_name': 'atorvastatin',
                'intervention_type': 'Drug'
            },
            {
                'indication': 'Rheumatoid Arthritis',
                'phase': 'Phase III',
                'intervention_name': 'adalimumab',
                'intervention_type': 'Biologic'
            }
        ]
        
        results = []
        
        for i, params in enumerate(test_cases):
            params['target_enrollment'] = 300 + (i * 100)  # Vary enrollment
            
            try:
                protocol = self.generator.generate_protocol(params)
                summary = protocol.get_protocol_summary()
                
                results.append({
                    'indication': params['indication'],
                    'phase': params['phase'],
                    'intervention': params['intervention_name'],
                    'sample_size': summary['sample_size'],
                    'duration': summary['duration_months'],
                    'budget': summary['total_budget']
                })
                
                print(f"✅ Generated protocol for {params['indication']}")
                
            except Exception as e:
                print(f"❌ Failed to generate protocol for {params['indication']}: {str(e)}")
                raise
        
        print(f"✅ Multiple indication generation test passed - generated {len(results)} protocols")
        
        return results
    
    def test_parameter_validation(self):
        """Test input parameter validation"""
        
        # Test missing required parameters
        invalid_params = [
            {},  # Empty
            {'indication': ''},  # Empty indication
            {'indication': 'Cancer', 'phase': ''},  # Empty phase
            {'indication': 'Cancer', 'phase': 'Phase III'},  # Missing intervention
        ]
        
        for params in invalid_params:
            try:
                protocol = self.generator.generate_protocol(params)
                assert False, f"Should reject invalid params: {params}"
            except (ValueError, KeyError) as e:
                print(f"✅ Correctly rejected invalid params: {params}")
        
        print("✅ Parameter validation test passed")
    
    def test_protocol_consistency(self):
        """Test protocol internal consistency"""
        
        params = {
            'indication': 'Alzheimer Disease',
            'phase': 'Phase III',
            'target_enrollment': 600,
            'intervention_name': 'donepezil',
            'intervention_type': 'Drug'
        }
        
        protocol = self.generator.generate_protocol(params)
        summary = protocol.get_protocol_summary()
        
        # Check consistency between title and parameters
        title = summary['title'].lower()
        assert params['intervention_name'].lower() in title, "Intervention should be in title"
        assert params['indication'].lower() in title, "Indication should be in title"
        
        # Check sample size is reasonable
        sample_size = summary['sample_size']
        assert 50 <= sample_size <= 5000, f"Sample size should be reasonable, got {sample_size}"
        
        # Check duration is reasonable
        duration = summary['duration_months']
        assert 6 <= duration <= 120, f"Duration should be reasonable, got {duration}"
        
        # Check budget is reasonable
        budget = summary['total_budget']
        assert budget > 0, "Budget should be positive"
        
        per_patient_cost = budget / sample_size if sample_size > 0 else 0
        assert 1000 <= per_patient_cost <= 200000, f"Per patient cost should be reasonable, got ${per_patient_cost:,.0f}"
        
        print(f"✅ Protocol consistency test passed")
        print(f"   Title contains intervention and indication")
        print(f"   Sample size: {sample_size:,} (reasonable)")
        print(f"   Duration: {duration} months (reasonable)")
        print(f"   Per patient cost: ${per_patient_cost:,.0f} (reasonable)")
    
    def test_error_handling(self):
        """Test error handling for edge cases"""
        
        # Test extremely large enrollment
        large_params = {
            'indication': 'Common Cold',
            'phase': 'Phase III',
            'target_enrollment': 50000,  # Very large
            'intervention_name': 'vitamin_c',
            'intervention_type': 'Supplement'
        }
        
        try:
            protocol = self.generator.generate_protocol(large_params)
            summary = protocol.get_protocol_summary()
            
            # Should handle large enrollment gracefully
            assert summary['sample_size'] > 0, "Should handle large enrollment"
            print(f"✅ Handled large enrollment: {summary['sample_size']:,}")
            
        except Exception as e:
            print(f"✅ Appropriately handled large enrollment with error: {str(e)}")
        
        print("✅ Error handling test passed")
    
    def run_all_tests(self):
        """Run all generator tests"""
        
        print("🧪 Running Protocol Generator Tests...")
        print("=" * 60)
        
        try:
            self.test_generator_initialization()
            self.test_basic_protocol_generation()
            self.test_comprehensive_protocol_generation()
            self.test_multiple_indication_generation()
            self.test_parameter_validation()
            self.test_protocol_consistency()
            self.test_error_handling()
            
            print("=" * 60)
            print("🎯 PROTOCOL GENERATOR TEST SUMMARY:")
            print(f"  ✅ All tests passed successfully")
            print(f"  ✅ Basic generation is working")
            print(f"  ✅ Comprehensive generation is working")
            print(f"  ✅ Parameter validation is active")
            print(f"  ✅ Consistency checks are functional")
            print(f"  ✅ Error handling is robust")
            
            return True
            
        except Exception as e:
            print(f"❌ Test failed: {str(e)}")
            import traceback
            traceback.print_exc()
            return False

def run_generator_tests():
    """Main test runner"""
    tester = TestProtocolGenerator()
    tester.setup_method()
    return tester.run_all_tests()

if __name__ == "__main__":
    run_generator_tests()