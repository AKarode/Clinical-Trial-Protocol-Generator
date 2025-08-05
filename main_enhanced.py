"""
Enhanced Clinical Trial Protocol Generator
Progressive wizard UI with comprehensive validation
"""

import streamlit as st
import sys
import os

# Add src to path
sys.path.append('src')

from src.ui.progressive_wizard import ProgressiveWizard
from src.agents.generator_agent import ProtocolGeneratorAgent
from src.validation.protocol_validator import ProtocolValidator
from src.ui.validation_dashboard import render_validation_dashboard
from src.export.pdf_generator import ProtocolPDFGenerator
import json
from datetime import datetime

def main():
    """Main application entry point"""
    
    # Page configuration
    st.set_page_config(
        page_title="Clinical Trial Protocol AI Designer",
        page_icon="🧬",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS for better styling
    st.markdown("""
    <style>
    .main-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    
    .step-indicator {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #007bff;
        margin-bottom: 1rem;
    }
    
    .validation-card {
        background: #ffffff;
        border: 1px solid #e9ecef;
        border-radius: 8px;
        padding: 1.5rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        margin: 1rem 0;
    }
    
    .success-banner {
        background: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    
    .warning-banner {
        background: #fff3cd;
        border: 1px solid #ffeeba;
        color: #856404;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    
    .error-banner {
        background: #f8d7da;
        border: 1px solid #f5c6cb;
        color: #721c24;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Main header
    st.markdown("""
    <div class="main-header">
        <h1>🧬 Clinical Trial Protocol AI Designer</h1>
        <p>Generate professional-grade clinical trial protocols with AI-powered validation and regulatory compliance</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar navigation
    with st.sidebar:
        st.header("Navigation")
        
        mode = st.radio(
            "Application Mode",
            ["Progressive Wizard", "Quick Generate", "Protocol Validator", "System Tests"],
            help="Choose how you want to use the application"
        )
        
        st.markdown("---")
        st.subheader("Demo Examples")
        
        if st.button("🎯 Load Breast Cancer Demo", use_container_width=True):
            load_breast_cancer_demo()
        
        if st.button("🫁 Load Lung Cancer Demo", use_container_width=True):
            load_lung_cancer_demo()
        
        if st.button("💉 Load Diabetes Demo", use_container_width=True):
            load_diabetes_demo()
        
        st.markdown("---")
        
        if st.button("🔄 Reset All Data", use_container_width=True):
            reset_all_session_data()
        
        if mode == "System Tests":
            render_system_tests()
            return
        elif mode == "Protocol Validator":
            render_protocol_validator()
            return
        elif mode == "Quick Generate":
            render_quick_generator()
            return
    
    # Progressive Wizard Mode (default)
    render_progressive_wizard()

def render_progressive_wizard():
    """Render the progressive wizard interface"""
    
    st.header("📋 Progressive Protocol Wizard")
    st.markdown("Create your clinical trial protocol step-by-step with real-time validation")
    
    # Show demo info if loaded
    if st.session_state.get('demo_loaded', False):
        demo_type = st.session_state.get('demo_type', 'unknown')
        demo_names = {
            'breast_cancer': 'HER2+ Metastatic Breast Cancer (DESTINY-Breast03 design)',
            'lung_cancer': 'NSCLC First-line Immunotherapy (KEYNOTE-189 design)', 
            'diabetes': 'T2DM Cardiovascular Outcomes (SUSTAIN-6 design)'
        }
        
        st.info(f"📊 **Demo Active**: {demo_names.get(demo_type, 'Clinical Trial Demo')} - Realistic trial data pre-loaded")
        
        # Show quick demo summary
        wizard_data = st.session_state.get('wizard_data', {})
        if wizard_data:
            with st.expander("📋 Demo Data Summary", expanded=False):
                col1, col2 = st.columns(2)
                with col1:
                    st.write("**Study Overview:**")
                    st.write(f"• Disease: {wizard_data.get('disease', 'N/A')}")
                    st.write(f"• Phase: {wizard_data.get('design', {}).get('phase', 'N/A')}")
                    st.write(f"• Intervention: {wizard_data.get('intervention', {}).get('inn_name', 'N/A')}")
                    st.write(f"• Target Enrollment: {wizard_data.get('target_enrollment', 'N/A'):,}")
                with col2:
                    st.write("**Key Parameters:**")
                    st.write(f"• Duration: {wizard_data.get('design', {}).get('duration_months', 'N/A')} months")
                    st.write(f"• Power: {wizard_data.get('stats', {}).get('power', 'N/A'):.0%}")
                    st.write(f"• Effect Size: {wizard_data.get('stats', {}).get('effect_size', 'N/A')}")
                    st.write(f"• Max Cost/Patient: ${wizard_data.get('max_per_patient_cost', 0):,}")
                
                st.markdown("**Ready to generate?** All wizard steps are pre-filled. You can proceed directly to Step 4 (Review) or modify any parameters first.")
    
    # Initialize wizard
    if 'wizard' not in st.session_state:
        st.session_state.wizard = ProgressiveWizard()
    
    wizard = st.session_state.wizard
    
    # Render wizard
    generation_requested = wizard.render()
    
    # Check if generation was requested
    if st.session_state.get('generate_requested', False):
        # Get wizard data
        wizard_data = wizard.get_wizard_data()
        
        # Clear the generation request flag
        st.session_state.generate_requested = False
        
        # Show generation progress
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        # Generate protocol with progress updates
        try:
            status_text.text("🔄 Initializing protocol generator...")
            progress_bar.progress(10)
            
            generator = ProtocolGeneratorAgent()
            
            status_text.text("📋 Converting wizard data to protocol parameters...")
            progress_bar.progress(20)
            
            # Convert wizard data to generator parameters
            params = {
                'indication': wizard_data.get('disease', ''),
                'phase': wizard_data.get('design', {}).get('phase', ''),
                'target_enrollment': wizard_data.get('target_enrollment', 300),
                'intervention_name': wizard_data.get('intervention', {}).get('inn_name', ''),
                'intervention_type': 'Drug',  # Default
                'study_duration_months': wizard_data.get('design', {}).get('duration_months', 36),
                'generation_mode': st.session_state.get('generation_mode', 'Review (balanced)')
            }
            
            status_text.text("🧬 Generating comprehensive clinical protocol...")
            progress_bar.progress(40)
            
            protocol = generator.generate_protocol(params)
            
            status_text.text("💾 Storing protocol data...")
            progress_bar.progress(60)
            
            # Store protocol in session state
            st.session_state.generated_protocol = protocol
            st.session_state.wizard_data = wizard_data
            
            status_text.text("📊 Calculating protocol metrics...")
            progress_bar.progress(80)
            
            # Show protocol summary
            summary = protocol.get_protocol_summary()
            
            progress_bar.progress(100)
            status_text.text("✅ Protocol generation completed!")
            
            # Clear progress indicators after a moment
            import time
            time.sleep(1)
            progress_bar.empty()
            status_text.empty()
            
            st.success("🎉 Protocol generated successfully!")
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Sample Size", f"{summary['sample_size']:,}")
            with col2:
                st.metric("Duration", f"{summary['duration_months']} months")
            with col3:
                st.metric("Total Budget", f"${summary['total_budget']:,.0f}")
            with col4:
                st.metric("Per Patient", f"${summary['total_budget']/summary['sample_size']:,.0f}")
            
            # Run validation automatically
            st.markdown("---")
            run_protocol_validation(protocol)
            
        except Exception as e:
            progress_bar.empty()
            status_text.empty()
            st.error(f"❌ Protocol generation failed: {str(e)}")
            st.exception(e)
            # Reset the generate flag so user can try again
            if 'generate_requested' in st.session_state:
                del st.session_state['generate_requested']

def run_protocol_validation(protocol):
    """Run comprehensive protocol validation"""
    
    st.subheader("🔍 Protocol Validation Results")
    
    with st.spinner("Running comprehensive validation..."):
        validator = ProtocolValidator()
        validation_issues = validator.validate_protocol(protocol)
        validation_report = validator.generate_validation_report(validation_issues)
        
        # Store validation results
        st.session_state.validation_report = validation_report
        
        # Show validation dashboard
        render_validation_dashboard(validation_report)
        
        # Show export options if validation passes
        if validation_report['regulatory_readiness'].startswith('GREEN'):
            st.markdown("---")
            render_export_section(protocol)

def render_export_section(protocol):
    """Render export options"""
    
    st.subheader("📄 Export Protocol")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📥 Export Professional PDF", type="primary", use_container_width=True):
            try:
                with st.spinner("Generating professional PDF..."):
                    pdf_generator = ProtocolPDFGenerator()
                    pdf_bytes = pdf_generator.generate_comprehensive_protocol_pdf(protocol)
                    
                    st.download_button(
                        label="📥 Download Protocol PDF",
                        data=pdf_bytes,
                        file_name=f"clinical_protocol_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf",
                        mime="application/pdf"
                    )
                    
                    st.success(f"PDF generated successfully ({len(pdf_bytes):,} bytes)")
            except Exception as e:
                st.error(f"PDF generation failed: {str(e)}")
    
    with col2:
        if st.button("📋 Export Protocol Data", use_container_width=True):
            try:
                summary = protocol.get_protocol_summary()
                protocol_json = json.dumps(summary, indent=2, default=str)
                
                st.download_button(
                    label="📥 Download Protocol JSON",
                    data=protocol_json,
                    file_name=f"protocol_data_{datetime.now().strftime('%Y%m%d_%H%M')}.json",
                    mime="application/json"
                )
            except Exception as e:
                st.error(f"Data export failed: {str(e)}")
    
    with col3:
        if st.button("📊 Export Validation Report", use_container_width=True):
            try:
                validation_report = st.session_state.get('validation_report', {})
                report_json = json.dumps(validation_report, indent=2, default=str)
                
                st.download_button(
                    label="📥 Download Validation Report",
                    data=report_json,
                    file_name=f"validation_report_{datetime.now().strftime('%Y%m%d_%H%M')}.json",
                    mime="application/json"
                )
            except Exception as e:
                st.error(f"Report export failed: {str(e)}")

def render_quick_generator():
    """Render quick protocol generator"""
    
    st.header("⚡ Quick Protocol Generator")
    st.markdown("Generate a protocol quickly with minimal inputs")
    
    with st.form("quick_protocol"):
        col1, col2 = st.columns(2)
        
        with col1:
            indication = st.text_input("Disease/Indication*", placeholder="e.g., Breast Cancer")
            phase = st.selectbox("Study Phase*", ["Phase I", "Phase II", "Phase III", "Phase IV"])
            intervention = st.text_input("Intervention Name*", placeholder="e.g., pembrolizumab")
        
        with col2:
            enrollment = st.number_input("Target Enrollment*", min_value=10, max_value=5000, value=300)
            intervention_type = st.selectbox("Intervention Type*", ["Drug", "Biologic", "Device", "Procedure"])
            duration = st.number_input("Study Duration (months)", min_value=6, max_value=120, value=36)
        
        submitted = st.form_submit_button("🚀 Generate Protocol", type="primary")
        
        if submitted:
            if indication and phase and intervention:
                params = {
                    'indication': indication,
                    'phase': phase,
                    'target_enrollment': enrollment,
                    'intervention_name': intervention,
                    'intervention_type': intervention_type
                }
                
                with st.spinner("Generating protocol..."):
                    try:
                        generator = ProtocolGeneratorAgent()
                        protocol = generator.generate_protocol(params)
                        
                        st.success("Protocol generated successfully!")
                        
                        summary = protocol.get_protocol_summary()
                        
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("Sample Size", f"{summary['sample_size']:,}")
                        with col2:
                            st.metric("Duration", f"{summary['duration_months']} months")
                        with col3:
                            st.metric("Budget", f"${summary['total_budget']:,.0f}")
                        
                        # Quick validation
                        validator = ProtocolValidator()
                        issues = validator.validate_protocol(protocol)
                        report = validator.generate_validation_report(issues)
                        
                        if report['regulatory_readiness'].startswith('GREEN'):
                            st.success("✅ Protocol passed validation")
                        elif report['regulatory_readiness'].startswith('YELLOW'):
                            st.warning("⚠️ Protocol needs minor revisions")
                        else:
                            st.error("❌ Protocol has critical issues")
                        
                        st.write(f"Validation Score: {report['overall_score']:.1%}")
                        
                    except Exception as e:
                        st.error(f"Generation failed: {str(e)}")
            else:
                st.error("Please fill in all required fields")

def render_protocol_validator():
    """Render standalone protocol validator"""
    
    st.header("🔍 Protocol Validator")
    st.markdown("Validate existing protocols for regulatory compliance")
    
    # For now, show how to use with generated protocols
    if 'generated_protocol' in st.session_state:
        protocol = st.session_state.generated_protocol
        
        if st.button("🎯 Run Validation", type="primary"):
            run_protocol_validation(protocol)
    else:
        st.info("Generate a protocol first to see validation features")

def render_system_tests():
    """Render system testing interface"""
    
    st.header("🧪 System Component Tests")
    st.markdown("Test individual system components")
    
    if st.button("🔧 Run Component Health Check", type="primary"):
        with st.spinner("Running component tests..."):
            
            # Test imports
            try:
                from src.validation.protocol_validator import ProtocolValidator
                from src.agents.generator_agent import ProtocolGeneratorAgent
                from src.export.pdf_generator import ProtocolPDFGenerator
                st.success("✅ All imports successful")
            except Exception as e:
                st.error(f"❌ Import failed: {str(e)}")
                return
            
            # Test initialization
            try:
                validator = ProtocolValidator()
                generator = ProtocolGeneratorAgent()
                pdf_gen = ProtocolPDFGenerator()
                st.success("✅ All components initialize successfully")
            except Exception as e:
                st.error(f"❌ Initialization failed: {str(e)}")
                return
            
            # Test basic functionality
            try:
                params = {
                    'indication': 'Test Condition',
                    'phase': 'Phase II',
                    'target_enrollment': 100,
                    'intervention_name': 'test_drug',
                    'intervention_type': 'Drug'
                }
                
                protocol = generator.generate_protocol(params)
                issues = validator.validate_protocol(protocol)
                report = validator.generate_validation_report(issues)
                pdf_bytes = pdf_gen.generate_comprehensive_protocol_pdf(protocol)
                
                st.success("✅ All systems operational")
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Validation Issues", len(issues))
                with col2:
                    st.metric("Validation Score", f"{report['overall_score']:.1%}")
                with col3:
                    st.metric("PDF Size", f"{len(pdf_bytes):,} bytes")
                
            except Exception as e:
                st.error(f"❌ System test failed: {str(e)}")
                st.exception(e)

def load_breast_cancer_demo():
    """Load breast cancer demo data"""
    from src.demo.clinical_examples import ClinicalTrialExamples
    
    example = ClinicalTrialExamples.get_breast_cancer_example()
    st.session_state.wizard_data = example['data']
    st.session_state.demo_loaded = True
    st.session_state.demo_type = 'breast_cancer'
    st.success(f"✅ Loaded: {example['study_name']}")
    st.rerun()

def load_lung_cancer_demo():
    """Load lung cancer demo data"""
    from src.demo.clinical_examples import ClinicalTrialExamples
    
    example = ClinicalTrialExamples.get_lung_cancer_example()
    st.session_state.wizard_data = example['data']
    st.session_state.demo_loaded = True
    st.session_state.demo_type = 'lung_cancer'
    st.success(f"✅ Loaded: {example['study_name']}")
    st.rerun()

def load_diabetes_demo():
    """Load diabetes demo data"""
    from src.demo.clinical_examples import ClinicalTrialExamples
    
    example = ClinicalTrialExamples.get_diabetes_example()
    st.session_state.wizard_data = example['data']
    st.session_state.demo_loaded = True
    st.session_state.demo_type = 'diabetes'
    st.success(f"✅ Loaded: {example['study_name']}")
    st.rerun()

def reset_all_session_data():
    """Reset all session data"""
    keys_to_reset = ['wizard_data', 'demo_loaded', 'demo_type', 'wizard_step', 'generated_protocol', 'validation_report']
    for key in keys_to_reset:
        if key in st.session_state:
            del st.session_state[key]
    st.success("🔄 All data reset")
    st.rerun()

if __name__ == "__main__":
    main()