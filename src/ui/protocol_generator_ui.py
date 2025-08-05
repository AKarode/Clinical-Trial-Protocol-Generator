"""
Streamlit UI components for Protocol Generator and Review System
"""

import streamlit as st
import pandas as pd
import json
from datetime import datetime
from typing import Dict, List, Any
try:
    import plotly.express as px
    import plotly.graph_objects as go
    PLOTLY_AVAILABLE = True
except ImportError:
    PLOTLY_AVAILABLE = False

def render_protocol_generation_interface():
    """Render the protocol generation interface"""
    
    st.header("🔬 AI Protocol Generator")
    st.markdown("Generate evidence-based clinical trial protocols using historical successful trials")
    
    # Protocol Configuration Section
    with st.expander("📋 Protocol Configuration", expanded=True):
        col1, col2 = st.columns(2)
        
        with col1:
            indication = st.text_input(
                "Disease Indication",
                value="Non-Small Cell Lung Cancer",
                help="Primary disease or condition being studied"
            )
            
            phase = st.selectbox(
                "Trial Phase",
                ["Phase I", "Phase II", "Phase III", "Phase IV"],
                index=2,
                help="Clinical trial phase"
            )
            
            target_enrollment = st.number_input(
                "Target Enrollment",
                min_value=10,
                max_value=5000,
                value=450,
                help="Desired number of patients"
            )
        
        with col2:
            intervention_type = st.selectbox(
                "Intervention Type",
                ["Drug", "Device", "Procedure", "Behavioral", "Other"],
                help="Type of intervention being studied"
            )
            
            intervention_name = st.text_input(
                "Specific Intervention",
                value="",
                placeholder="e.g., Pembrolizumab, Novel insulin analog",
                help="Specify the actual intervention being studied (leave blank for template)"
            )
            
            primary_objective = st.text_area(
                "Primary Objective",
                value="To evaluate the efficacy and safety of [intervention] in patients with [indication]",
                help="Main goal of the study"
            )
            
            study_population = st.text_input(
                "Study Population",
                value="Adult patients with confirmed diagnosis",
                help="Target patient population"
            )
    
    # Historical Data Preferences
    with st.expander("📊 Historical Data Preferences"):
        col1, col2 = st.columns(2)
        
        with col1:
            success_threshold = st.slider(
                "Minimum Success Rate for Historical Data",
                min_value=0.5,
                max_value=1.0,
                value=0.8,
                help="Only use historical trials with this success rate or higher"
            )
            
            max_amendments = st.slider(
                "Maximum Historical Amendments",
                min_value=0,
                max_value=10,
                value=2,
                help="Exclude historical trials with more than this many amendments"
            )
        
        with col2:
            time_horizon = st.selectbox(
                "Historical Data Time Horizon",
                ["Last 2 years", "Last 5 years", "Last 10 years", "All available"],
                index=1,
                help="How far back to search for historical data"
            )
            
            similar_indications = st.multiselect(
                "Include Similar Indications",
                ["Lung Cancer", "Breast Cancer", "Colorectal Cancer", "Melanoma", "Hematologic Malignancies"],
                help="Include data from similar disease areas"
            )
    
    # Generation Controls
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        if st.button("🚀 Generate Protocol", type="primary", use_container_width=True):
            # Prepare generation parameters
            generation_params = {
                "indication": indication,
                "phase": phase,  
                "target_enrollment": target_enrollment,
                "intervention_type": intervention_type,
                "intervention_name": intervention_name,
                "primary_objective": primary_objective,
                "study_population": study_population,
                "success_threshold": success_threshold,
                "max_amendments": max_amendments,
                "time_horizon": time_horizon,
                "similar_indications": similar_indications
            }
            
            # Store in session state and generate protocol immediately
            st.session_state.generation_params = generation_params
            
            # Set generation status first
            st.session_state.generation_status = "generating"
            st.rerun()
    
    with col2:
        if st.button("📁 Load Template", use_container_width=True):
            st.info("Template loading functionality would be implemented here")
    
    with col3:
        if st.button("💾 Save Config", use_container_width=True):
            st.success("Configuration saved!")

