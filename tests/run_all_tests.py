"""
Master test runner for all components
Runs comprehensive tests and generates report
"""

import sys
import os
import time
from datetime import datetime

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

# Import test modules
from test_validation_engine import run_validation_tests
from test_protocol_generator import run_generator_tests
from test_pdf_generation import run_pdf_tests

def run_component_health_check():
    """Quick health check of all components"""
    
    print("🏥 Running Component Health Check...")
    print("=" * 60)
    
    health_results = {}
    
    # Test imports
    try:
        from src.validation.protocol_validator import ProtocolValidator
        from src.agents.generator_agent import ProtocolGeneratorAgent
        from src.export.pdf_generator import ProtocolPDFGenerator
        from src.ui.validation_dashboard import render_validation_dashboard
        
        health_results['imports'] = True
        print("✅ All imports successful")
    except Exception as e:
        health_results['imports'] = False
        print(f"❌ Import failed: {str(e)}")
    
    # Test basic initialization
    try:
        validator = ProtocolValidator()
        generator = ProtocolGeneratorAgent()
        pdf_gen = ProtocolPDFGenerator()
        
        health_results['initialization'] = True
        print("✅ All components initialize successfully")
    except Exception as e:
        health_results['initialization'] = False
        print(f"❌ Initialization failed: {str(e)}")
    
    # Test basic functionality
    try:
        # Quick protocol generation
        params = {
            'indication': 'Test Condition',
            'phase': 'Phase II',
            'target_enrollment': 100,
            'intervention_name': 'test_drug',
            'intervention_type': 'Drug'
        }
        
        protocol = generator.generate_protocol(params)
        issues = validator.validate_protocol(protocol)
        pdf_bytes = pdf_gen.generate_comprehensive_protocol_pdf(protocol)
        
        health_results['basic_functionality'] = True
        print("✅ Basic functionality working")
        print(f"   Generated protocol with {len(issues)} validation issues")
        print(f"   PDF size: {len(pdf_bytes):,} bytes")
        
    except Exception as e:
        health_results['basic_functionality'] = False
        print(f"❌ Basic functionality failed: {str(e)}")
    
    return health_results

def run_all_tests():
    """Run comprehensive test suite"""
    
    print("🚀 CLINICAL TRIAL PROTOCOL AI SYSTEM - COMPREHENSIVE TEST SUITE")
    print("=" * 80)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)
    
    # Component health check
    health_results = run_component_health_check()
    
    print("\n")
    
    # Run detailed tests
    test_results = {}
    
    # Test 1: Validation Engine
    print("🔍 TESTING VALIDATION ENGINE")
    print("-" * 40)
    start_time = time.time()
    test_results['validation'] = run_validation_tests()
    validation_time = time.time() - start_time
    print(f"Validation tests completed in {validation_time:.1f}s\n")
    
    # Test 2: Protocol Generator
    print("🏭 TESTING PROTOCOL GENERATOR")
    print("-" * 40)
    start_time = time.time()
    test_results['generator'] = run_generator_tests()
    generator_time = time.time() - start_time
    print(f"Generator tests completed in {generator_time:.1f}s\n")
    
    # Test 3: PDF Generation
    print("📄 TESTING PDF GENERATION")
    print("-" * 40)
    start_time = time.time()
    test_results['pdf'] = run_pdf_tests()
    pdf_time = time.time() - start_time
    print(f"PDF tests completed in {pdf_time:.1f}s\n")
    
    # Final report
    print("=" * 80)
    print("🎯 COMPREHENSIVE TEST RESULTS")
    print("=" * 80)
    
    total_tests = len(test_results) + len(health_results)
    passed_tests = sum([1 for result in test_results.values() if result]) + sum([1 for result in health_results.values() if result])
    
    print(f"Overall Status: {passed_tests}/{total_tests} components passed")
    print(f"Total Runtime: {validation_time + generator_time + pdf_time:.1f}s")
    print()
    
    # Health check results
    print("COMPONENT HEALTH:")
    for component, status in health_results.items():
        status_icon = "✅" if status else "❌"
        print(f"  {status_icon} {component.replace('_', ' ').title()}")
    
    print()
    
    # Detailed test results
    print("DETAILED TEST RESULTS:")
    test_descriptions = {
        'validation': 'Protocol Validation Engine',
        'generator': 'Protocol Generator',
        'pdf': 'PDF Generation System'
    }
    
    for test_key, passed in test_results.items():
        status_icon = "✅" if passed else "❌"
        description = test_descriptions.get(test_key, test_key)
        print(f"  {status_icon} {description}")
    
    print()
    
    # System readiness assessment
    all_passed = all(test_results.values()) and all(health_results.values())
    
    if all_passed:
        print("🎉 SYSTEM STATUS: FULLY OPERATIONAL")
        print("   All components are working correctly")
        print("   Ready for production use")
        print("   All validation and generation features active")
    else:
        failed_components = []
        for component, status in {**health_results, **test_results}.items():
            if not status:
                failed_components.append(component)
        
        print("⚠️  SYSTEM STATUS: PARTIAL FUNCTIONALITY")
        print(f"   Failed components: {', '.join(failed_components)}")
        print("   Some features may not work correctly")
        print("   Review failed tests before production use")
    
    print()
    print("NEXT STEPS:")
    if all_passed:
        print("  1. ✅ All systems operational - ready for user testing")
        print("  2. ✅ Consider deploying to production environment")
        print("  3. ✅ Monitor performance in production")
    else:
        print("  1. ❌ Review and fix failed components")
        print("  2. ❌ Re-run tests after fixes")
        print("  3. ❌ Ensure all components pass before deployment")
    
    print("=" * 80)
    
    return all_passed, test_results, health_results

def main():
    """Main test execution"""
    try:
        success, test_results, health_results = run_all_tests()
        exit_code = 0 if success else 1
        sys.exit(exit_code)
    except Exception as e:
        print(f"❌ Test suite failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()