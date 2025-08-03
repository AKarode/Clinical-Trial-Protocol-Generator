"""
Clinical Trial Protocol AI Designer - Generator-Based Workflow
Multi-Agent System with Historical Data-Driven Protocol Generation and Expert Review
"""

import streamlit as st
import time
from datetime import datetime
from typing import Dict, List, Optional

# Import our new modules
from src.agents.generator_agent import ProtocolGeneratorAgent
from src.agents.review_coordinator import ProtocolReviewCoordinator
from src.ui.protocol_generator_ui import (
    render_protocol_generation_interface,
    render_generation_progress,
    render_generated_protocol_preview,
    render_expert_review_interface
)
from src.ui.database_manager_ui import render_database_manager
from src.database.protocol_database import ProtocolDatabase
from src.database.protocol_seeder import ProtocolSeeder

# Page configuration
st.set_page_config(
    page_title="Clinical Trial Protocol AI Designer",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
.main-header {
    padding: 1rem 0;
    border-bottom: 2px solid #f0f2f6;
    margin-bottom: 2rem;
    text-align: center;
}
.workflow-step {
    background-color: #f8f9fa;
    padding: 1rem;
    border-radius: 8px;
    border-left: 4px solid #007bff;
    margin: 1rem 0;
}
.metric-card {
    background-color: #ffffff;
    padding: 1rem;
    border-radius: 8px;
    border: 1px solid #e9ecef;
    box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}
.success-banner {
    background: linear-gradient(90deg, #28a745, #20c997);
    color: white;
    padding: 1rem;
    border-radius: 8px;
    text-align: center;
    margin: 1rem 0;
}
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize all session state variables"""
    
    if 'protocol_generator' not in st.session_state:
        st.session_state.protocol_generator = ProtocolGeneratorAgent()
    
    if 'review_coordinator' not in st.session_state:
        st.session_state.review_coordinator = ProtocolReviewCoordinator()
    
    if 'workflow_stage' not in st.session_state:
        st.session_state.workflow_stage = "configuration"
    
    if 'generation_params' not in st.session_state:
        st.session_state.generation_params = {}
    
    if 'generated_protocol' not in st.session_state:
        st.session_state.generated_protocol = None
    
    if 'review_results' not in st.session_state:
        st.session_state.review_results = None
    
    if 'generation_status' not in st.session_state:
        st.session_state.generation_status = "ready"
    
    if 'review_status' not in st.session_state:
        st.session_state.review_status = "ready"
    
    if 'show_database_manager' not in st.session_state:
        st.session_state.show_database_manager = False

def render_workflow_header():
    """Render the main workflow header"""
    
    st.markdown('<div class="main-header">', unsafe_allow_html=True)
    st.title("🧬 Clinical Trial Protocol AI Designer")
    st.markdown("### Generator-Based Workflow with Expert Review")
    st.markdown("*Leveraging historical data to prevent amendments and reduce costs*")
    st.markdown('</div>', unsafe_allow_html=True)

def render_workflow_progress():
    """Render workflow progress indicator"""
    
    workflow_stages = [
        ("Configuration", "configuration"),
        ("Generation", "generation"), 
        ("Review", "review"),
        ("Finalization", "finalization")
    ]
    
    current_stage = st.session_state.workflow_stage
    current_index = next((i for i, (_, sid) in enumerate(workflow_stages) if sid == current_stage), 0)
    
    # Progress indicator
    col1, col2, col3, col4 = st.columns(4)
    
    for i, (col, (stage_name, stage_id)) in enumerate(zip([col1, col2, col3, col4], workflow_stages)):
        with col:
            if stage_id == current_stage:
                st.markdown(f"**🔄 {stage_name}**")
                st.progress(1.0)
            elif i < current_index:
                st.markdown(f"✅ {stage_name}")
                st.progress(1.0)
            else:
                st.markdown(f"⏳ {stage_name}")
                st.progress(0.0)

def render_sidebar_controls():
    """Render sidebar controls and information"""
    
    st.sidebar.header("🎛️ Workflow Controls")
    
    # Database Management
    st.sidebar.subheader("🗄️ Database")
    
    if st.sidebar.button("📊 Manage Historical Protocols"):
        st.session_state.show_database_manager = True
        st.rerun()
    
    # Auto-initialize database if empty
    try:
        db = ProtocolDatabase()
        stats = db.get_database_statistics()
        protocol_count = stats.get('total_protocols', 0)
        
        st.sidebar.metric("Historical Protocols", protocol_count)
        
        if protocol_count == 0:
            if st.sidebar.button("🚀 Initialize Database"):
                with st.sidebar.spinner("Loading protocols..."):
                    seeder = ProtocolSeeder(db)
                    results = seeder.seed_database()
                    st.sidebar.success(f"Added {results['total_protocols']} protocols!")
                    st.rerun()
        
        db.close()
    except Exception as e:
        st.sidebar.error(f"Database error: {str(e)}")
        if st.sidebar.button("🔄 Reset Database"):
            try:
                import os
                if os.path.exists("protocol_database.db"):
                    os.remove("protocol_database.db")
                st.sidebar.success("Database reset. Reload the page.")
            except:
                pass
    
    # Current Status
    st.sidebar.subheader("Current Status")
    current_stage = st.session_state.workflow_stage
    stage_descriptions = {
        "configuration": "Setting up protocol parameters",
        "generation": "AI generating protocol from historical data",
        "review": "Expert agents reviewing protocol",
        "finalization": "Preparing final protocol"
    }
    
    st.sidebar.info(f"**Stage:** {current_stage.title()}")
    st.sidebar.write(stage_descriptions.get(current_stage, "Processing..."))
    
    # Workflow Statistics
    if st.session_state.generated_protocol:
        st.sidebar.subheader("📊 Protocol Metrics")
        protocol = st.session_state.generated_protocol
        
        st.sidebar.metric("Sample Size", f"{protocol.get('sample_size', 0):,}")
        st.sidebar.metric("Estimated Cost", f"${protocol.get('total_budget', protocol.get('estimated_cost', 0)):,.0f}")
        st.sidebar.metric("Amendment Risk", f"{protocol.get('amendment_risk', 0):.1%}")
    
    if st.session_state.review_results:
        st.sidebar.subheader("🔍 Review Results")
        results = st.session_state.review_results
        
        st.sidebar.metric("Expert Consensus", f"{results.get('overall_consensus', 0):.1%}")
        st.sidebar.metric("Risks Found", results.get('total_risks_identified', 0))
        st.sidebar.metric("Potential Savings", f"${results.get('cost_impact_estimate', {}).get('potential_prevention_savings', 0):,.0f}")
    
    # Reset Controls
    st.sidebar.subheader("🔄 Controls")
    
    if st.sidebar.button("🆕 Start New Protocol"):
        # Reset all session state
        for key in list(st.session_state.keys()):
            if key not in ['protocol_generator', 'review_coordinator']:
                del st.session_state[key]
        st.session_state.workflow_stage = "configuration"
        st.rerun()
    
    if st.sidebar.button("📊 View Analytics"):
        st.sidebar.info("Analytics dashboard would open here")
    
    if st.sidebar.button("💾 Export Data"):
        st.sidebar.info("Export functionality would be available here")

def main():
    """Main application function"""
    
    # Initialize session state
    initialize_session_state()
    
    # Check if database manager should be shown
    if st.session_state.get('show_database_manager'):
        render_database_manager()
        
        # Back button
        if st.button("⬅️ Back to Protocol Generator"):
            st.session_state.show_database_manager = False
            st.rerun()
        
        return
    
    # Render main interface
    render_workflow_header()
    render_workflow_progress()
    
    # Sidebar controls
    with st.sidebar:
        render_sidebar_controls()
    
    # Main workflow content
    current_stage = st.session_state.workflow_stage
    
    if current_stage == "configuration":
        render_configuration_stage()
    elif current_stage == "generation":
        render_generation_stage()
    elif current_stage == "review":
        render_review_stage()
    elif current_stage == "finalization":
        render_finalization_stage()

def render_configuration_stage():
    """Render the protocol configuration stage"""
    
    st.markdown('<div class="workflow-step">', unsafe_allow_html=True)
    st.subheader("📋 Step 1: Protocol Configuration")
    st.markdown("Configure your clinical trial parameters. The AI will use this information along with historical data to generate an optimized protocol.")
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Use the protocol generation interface
    render_protocol_generation_interface()
    
    # Check if generation was initiated
    if st.session_state.get('generation_status') == "generating":
        st.session_state.workflow_stage = "generation"
        st.rerun()

def render_generation_stage():
    """Render the protocol generation stage"""
    
    st.markdown('<div class="workflow-step">', unsafe_allow_html=True)
    st.subheader("🤖 Step 2: AI Protocol Generation")
    st.markdown("The AI is analyzing historical successful trials and generating your optimized protocol.")
    st.markdown('</div>', unsafe_allow_html=True)
    
    if st.session_state.get('generation_status') == "generating":
        # Show generation progress
        render_generation_progress()
    
    elif st.session_state.get('generation_status') == "complete":
        # Show generated protocol
        render_generated_protocol_preview()
        
        # Check if review was started
        if st.session_state.get('review_status') == "starting":
            st.session_state.workflow_stage = "review"
            st.rerun()

def render_review_stage():
    """Render the expert review stage"""
    
    st.markdown('<div class="workflow-step">', unsafe_allow_html=True)
    st.subheader("👥 Step 3: Expert Agent Review")
    st.markdown("12 specialized AI agents are conducting comprehensive review to identify amendment risks and optimization opportunities.")
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Use the expert review interface
    render_expert_review_interface()
    
    # Check if review is complete
    if st.session_state.get('review_status') == "complete":
        st.session_state.workflow_stage = "finalization"
        st.rerun()

def render_finalization_stage():
    """Render the finalization stage"""
    
    st.markdown('<div class="workflow-step">', unsafe_allow_html=True)
    st.subheader("✅ Step 4: Protocol Finalization")
    st.markdown("Your protocol has been generated and reviewed. Here's the final summary and next steps.")
    st.markdown('</div>', unsafe_allow_html=True)
    
    if not st.session_state.get('review_results'):
        st.error("No review results available. Please restart the workflow.")
        return
    
    # Final Summary
    render_final_summary()
    
    # Next Steps
    render_next_steps()

def render_final_summary():
    """Render final protocol summary"""
    
    st.header("📊 Final Protocol Summary")
    
    protocol = st.session_state.get('generated_protocol', {})
    review_results = st.session_state.get('review_results', {})
    
    # Key Metrics Dashboard
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        consensus = review_results.get('overall_consensus', 0)
        st.metric("Expert Consensus", f"{consensus:.1%}",
                 delta="High confidence" if consensus > 0.8 else "Needs attention",
                 delta_color="normal" if consensus > 0.8 else "inverse")
    
    with col2:
        amendment_risk = review_results.get('amendment_risk_score', 0)
        industry_avg = 0.4
        st.metric("Amendment Risk", f"{amendment_risk:.1%}",
                 delta=f"-{(industry_avg-amendment_risk)*100:.0f}% vs industry",
                 delta_color="normal")
    
    with col3:
        potential_savings = review_results.get('cost_impact_estimate', {}).get('potential_prevention_savings', 0)
        st.metric("Cost Savings", f"${potential_savings:,.0f}",
                 help="Estimated savings from preventing amendments")
    
    with col4:
        quality_score = review_results.get('review_quality_score', 0)
        st.metric("Review Quality", f"{quality_score:.1%}",
                 help="Completeness and depth of expert review")
    
    # Success Banner
    if consensus > 0.8 and amendment_risk < 0.2:
        st.markdown("""
        <div class="success-banner">
            🎉 <strong>Excellent Protocol Quality!</strong> 
            High expert consensus with low amendment risk. Ready for implementation.
        </div>
        """, unsafe_allow_html=True)
    
    # Detailed Results
    st.subheader("📋 Protocol Details")
    
    tab1, tab2, tab3 = st.tabs(["📄 Protocol Summary", "⚠️ Risk Assessment", "💡 Key Recommendations"])
    
    with tab1:
        # Protocol overview
        st.write("**Study Title:**", protocol.get('title', 'Generated Protocol'))
        st.write("**Indication:**", protocol.get('indication', 'Not specified'))
        st.write("**Phase:**", protocol.get('phase', 'Not specified'))
        st.write("**Sample Size:**", f"{protocol.get('sample_size', 0):,} patients")
        st.write("**Estimated Duration:**", f"{protocol.get('duration_months', 0)} months")
        st.write("**Total Budget:**", f"${protocol.get('total_cost', 0):,.0f}")
    
    with tab2:
        # Risk assessment
        risks = review_results.get('amendment_risks', [])
        high_risks = [r for r in risks if r.get('severity') == 'high']
        
        if high_risks:
            st.warning(f"⚠️ {len(high_risks)} high-priority risks identified")
            for risk in high_risks:
                st.write(f"• **{risk.get('area', 'General')}:** {risk.get('description', 'Risk identified')}")
        else:
            st.success("✅ No high-priority amendment risks identified")
        
        total_risk_cost = sum(r.get('cost_impact', 0) for r in risks)
        st.write(f"**Total Risk Cost Impact:** ${total_risk_cost:,.0f}")
    
    with tab3:
        # Recommendations
        recommendations = review_results.get('recommendations', [])
        high_priority_recs = [r for r in recommendations if r.get('priority') == 'high']
        
        if high_priority_recs:
            st.write("**High Priority Actions:**")
            for rec in high_priority_recs:
                st.write(f"• **{rec.get('area', 'General')}:** {rec.get('recommendation', 'Action needed')}")
        
        total_savings = sum(r.get('estimated_savings', 0) for r in recommendations)
        st.write(f"**Total Potential Savings:** ${total_savings:,.0f}")

def render_next_steps():
    """Render next steps and actions"""
    
    st.header("🚀 Next Steps")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📤 Export Options")
        
        if st.button("📋 Export Protocol JSON", use_container_width=True):
            protocol_data = {
                "generated_protocol": st.session_state.get('generated_protocol'),
                "review_results": st.session_state.get('review_results'),
                "export_timestamp": datetime.now().isoformat()
            }
            
            import json
            protocol_json = json.dumps(protocol_data, indent=2, default=str)
            
            st.download_button(
                label="📥 Download Complete Protocol Package",
                data=protocol_json,
                file_name=f"protocol_package_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )
        
        if st.button("📑 Generate Comprehensive PDF Report", use_container_width=True):
            try:
                full_protocol = st.session_state.get('full_protocol')
                if not full_protocol:
                    st.error("Full protocol data not available for PDF generation")
                else:
                    from src.export.pdf_generator import ProtocolPDFGenerator
                    
                    with st.spinner("Generating comprehensive 60-80 page PDF protocol..."):
                        pdf_generator = ProtocolPDFGenerator()
                        pdf_bytes = pdf_generator.generate_comprehensive_protocol_pdf(full_protocol)
                        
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
        
        if st.button("📊 Export to ClinicalTrials.gov", use_container_width=True):
            st.info("Integration with ClinicalTrials.gov registry would be available here.")
    
    with col2:
        st.subheader("🔄 Workflow Options")
        
        if st.button("🔧 Revise Protocol", use_container_width=True):
            st.session_state.workflow_stage = "configuration"
            st.session_state.generation_status = "ready"
            st.session_state.review_status = "ready"
            st.info("Returning to configuration stage for protocol revision...")
            time.sleep(2)
            st.rerun()
        
        if st.button("📈 View Detailed Analytics", use_container_width=True):
            st.info("Detailed analytics dashboard would open here showing historical comparisons and benchmarks.")
        
        if st.button("🎯 Start Implementation Planning", use_container_width=True):
            st.info("Implementation planning module would guide you through site selection, regulatory submissions, and study startup.")
    
    # Additional Resources
    st.subheader("📚 Additional Resources")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📖 Regulatory Guidance", use_container_width=True):
            st.info("Links to relevant FDA/EMA guidance documents")
    
    with col2:
        if st.button("🏥 Site Network", use_container_width=True):
            st.info("Access to qualified clinical sites database")
    
    with col3:
        if st.button("📞 Expert Consultation", use_container_width=True):
            st.info("Schedule consultation with clinical development experts")

if __name__ == "__main__":
    main()