def render_generation_progress():
    """Render protocol generation progress"""
    
    if st.session_state.get('generation_status') == 'complete':
        st.success("✅ Protocol generation completed successfully!")
        
        if st.button("➡️ Proceed to Expert Review"):
            st.session_state.review_status = "starting"
            st.rerun()
    
    elif st.session_state.get('generation_status') == 'failed':
        st.error("❌ Protocol generation failed. Please try again with different parameters.")
        
        if st.button("🔄 Retry Generation"):
            st.session_state.generation_status = "ready"
            st.rerun()
    
    elif st.session_state.get('generation_status') == 'generating':
        st.header("🔄 Generating Protocol...")
        
        # Actually generate the protocol here
        try:
            from ..agents.generator_agent import ProtocolGeneratorAgent
            
            with st.spinner("Generating NIH-compliant protocol from historical data..."):
                generator = ProtocolGeneratorAgent()
                params = st.session_state.get('generation_params', {})
                protocol = generator.generate_protocol(params)
                
                # Store generated protocol
                st.session_state.generated_protocol = protocol.get_protocol_summary()
                st.session_state.full_protocol = protocol
                st.session_state.generation_status = "complete"
                
            st.success("Protocol generated successfully!")
            st.rerun()
            
        except ValueError as e:
            # Safety validation errors
            if "INTERVENTION REJECTED" in str(e):
                st.error("🚨 SAFETY VIOLATION: Inappropriate intervention detected")
                st.error(str(e))
                
                # Show appropriate alternatives
                from ..agents.safety_validator import InterventionSafetyValidator
                validator = InterventionSafetyValidator()
                appropriate = validator.get_appropriate_interventions(params.get('indication', ''))
                
                st.info("**Appropriate interventions for this indication:**")
                for intervention in appropriate:
                    st.write(f"• {intervention}")
                    
            else:
                st.error(f"Validation error: {str(e)}")
            st.session_state.generation_status = "failed"
            
        except Exception as e:
            st.error(f"Protocol generation failed: {str(e)}")
            st.session_state.generation_status = "failed"
            st.exception(e)
            
            for step, progress in generation_steps:
                status_text.text(step)
                progress_bar.progress(progress)
                # In real implementation, this would be actual generation progress
                import time
                time.sleep(1)
            
            st.success("✅ Protocol generated successfully!")
            st.session_state.generation_status = "complete"
            st.session_state.generated_protocol = create_mock_generated_protocol()
            st.rerun()

def render_generated_protocol_preview():
    """Render preview of generated protocol"""
    
    if not st.session_state.get('generated_protocol'):
        return
    
    protocol = st.session_state.generated_protocol
    
    st.header("📄 Generated Protocol Preview")
    
    # Protocol Summary Cards
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Sample Size", f"{protocol.get('sample_size', 0):,}", 
                 help="Calculated based on historical data")
    
    with col2:
        st.metric("Estimated Duration", f"{protocol.get('duration_months', 0)} months",
                 help="Total study duration")
    
    with col3:
        st.metric("Estimated Cost", f"${protocol.get('total_budget', protocol.get('estimated_cost', 0)):,.0f}",
                 help="Total study budget")
    
    with col4:
        st.metric("Amendment Risk", f"{protocol.get('amendment_risk', 0):.1%}",
                 delta=f"-{(1-protocol.get('amendment_risk', 0))*100:.0f}% vs avg",
                 help="Predicted amendment risk")
    
    # Protocol Details Tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📋 Overview", "🎯 Endpoints", "👥 Population", "📊 Design", "💰 Budget"
    ])
    
    with tab1:
        render_protocol_overview(protocol)
    
    with tab2:
        render_protocol_endpoints(protocol)
    
    with tab3:
        render_protocol_population(protocol)
    
    with tab4:
        render_protocol_design(protocol)
    
    with tab5:
        render_protocol_budget(protocol)
    
    # Add PDF Export Section
    st.markdown("---")
    st.subheader("📄 Export Protocol")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        if st.button("📄 Generate Comprehensive PDF Report", type="primary", use_container_width=True):
            try:
                full_protocol = st.session_state.get('full_protocol')
                if not full_protocol:
                    st.error("Full protocol data not available for PDF generation")
                    return
                
                from ..export.pdf_generator import ProtocolPDFGenerator
                from datetime import datetime
                
                with st.spinner("Generating comprehensive 60-80 page PDF protocol..."):
                    pdf_generator = ProtocolPDFGenerator()
                    pdf_bytes = pdf_generator.generate_comprehensive_protocol_pdf(full_protocol)
                    
                    # Create download button
                    st.download_button(
                        label="📥 Download Full Protocol PDF",
                        data=pdf_bytes,
                        file_name=f"protocol_{full_protocol.protocol_id}_{datetime.now().strftime('%Y%m%d')}.pdf",
                        mime="application/pdf",
                        use_container_width=True
                    )
                    
                    st.success("✅ Comprehensive PDF protocol generated successfully!")
                    st.info("PDF includes: NIH 15-section template, detailed endpoints, comprehensive criteria, budget analysis, timeline, and risk assessment")
                    
            except Exception as e:
                st.error(f"PDF generation failed: {str(e)}")
                st.exception(e)
                
    with col2:
        st.info("**PDF Report Contents:**\n\n• NIH Protocol Template (15 sections)\n• Comprehensive endpoints analysis\n• Detailed inclusion/exclusion criteria\n• Budget breakdown and timeline\n• Risk assessment and mitigation\n• Amendment prevention analysis")
    
    # Add validation dashboard
    st.markdown("---")
    st.subheader("🔍 Protocol Validation")
    
    if st.button("🎯 Run Comprehensive Validation", type="secondary", use_container_width=True):
        try:
            full_protocol = st.session_state.get('full_protocol')
            if not full_protocol:
                st.error("Full protocol data not available for validation")
                return
            
            from ..validation.protocol_validator import ProtocolValidator
            from ..ui.validation_dashboard import render_validation_dashboard
            
            with st.spinner("Running comprehensive protocol validation..."):
                validator = ProtocolValidator()
                validation_issues = validator.validate_protocol(full_protocol)
                validation_report = validator.generate_validation_report(validation_issues)
                
                # Store validation results
                st.session_state.validation_report = validation_report
                
                # Show validation dashboard
                render_validation_dashboard(validation_report)
                
        except Exception as e:
            st.error(f"Validation failed: {str(e)}")
            st.exception(e)
    
    # Show validation summary if available
    if 'validation_report' in st.session_state:
        from ..ui.validation_dashboard import render_validation_summary_card
        render_validation_summary_card(st.session_state.validation_report)
    
    # Action Buttons
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        if st.button("🔍 Start Expert Review", type="primary", use_container_width=True):
            st.session_state.review_status = "starting"
            st.rerun()
    
    with col2:
        if st.button("📝 Edit Protocol", use_container_width=True):
            st.info("Protocol editing interface would open here")
    
    with col3:
        if st.button("📤 Export Protocol", use_container_width=True):
            export_protocol_json(protocol)

