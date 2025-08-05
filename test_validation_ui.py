"""
Test script to demonstrate the validation UI features
"""

import streamlit as st
import sys
import os

# Add src to path
sys.path.append('src')

from src.agents.generator_agent import ProtocolGeneratorAgent
from src.validation.protocol_validator import ProtocolValidator
from src.ui.validation_dashboard import render_validation_dashboard

def main():
    st.title("🔍 Protocol Validation System Demo")
    
    st.markdown("""
    This demonstrates the enhanced validation system with:
    - **Comprehensive validation engine** - Checks required fields, consistency, medical logic
    - **Professional validation dashboard** - Color-coded issues with fix suggestions
    - **Regulatory readiness scoring** - GREEN/YELLOW/RED status for submission
    - **Industry benchmarks** - Cost and timeline validation against historical data
    """)
    
    # Generate test protocol
    if st.button("🧪 Generate Test Protocol", type="primary"):
        try:
            with st.spinner("Generating test protocol..."):
                generator = ProtocolGeneratorAgent()
                
                params = {
                    'indication': 'Breast Cancer',
                    'phase': 'Phase III',
                    'target_enrollment': 500,
                    'intervention_name': 'trastuzumab',
                    'intervention_type': 'Drug'
                }
                
                protocol = generator.generate_protocol(params)
                
                st.success("Test protocol generated successfully!")
                
                # Show protocol summary
                summary = protocol.get_protocol_summary()
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Sample Size", f"{summary['sample_size']:,}")
                with col2:
                    st.metric("Duration", f"{summary['duration_months']} months")
                with col3:
                    st.metric("Budget", f"${summary['total_budget']:,.0f}")
                
                # Store in session state
                st.session_state.test_protocol = protocol
                
        except Exception as e:
            st.error(f"Error generating protocol: {str(e)}")
            st.exception(e)
    
    # Run validation if protocol exists
    if hasattr(st.session_state, 'test_protocol'):
        st.markdown("---")
        
        if st.button("🎯 Run Comprehensive Validation", type="secondary"):
            try:
                with st.spinner("Running validation..."):
                    validator = ProtocolValidator()
                    validation_issues = validator.validate_protocol(st.session_state.test_protocol)
                    validation_report = validator.generate_validation_report(validation_issues)
                    
                    st.session_state.validation_report = validation_report
                    
                    # Show validation dashboard
                    render_validation_dashboard(validation_report)
                    
            except Exception as e:
                st.error(f"Validation error: {str(e)}")
                st.exception(e)

if __name__ == "__main__":
    main()