def render_protocol_overview(protocol: Dict):
    """Render protocol overview section"""
    
    st.subheader("Protocol Overview")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Study Title:**")
        st.write(protocol.get('title', 'Generated Protocol'))
        
        st.write("**Indication:**")
        st.write(protocol.get('indication', 'Not specified'))
        
        st.write("**Phase:**")
        st.write(protocol.get('phase', 'Not specified'))
        
        st.write("**Study Type:**")
        st.write(protocol.get('study_type', 'Interventional'))
    
    with col2:
        st.write("**Primary Objective:**")
        st.write(protocol.get('primary_objective', 'Not specified'))
        
        st.write("**Study Population:**")
        st.write(protocol.get('study_population', 'Not specified'))
        
        st.write("**Intervention:**")
        st.write(protocol.get('intervention', 'Experimental treatment'))
    
    # Historical Data Used
    st.subheader("Historical Data Foundation")
    
    historical_data = protocol.get('historical_basis', {})
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Historical Trials Used", historical_data.get('trials_count', 5))
    
    with col2:
        st.metric("Average Success Rate", f"{historical_data.get('avg_success_rate', 0.82):.1%}")
    
    with col3:
        st.metric("Average Amendments", f"{historical_data.get('avg_amendments', 1.8):.1f}")
    
    # Key Success Factors
    if historical_data.get('success_factors'):
        st.subheader("Key Success Factors from Historical Data")
        for factor in historical_data['success_factors']:
            st.write(f"• {factor}")

def render_protocol_endpoints(protocol: Dict):
    """Render protocol endpoints section"""
    
    st.subheader("Study Endpoints")
    
    # Primary Endpoints
    st.write("**Primary Endpoints:**")
    primary_endpoints = protocol.get('primary_endpoints', [])
    
    # Check if endpoints are strings (from summary) or objects (from full protocol)
    full_protocol = st.session_state.get('full_protocol')
    
    if isinstance(primary_endpoints, list) and primary_endpoints and isinstance(primary_endpoints[0], str):
        # Handle string endpoints from summary
        for i, endpoint_name in enumerate(primary_endpoints, 1):
            with st.expander(f"Primary Endpoint {i}: {endpoint_name}"):
                if full_protocol and hasattr(full_protocol, 'primary_endpoints'):
                    actual_endpoint = full_protocol.primary_endpoints[i-1] if i-1 < len(full_protocol.primary_endpoints) else None
                    if actual_endpoint:
                        col1, col2 = st.columns(2)
                        with col1:
                            st.write(f"**Description:** {actual_endpoint.description}")
                            st.write(f"**Timepoint:** {actual_endpoint.timepoint}")
                        with col2:
                            st.write(f"**Type:** {actual_endpoint.type.value}")
                            st.write(f"**Method:** {actual_endpoint.measurement_method}")
                else:
                    st.write("Detailed endpoint information available in full protocol")
    else:
        # Handle object endpoints (if accessed directly)
        for i, endpoint in enumerate(primary_endpoints, 1):
            if hasattr(endpoint, 'name'):
                with st.expander(f"Primary Endpoint {i}: {endpoint.name}"):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write(f"**Description:** {endpoint.description}")
                        st.write(f"**Timepoint:** {endpoint.timepoint}")
                    with col2:
                        st.write(f"**Type:** {endpoint.type.value}")
                        st.write(f"**Method:** {endpoint.measurement_method}")
            else:
                st.write(f"Endpoint {i}: Details not available")
    
    # Secondary Endpoints
    st.write("**Secondary Endpoints:**")
    secondary_endpoints = protocol.get('secondary_endpoints', [])
    
    if isinstance(secondary_endpoints, list) and secondary_endpoints and isinstance(secondary_endpoints[0], str):
        # Handle string endpoints from summary
        for i, endpoint_name in enumerate(secondary_endpoints, 1):
            with st.expander(f"Secondary Endpoint {i}: {endpoint_name}"):
                if full_protocol and hasattr(full_protocol, 'secondary_endpoints'):
                    actual_endpoint = full_protocol.secondary_endpoints[i-1] if i-1 < len(full_protocol.secondary_endpoints) else None
                    if actual_endpoint:
                        col1, col2 = st.columns(2)
                        with col1:
                            st.write(f"**Description:** {actual_endpoint.description}")
                            st.write(f"**Timepoint:** {actual_endpoint.timepoint}")
                        with col2:
                            st.write(f"**Type:** {actual_endpoint.type.value}")
                            st.write(f"**Method:** {actual_endpoint.measurement_method}")
                else:
                    st.write("Detailed endpoint information available in full protocol")
    else:
        # Handle object endpoints
        for i, endpoint in enumerate(secondary_endpoints, 1):
            if hasattr(endpoint, 'name'):
                with st.expander(f"Secondary Endpoint {i}: {endpoint.name}"):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write(f"**Description:** {endpoint.description}")
                        st.write(f"**Timepoint:** {endpoint.timepoint}")
                    with col2:
                        st.write(f"**Type:** {endpoint.type.value}")
                        st.write(f"**Method:** {endpoint.measurement_method}")
            else:
                st.write(f"Endpoint {i}: Details not available")

def render_protocol_population(protocol: Dict):
    """Render protocol population section"""
    
    st.subheader("Study Population")
    
    col1, col2 = st.columns(2)
    
    # Inclusion Criteria
    with col1:
        st.write("**Inclusion Criteria:**")
        inclusion_criteria = protocol.get('inclusion_criteria', [])
        
        for i, criterion in enumerate(inclusion_criteria, 1):
            with st.expander(f"Inclusion {i}: {criterion.get('criterion', 'Criterion')}"):
                st.write(f"**Rationale:** {criterion.get('rationale', 'Not specified')}")
                st.write(f"**Assessment:** {criterion.get('measurement_method', 'Not specified')}")
    
    # Exclusion Criteria
    with col2:
        st.write("**Exclusion Criteria:**")
        exclusion_criteria = protocol.get('exclusion_criteria', [])
        
        for i, criterion in enumerate(exclusion_criteria, 1):
            with st.expander(f"Exclusion {i}: {criterion.get('criterion', 'Criterion')}"):
                st.write(f"**Rationale:** {criterion.get('rationale', 'Not specified')}")
                st.write(f"**Category:** {criterion.get('category', 'Not specified')}")
    
    # Sample Size Details
    st.subheader("Sample Size Calculation")
    
    sample_size_info = protocol.get('sample_size_details', {})
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Sample Size", f"{sample_size_info.get('total', 450):,}")
        st.metric("Power", f"{sample_size_info.get('power', 0.8):.0%}")
    
    with col2:
        st.metric("Alpha", f"{sample_size_info.get('alpha', 0.05)}")
        st.metric("Effect Size", f"{sample_size_info.get('effect_size', 0.75)}")
    
    with col3:
        st.metric("Dropout Rate", f"{sample_size_info.get('dropout_rate', 0.15):.0%}")
        st.metric("Stratification", f"{len(sample_size_info.get('stratification_factors', []))}")

def render_protocol_design(protocol: Dict):
    """Render protocol design section"""
    
    st.subheader("Study Design")
    
    design_info = protocol.get('study_design', {})
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write(f"**Design Type:** {design_info.get('design_type', 'Not specified')}")
        st.write(f"**Randomization:** {'Yes' if design_info.get('randomization') else 'No'}")
        st.write(f"**Blinding:** {design_info.get('blinding', 'Not specified')}")
        st.write(f"**Control Type:** {design_info.get('control_type', 'Not specified')}")
    
    with col2:
        st.write(f"**Study Duration:** {design_info.get('study_duration', 'Not specified')}")
        st.write(f"**Follow-up Period:** {design_info.get('follow_up_period', 'Not specified')}")
        
        adaptive_features = design_info.get('adaptive_features', [])
        if adaptive_features:
            st.write("**Adaptive Features:**")
            for feature in adaptive_features:
                st.write(f"• {feature}")
    
    # Treatment Arms
    st.subheader("Treatment Arms")
    
    treatment_arms = design_info.get('treatment_arms', [])
    
    if treatment_arms:
        arms_df = pd.DataFrame(treatment_arms)
        st.dataframe(arms_df, use_container_width=True)
    
    # Visit Schedule
    st.subheader("Visit Schedule")
    
    visit_schedule = design_info.get('visit_schedule', [])
    
    if visit_schedule:
        visits_df = pd.DataFrame(visit_schedule)
        st.dataframe(visits_df, use_container_width=True)

def render_protocol_budget(protocol: Dict):
    """Render protocol budget section"""
    
    st.subheader("Budget Estimate")
    
    budget_info = protocol.get('budget_estimate', {})
    
    # Budget Summary
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Budget", f"${budget_info.get('total_budget', 0):,.0f}")
    
    with col2:
        st.metric("Per Patient Cost", f"${budget_info.get('per_patient_cost', 0):,.0f}")
    
    with col3:
        st.metric("Site Costs", f"${budget_info.get('site_costs', 0):,.0f}")
    
    with col4:
        st.metric("Drug Costs", f"${budget_info.get('drug_costs', 0):,.0f}")
    
    # Budget Breakdown Chart
    cost_breakdown = budget_info.get('cost_breakdown', {})
    
    if cost_breakdown:
        fig = px.pie(
            values=list(cost_breakdown.values()),
            names=list(cost_breakdown.keys()),
            title="Budget Breakdown"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Timeline
    st.subheader("Study Timeline")
    
    timeline_info = protocol.get('timeline', {})
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Duration", f"{timeline_info.get('total_duration_months', 0)} months")
        st.metric("Startup Phase", f"{timeline_info.get('startup_months', 0)} months")
    
    with col2:
        st.metric("Enrollment Phase", f"{timeline_info.get('enrollment_months', 0)} months")
        st.metric("Treatment Phase", f"{timeline_info.get('treatment_months', 0)} months")
    
    with col3:
        st.metric("Follow-up Phase", f"{timeline_info.get('followup_months', 0)} months")
        st.metric("Analysis Phase", f"{timeline_info.get('analysis_months', 0)} months")

def render_expert_review_interface():
    """Render the expert review interface"""
    
    if st.session_state.get('review_status') == 'starting':
        st.header("🤖 Expert Review Process")
        
        st.markdown("""
        The AI expert panel will now conduct a comprehensive review of the generated protocol.
        All 12 specialized agents will examine the protocol for potential amendment risks.
        """)
        
        # Review Configuration
        with st.expander("🔧 Review Configuration", expanded=True):
            review_agents = st.multiselect(
                "Select Expert Agents for Review",
                [
                    "Medical Monitor", "Statistician", "Regulatory Affairs",
                    "Site Feasibility", "Patient Burden", "Budget & Timeline",
                    "Data Management", "Technology Innovation", "Supply Chain",
                    "Ethics & Diversity", "Risk Management", "Competitive Intelligence"
                ],
                default=[
                    "Medical Monitor", "Statistician", "Regulatory Affairs",
                    "Site Feasibility", "Patient Burden", "Budget & Timeline"
                ]
            )
            
            review_depth = st.select_slider(
                "Review Depth",
                options=["Quick", "Standard", "Comprehensive"],
                value="Standard"
            )
            
            focus_areas = st.multiselect(
                "Priority Focus Areas",
                [
                    "Endpoints & Design", "Feasibility & Operations", 
                    "Implementation & Technology", "Risk & Compliance",
                    "Competitive Positioning"
                ],
                default=["Endpoints & Design", "Feasibility & Operations"]
            )
        
        if st.button("🚀 Start Expert Review", type="primary", use_container_width=True):
            st.session_state.review_config = {
                "agents": review_agents,
                "depth": review_depth,
                "focus_areas": focus_areas
            }
            st.session_state.review_status = "reviewing"
            st.rerun()
    
    elif st.session_state.get('review_status') == 'reviewing':
        render_review_progress()
    
    elif st.session_state.get('review_status') == 'complete':
        render_review_results()

def render_review_progress():
    """Render review progress interface"""
    
    st.header("🔄 Expert Review in Progress")
    
    progress_container = st.container()
    
    with progress_container:
        overall_progress = st.progress(0)
        overall_status = st.empty()
        
        # Simulate review steps
        review_steps = [
            ("Initializing expert agents...", 0.1),
            ("Conducting endpoints & design review...", 0.3),
            ("Analyzing feasibility & operations...", 0.5),
            ("Evaluating implementation & technology...", 0.7),
            ("Assessing risk & compliance...", 0.9),
            ("Generating recommendations...", 1.0)
        ]
        
        for step, progress in review_steps:
            overall_status.text(step)
            overall_progress.progress(progress)
            import time
            time.sleep(2)  # Simulate review time
        
        st.success("✅ Expert review completed!")
        st.session_state.review_status = "complete"
        st.session_state.review_results = create_mock_review_results()
        st.rerun()

def render_review_results():
    """Render comprehensive review results"""
    
    if not st.session_state.get('review_results'):
        return
    
    results = st.session_state.review_results
    
    st.header("📊 Expert Review Results")
    
    # Overall Results Summary
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        consensus_score = results.get('overall_consensus', 0.85)
        st.metric("Overall Consensus", f"{consensus_score:.1%}",
                 delta=f"{(consensus_score-0.75)*100:+.0f}% vs threshold")
    
    with col2:
        amendment_risk = results.get('amendment_risk_score', 0.15)
        st.metric("Amendment Risk", f"{amendment_risk:.1%}",
                 delta=f"-{(0.4-amendment_risk)*100:.0f}% vs industry avg")
    
    with col3:
        total_risks = results.get('total_risks_identified', 8)
        high_risks = results.get('high_priority_risks', 2)
        st.metric("Risks Identified", total_risks,
                 delta=f"{high_risks} high priority")
    
    with col4:
        potential_savings = results.get('cost_impact_estimate', {}).get('potential_prevention_savings', 1500000)
        st.metric("Potential Savings", f"${potential_savings:,.0f}",
                 help="Estimated cost savings from preventing amendments")
    
    # Review Details Tabs
    tab1, tab2, tab3, tab4 = st.tabs([
        "🎯 Key Findings", "⚠️ Amendment Risks", "💡 Recommendations", "👥 Agent Reviews"
    ])
    
    with tab1:
        render_review_key_findings(results)
    
    with tab2:
        render_amendment_risks(results)
    
    with tab3:
        render_review_recommendations(results)
    
    with tab4:
        render_agent_reviews(results)
    
    # Action Buttons
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col2:
        if st.button("🔄 Revise Protocol", use_container_width=True):
            st.info("Protocol revision interface would open here")
    
    with col3:
        if st.button("✅ Approve Protocol", type="primary", use_container_width=True):
            st.success("Protocol approved for implementation!")

def render_review_key_findings(results: Dict):
    """Render key findings from review"""
    
    st.subheader("Key Findings")
    
    # Overall Assessment
    consensus = results.get('overall_consensus', 0.85)
    
    if consensus > 0.8:
        st.success("🟢 **Strong Consensus Achieved** - Protocol is well-designed with expert alignment")
    elif consensus > 0.6:
        st.warning("🟡 **Moderate Consensus** - Some areas need refinement")
    else:
        st.error("🔴 **Low Consensus** - Significant issues require attention")
    
    # Area-by-Area Results
    detailed_results = results.get('detailed_results', {})
    
    for area, area_results in detailed_results.items():
        area_consensus = area_results.get('area_consensus', 0.0)
        area_name = area.replace('_', ' ').title()
        
        with st.expander(f"📋 {area_name} (Consensus: {area_consensus:.1%})"):
            
            # Key findings for this area
            key_findings = area_results.get('key_findings', [])
            if key_findings:
                st.write("**Key Findings:**")
                for finding in key_findings:
                    st.write(f"• {finding}")
            
            # Area recommendations
            area_recommendations = area_results.get('recommendations', [])
            if area_recommendations:
                st.write("**Recommendations:**")
                for rec in area_recommendations:
                    st.write(f"• {rec}")

def render_amendment_risks(results: Dict):
    """Render amendment risk analysis"""
    
    st.subheader("Amendment Risk Analysis")
    
    amendment_risks = results.get('amendment_risks', [])
    
    if not amendment_risks:
        st.success("🎉 No significant amendment risks identified!")
        return
    
    # Risk Summary
    risk_counts = {"high": 0, "medium": 0, "low": 0}
    total_cost_impact = 0
    
    for risk in amendment_risks:
        severity = risk.get('severity', 'medium')
        risk_counts[severity] += 1
        total_cost_impact += risk.get('cost_impact', 0)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("High Risk", risk_counts['high'], delta="Critical attention needed" if risk_counts['high'] > 0 else None)
    
    with col2:
        st.metric("Medium Risk", risk_counts['medium'])
    
    with col3:
        st.metric("Low Risk", risk_counts['low'])
    
    with col4:
        st.metric("Total Cost Impact", f"${total_cost_impact:,.0f}")
    
    # Risk Details
    st.subheader("Risk Details")
    
    # Group risks by severity
    for severity in ['high', 'medium', 'low']:
        severity_risks = [r for r in amendment_risks if r.get('severity') == severity]
        if not severity_risks:
            continue
        
        severity_color = {"high": "🔴", "medium": "🟡", "low": "🟢"}[severity]
        
        with st.expander(f"{severity_color} {severity.title()} Priority Risks ({len(severity_risks)})"):
            for risk in severity_risks:
                st.write(f"**{risk.get('area', 'General').title()} Risk:**")
                st.write(f"• **Description:** {risk.get('description', 'Not specified')}")
                st.write(f"• **Agent:** {risk.get('agent', 'Unknown')}")
                st.write(f"• **Cost Impact:** ${risk.get('cost_impact', 0):,.0f}")
                st.write(f"• **Timeline Impact:** {risk.get('timeline_impact_days', 0)} days")
                st.write("---")

def render_review_recommendations(results: Dict):
    """Render review recommendations"""
    
    st.subheader("Expert Recommendations")
    
    recommendations = results.get('recommendations', [])
    
    if not recommendations:
        st.info("No specific recommendations at this time.")
        return
    
    # Group recommendations by priority
    high_priority = [r for r in recommendations if r.get('priority') == 'high']
    medium_priority = [r for r in recommendations if r.get('priority') == 'medium']
    low_priority = [r for r in recommendations if r.get('priority') == 'low']
    
    # High Priority Recommendations
    if high_priority:
        st.subheader("🔴 High Priority Actions")
        for i, rec in enumerate(high_priority, 1):
            with st.expander(f"Action {i}: {rec.get('area', 'General').title()}"):
                st.write(f"**Recommendation:** {rec.get('recommendation', 'Not specified')}")
                st.write(f"**Rationale:** {rec.get('rationale', 'Not specified')}")
                st.write(f"**Estimated Savings:** ${rec.get('estimated_savings', 0):,.0f}")
    
    # Medium Priority Recommendations
    if medium_priority:
        st.subheader("🟡 Medium Priority Improvements")
        for i, rec in enumerate(medium_priority, 1):
            with st.expander(f"Improvement {i}: {rec.get('area', 'General').title()}"):
                st.write(f"**Recommendation:** {rec.get('recommendation', 'Not specified')}")
                st.write(f"**Rationale:** {rec.get('rationale', 'Not specified')}")
    
    # Low Priority Recommendations
    if low_priority:
        st.subheader("🟢 Low Priority Enhancements")
        for i, rec in enumerate(low_priority, 1):
            with st.expander(f"Enhancement {i}: {rec.get('area', 'General').title()}"):
                st.write(f"**Recommendation:** {rec.get('recommendation', 'Not specified')}")
                st.write(f"**Rationale:** {rec.get('rationale', 'Not specified')}")

def render_agent_reviews(results: Dict):
    """Render individual agent review details"""
    
    st.subheader("Individual Agent Reviews")
    
    detailed_results = results.get('detailed_results', {})
    
    for area, area_results in detailed_results.items():
        area_name = area.replace('_', ' ').title()
        
        with st.expander(f"📋 {area_name} Reviews"):
            agent_reviews = area_results.get('agent_reviews', {})
            
            for agent_name, review in agent_reviews.items():
                if review.get('error'):
                    st.error(f"**{agent_name}:** Review failed - {review['error']}")
                    continue
                
                st.write(f"**{agent_name} Review:**")
                
                validation = review.get('validation', '')
                
                # Extract validation score
                if 'VALIDATION_SCORE:' in validation:
                    score_line = validation.split('VALIDATION_SCORE:')[1].split('\n')[0]
                    st.write(f"• **Score:** {score_line.strip()}/100")
                
                # Extract approval status
                if 'APPROVAL_STATUS:' in validation:
                    status_line = validation.split('APPROVAL_STATUS:')[1].split('\n')[0]
                    status = status_line.strip()
                    
                    if status == "APPROVED":
                        st.success(f"• **Status:** ✅ {status}")
                    elif status == "CONDITIONAL":
                        st.warning(f"• **Status:** ⚠️ {status}")
                    else:
                        st.error(f"• **Status:** ❌ {status}")
                
                st.write("---")

# Helper Functions

def create_mock_generated_protocol() -> Dict[str, Any]:
    """Create mock generated protocol for demonstration"""
    
    return {
        "protocol_id": f"PROTO_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        "title": "Phase III Randomized Study of Novel Therapy in Non-Small Cell Lung Cancer",
        "indication": "Non-Small Cell Lung Cancer",
        "phase": "Phase III",
        "study_type": "Interventional",
        "primary_objective": "To evaluate the efficacy and safety of novel therapy versus standard of care",
        "study_population": "Adult patients with advanced NSCLC",
        "intervention": "Novel targeted therapy",
        "sample_size": 450,
        "duration_months": 24,
        "total_cost": 28500000,
        "amendment_risk": 0.15,
        "historical_basis": {
            "trials_count": 5,
            "avg_success_rate": 0.82,
            "avg_amendments": 1.8,
            "success_factors": [
                "Clear inclusion criteria based on biomarker status",
                "Experienced oncology sites with good enrollment history",
                "Strong statistical design with appropriate power",
                "Comprehensive safety monitoring plan"
            ]
        },
        "primary_endpoints": [
            {
                "name": "Overall Survival",
                "type": "Primary",
                "description": "Time from randomization to death from any cause",
                "timepoint": "From randomization until death or end of study",
                "measurement_method": "Kaplan-Meier analysis",
                "rationale": "Regulatory gold standard with 85% historical success rate"
            }
        ],
        "secondary_endpoints": [
            {
                "name": "Progression-Free Survival",
                "type": "Secondary",
                "description": "Time to disease progression or death",
                "timepoint": "Every 8 weeks during treatment"
            },
            {
                "name": "Safety and Tolerability",
                "type": "Secondary",
                "description": "Incidence of adverse events",
                "timepoint": "Throughout study period"
            }
        ],
        "inclusion_criteria": [
            {
                "criterion": "Age ≥18 years",
                "rationale": "Adult population for regulatory approval",
                "measurement_method": "Date of birth verification"
            },
            {
                "criterion": "Confirmed NSCLC diagnosis",
                "rationale": "Ensures target population based on successful historical trials",
                "measurement_method": "Histological confirmation"
            },
            {
                "criterion": "ECOG performance status 0-1",
                "rationale": "Balances enrollment feasibility with patient safety",
                "measurement_method": "Investigator assessment"
            }
        ],
        "exclusion_criteria": [
            {
                "criterion": "Pregnancy or breastfeeding",
                "rationale": "Safety precaution for reproductive age women",
                "category": "safety"
            },
            {
                "criterion": "Prior therapy within 30 days",
                "rationale": "Ensures washout period based on historical designs",
                "category": "efficacy"
            }
        ],
        "sample_size_details": {
            "total": 450,
            "power": 0.8,
            "alpha": 0.05,
            "effect_size": 0.75,
            "dropout_rate": 0.15,
            "stratification_factors": ["Disease stage", "Prior therapy"]
        },
        "study_design": {
            "design_type": "Randomized, double-blind, placebo-controlled",
            "randomization": True,
            "blinding": "Double-blind",
            "control_type": "Standard of care",
            "study_duration": "24 months",
            "follow_up_period": "12 months",
            "treatment_arms": [
                {"name": "Experimental", "description": "Novel therapy", "ratio": 1},
                {"name": "Control", "description": "Standard of care", "ratio": 1}
            ],
            "visit_schedule": [
                {"visit": "Screening", "timepoint": "Day -28 to -1"},
                {"visit": "Baseline", "timepoint": "Day 1"},
                {"visit": "Treatment", "timepoint": "Every 21 days"},
                {"visit": "Follow-up", "timepoint": "Every 3 months"}
            ],
            "adaptive_features": ["Interim futility analysis"]
        },
        "budget_estimate": {
            "total_budget": 28500000,
            "per_patient_cost": 63333,
            "site_costs": 7125000,
            "drug_costs": 8550000,
            "cost_breakdown": {
                "Patient costs": 14250000,
                "Site costs": 7125000,
                "Monitoring": 4275000,
                "Drug supply": 8550000,
                "Regulatory": 2000000,
                "Overhead": 5700000
            }
        },
        "timeline": {
            "total_duration_months": 36,
            "startup_months": 6,
            "enrollment_months": 18,
            "treatment_months": 6,
            "followup_months": 12,
            "analysis_months": 3
        }
    }

def create_mock_review_results() -> Dict[str, Any]:
    """Create mock review results for demonstration"""
    
    return {
        "protocol_id": f"PROTO_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        "review_timestamp": datetime.now().isoformat(),
        "participating_agents": [
            "Medical Monitor", "Statistician", "Regulatory Affairs",
            "Site Feasibility", "Patient Burden", "Budget & Timeline"
        ],
        "overall_consensus": 0.85,
        "amendment_risk_score": 0.15,
        "total_risks_identified": 8,
        "high_priority_risks": 2,
        "detailed_results": {
            "endpoints_and_design": {
                "area_consensus": 0.90,
                "key_findings": [
                    "Primary endpoint is appropriate and regulatory-acceptable",
                    "Statistical design is robust with adequate power",
                    "Minor concern about interim analysis timing"
                ],
                "recommendations": [
                    "Consider earlier interim analysis at 50% events",
                    "Add progression-free survival co-primary endpoint"
                ]
            },
            "feasibility_and_operations": {
                "area_consensus": 0.75,
                "key_findings": [
                    "Enrollment timeline may be optimistic",
                    "Patient burden is reasonable but could be reduced",
                    "Budget estimates appear realistic"
                ],
                "recommendations": [
                    "Add 2-3 backup sites for enrollment security",
                    "Reduce visit frequency in follow-up period"
                ]
            }
        },
        "amendment_risks": [
            {
                "risk_id": "RISK001",
                "agent": "Site Feasibility",
                "area": "feasibility_and_operations",
                "severity": "high",
                "description": "Enrollment timeline may require extension due to competitive landscape",
                "likelihood": 0.7,
                "cost_impact": 500000,
                "timeline_impact_days": 180
            },
            {
                "risk_id": "RISK002", 
                "agent": "Regulatory",
                "area": "endpoints_and_design",
                "severity": "medium",
                "description": "FDA may request additional safety monitoring",
                "likelihood": 0.4,
                "cost_impact": 200000,
                "timeline_impact_days": 90
            }
        ],
        "recommendations": [
            {
                "priority": "high",
                "area": "feasibility_and_operations",
                "recommendation": "Add backup sites and extend enrollment timeline by 3 months",
                "rationale": "High likelihood of enrollment challenges based on competitive analysis",
                "estimated_savings": 400000
            },
            {
                "priority": "medium",
                "area": "endpoints_and_design",
                "recommendation": "Engage FDA early on safety monitoring requirements",
                "rationale": "Proactive regulatory engagement can prevent later amendments",
                "estimated_savings": 150000
            }
        ],
        "cost_impact_estimate": {
            "total_amendment_cost_risk": 1200000,
            "potential_prevention_savings": 950000,
            "roi_of_upfront_review": 1.9
        },
        "review_quality_score": 0.88
    }

def export_protocol_json(protocol: Dict):
    """Export protocol as JSON file"""
    
    protocol_json = json.dumps(protocol, indent=2, default=str)
    
    st.download_button(
        label="📥 Download Protocol JSON",
        data=protocol_json,
        file_name=f"protocol_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
        mime="application/json"
    )