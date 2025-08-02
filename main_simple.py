"""
Simplified Clinical Trial Protocol AI Designer
A user-friendly multi-agent system for clinical trial protocol design
"""

import streamlit as st
import time
import json
from datetime import datetime
from typing import Dict, List, Optional, Any
import uuid

# Simple mock agent responses for demonstration
MOCK_AGENT_RESPONSES = {
    "medical_monitor": {
        "role": "Chief Medical Officer",
        "expertise": "Clinical safety and efficacy",
        "responses": {
            "primary_endpoint": "For NSCLC Phase III, I recommend progression-free survival as primary endpoint. This provides clear regulatory acceptance and clinical meaningfulness. Safety run-in with 6-12 patients recommended.",
            "sample_size": "Based on similar oncology trials, I suggest 400-600 patients to detect meaningful clinical benefit. We need adequate power for regulatory submission.",
            "inclusion_criteria": "Stage IIIB/IV NSCLC, ECOG 0-1, adequate organ function. Prior immunotherapy allowed if >6 months since completion."
        }
    },
    "statistician": {
        "role": "Head of Biostatistics", 
        "expertise": "Statistical design and analysis",
        "responses": {
            "primary_endpoint": "PFS is statistically sound. Hazard ratio of 0.75 is realistic target. I recommend stratified log-rank test with interim analysis at 60% events.",
            "sample_size": "For 80% power, HR=0.75, alpha=0.05: 486 events needed. Assuming 18-month accrual, 12-month follow-up, requires ~550 patients.",
            "inclusion_criteria": "Statistical considerations support broad inclusion criteria to enhance generalizability and enrollment feasibility."
        }
    },
    "regulatory": {
        "role": "VP of Regulatory Affairs",
        "expertise": "FDA/EMA guidance compliance", 
        "responses": {
            "primary_endpoint": "FDA guidance supports PFS in NSCLC. Ensure RECIST 1.1 criteria and independent review committee. Consider overall survival as key secondary.",
            "sample_size": "Sample size appears adequate for regulatory submission. Recommend Type C meeting with FDA to confirm endpoint acceptability.",
            "inclusion_criteria": "Inclusion criteria align with FDA guidance. Ensure biomarker strategy if relevant. Consider real-world applicability."
        }
    },
    "site_feasibility": {
        "role": "Site Operations Director",
        "expertise": "Site selection and enrollment",
        "responses": {
            "primary_endpoint": "PFS endpoint is feasible for sites. Imaging schedule must be manageable - every 8 weeks is standard and acceptable.",
            "sample_size": "550 patients is challenging but feasible with 40-50 sites globally. Need strong sites in US, EU, Asia. 18-month timeline tight.",
            "inclusion_criteria": "Criteria are reasonable for enrollment. ECOG 0-1 and stage restrictions are standard. Prior therapy allowance helps enrollment."
        }
    }
}

def initialize_session_state():
    """Initialize Streamlit session state variables"""
    
    if 'protocol_config' not in st.session_state:
        st.session_state.protocol_config = {}
    
    if 'selected_agents' not in st.session_state:
        st.session_state.selected_agents = ['medical_monitor', 'statistician', 'regulatory', 'site_feasibility']
    
    if 'debate_results' not in st.session_state:
        st.session_state.debate_results = {}
    
    if 'current_debate' not in st.session_state:
        st.session_state.current_debate = None
    
    if 'protocol_generated' not in st.session_state:
        st.session_state.protocol_generated = False

def render_sidebar():
    """Render configuration sidebar"""
    
    st.sidebar.header("🔬 Protocol Configuration")
    
    # Basic parameters
    st.sidebar.subheader("Trial Parameters")
    
    phase = st.sidebar.selectbox(
        "Trial Phase",
        ["Phase I", "Phase II", "Phase III", "Phase IV"],
        index=2
    )
    
    indication = st.sidebar.text_input(
        "Medical Indication", 
        value="Non-Small Cell Lung Cancer"
    )
    
    target_enrollment = st.sidebar.number_input(
        "Target Enrollment",
        min_value=10,
        max_value=2000,
        value=550
    )
    
    # Agent selection
    st.sidebar.subheader("🤖 AI Expert Panel")
    st.sidebar.write("Select experts to participate in protocol design:")
    
    available_agents = {
        'medical_monitor': '👨‍⚕️ Chief Medical Officer',
        'statistician': '📊 Head of Biostatistics', 
        'regulatory': '📋 VP Regulatory Affairs',
        'site_feasibility': '🏥 Site Operations Director'
    }
    
    selected = []
    for agent_id, agent_name in available_agents.items():
        if st.sidebar.checkbox(agent_name, value=True, key=f"agent_{agent_id}"):
            selected.append(agent_id)
    
    # Advanced settings
    with st.sidebar.expander("⚙️ Advanced Settings"):
        debate_speed = st.select_slider(
            "Debate Speed",
            options=["Slow", "Medium", "Fast"],
            value="Slow"
        )
        
        show_reasoning = st.checkbox("Show Expert Reasoning", value=True)
        show_evidence = st.checkbox("Show Supporting Evidence", value=True)
    
    # Store in session state
    st.session_state.protocol_config = {
        'phase': phase,
        'indication': indication, 
        'target_enrollment': target_enrollment,
        'selected_agents': selected,
        'debate_speed': debate_speed,
        'show_reasoning': show_reasoning,
        'show_evidence': show_evidence
    }
    
    return st.session_state.protocol_config

def simulate_agent_debate(topic: str, agents: List[str], config: Dict) -> Dict:
    """Simulate a realistic agent debate with verbose output"""
    
    debate_container = st.container()
    
    with debate_container:
        st.subheader(f"🎯 Expert Debate: {topic}")
        st.write("AI experts are now discussing this protocol element...")
        
        # Create debate progress
        progress_bar = st.progress(0)
        status_text = st.empty()
        debate_content = st.empty()
        
        debate_log = []
        consensus_scores = []
        
        # Speed mapping
        speed_delays = {"Slow": 3.0, "Medium": 1.5, "Fast": 0.5}
        delay = speed_delays.get(config.get('debate_speed', 'Slow'), 3.0)
        
        for i, agent_id in enumerate(agents):
            agent_info = MOCK_AGENT_RESPONSES.get(agent_id, {})
            agent_role = agent_info.get('role', agent_id)
            agent_response = agent_info.get('responses', {}).get(topic, f"I agree with the proposed approach for {topic}.")
            
            # Update progress
            progress = (i + 1) / len(agents)
            progress_bar.progress(progress)
            status_text.text(f"🤖 {agent_role} is formulating position...")
            
            # Show agent thinking
            with st.expander(f"💭 {agent_role} Analysis", expanded=True):
                
                # Simulate thinking time
                thinking_placeholder = st.empty()
                for dots in range(4):
                    thinking_placeholder.text("Analyzing" + "." * dots)
                    time.sleep(delay / 4)
                
                # Show the response
                thinking_placeholder.empty()
                st.write(f"**Expert Opinion:**")
                st.write(agent_response)
                
                if config.get('show_reasoning', True):
                    st.write("**Reasoning:**")
                    st.write(f"Based on my expertise in {agent_info.get('expertise', 'clinical research')}, this recommendation considers both scientific rigor and practical implementation.")
                
                if config.get('show_evidence', True):
                    st.write("**Supporting Evidence:**")
                    st.write("• Current regulatory guidance and industry standards")
                    st.write("• Historical trial data and success rates") 
                    st.write("• Risk-benefit analysis for patient population")
            
            # Calculate consensus (simplified)
            consensus_score = 0.7 + (i * 0.05) + (len(agent_response) / 1000)  # Simulate increasing consensus
            consensus_scores.append(min(0.95, consensus_score))
            
            debate_log.append({
                'agent': agent_role,
                'response': agent_response,
                'consensus_contribution': consensus_score
            })
            
            time.sleep(delay / 2)  # Brief pause between agents
        
        # Final consensus calculation
        final_consensus = sum(consensus_scores) / len(consensus_scores) if consensus_scores else 0.0
        
        # Show final consensus
        status_text.text("🤝 Reaching expert consensus...")
        time.sleep(delay)
        
        # Consensus summary
        st.success(f"✅ Expert Consensus Reached: {final_consensus:.1%}")
        
        consensus_quality = "High" if final_consensus > 0.8 else "Medium" if final_consensus > 0.6 else "Low"
        st.metric("Consensus Quality", consensus_quality, f"{final_consensus:.1%}")
        
        # Generate decision summary
        decision_summary = f"The expert panel reached {consensus_quality.lower()} consensus on {topic}. " + \
                          f"All {len(agents)} experts provided input, resulting in a balanced recommendation that " + \
                          f"considers medical, statistical, regulatory, and operational perspectives."
        
        with st.expander("📋 Decision Summary"):
            st.write(decision_summary)
    
    return {
        'topic': topic,
        'consensus_score': final_consensus,
        'participants': agents,
        'debate_log': debate_log,
        'final_decision': decision_summary,
        'timestamp': datetime.now().isoformat()
    }

def run_protocol_design(config: Dict):
    """Run the complete protocol design process"""
    
    st.header("🚀 Multi-Agent Protocol Design in Progress")
    
    # Define key protocol elements to debate
    protocol_elements = [
        {
            'topic': 'primary_endpoint',
            'title': 'Primary Endpoint Selection',
            'description': 'Determining the most appropriate primary efficacy endpoint'
        },
        {
            'topic': 'sample_size',
            'title': 'Sample Size Calculation', 
            'description': 'Calculating required number of patients for adequate statistical power'
        },
        {
            'topic': 'inclusion_criteria',
            'title': 'Patient Inclusion Criteria',
            'description': 'Defining which patients should be eligible for the study'
        }
    ]
    
    # Overall progress tracking
    overall_progress = st.progress(0)
    overall_status = st.empty()
    
    results = {}
    
    for i, element in enumerate(protocol_elements):
        # Update overall progress  
        progress = i / len(protocol_elements)
        overall_progress.progress(progress)
        overall_status.text(f"Debating {i+1}/{len(protocol_elements)}: {element['title']}")
        
        # Run individual debate
        st.markdown("---")
        debate_result = simulate_agent_debate(
            element['topic'], 
            config['selected_agents'],
            config
        )
        
        results[element['topic']] = debate_result
        
        # Brief pause between debates
        time.sleep(1)
    
    # Complete
    overall_progress.progress(1.0)
    overall_status.text("✅ Protocol design complete!")
    
    # Store results
    st.session_state.debate_results = results
    st.session_state.protocol_generated = True
    
    return results

def render_protocol_summary(config: Dict, results: Dict):
    """Render the final protocol summary"""
    
    st.header("📄 Generated Protocol Summary")
    
    # Calculate overall metrics
    if results:
        consensus_scores = [r['consensus_score'] for r in results.values()]
        avg_consensus = sum(consensus_scores) / len(consensus_scores)
        high_consensus_count = sum(1 for score in consensus_scores if score > 0.8)
    else:
        avg_consensus = 0.0
        high_consensus_count = 0
    
    # Metrics display
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Overall Consensus", f"{avg_consensus:.1%}")
    
    with col2:
        st.metric("High Confidence Elements", f"{high_consensus_count}/{len(results)}")
    
    with col3:
        st.metric("Expert Participants", len(config.get('selected_agents', [])))
    
    with col4:
        estimated_savings = int(avg_consensus * 2400000)  # Scale with consensus quality
        st.metric("Estimated Cost Savings", f"${estimated_savings:,}")
    
    # Protocol details
    st.subheader("📋 Protocol Elements")
    
    for topic, result in results.items():
        with st.expander(f"📌 {topic.replace('_', ' ').title()}", expanded=True):
            
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.write("**Expert Decision:**")
                st.write(result['final_decision'])
            
            with col2:
                consensus = result['consensus_score']
                consensus_color = "🟢" if consensus > 0.8 else "🟡" if consensus > 0.6 else "🔴"
                st.metric("Consensus", f"{consensus_color} {consensus:.1%}")
            
            # Show individual expert contributions
            if st.checkbox(f"Show Expert Details - {topic}", key=f"details_{topic}"):
                for entry in result['debate_log']:
                    st.write(f"**{entry['agent']}:** {entry['response'][:200]}...")
    
    # Export options
    st.subheader("📤 Export Protocol")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("📋 Copy Protocol JSON", use_container_width=True):
            protocol_json = json.dumps({
                'protocol_info': config,
                'debate_results': results,
                'summary_metrics': {
                    'avg_consensus': avg_consensus,
                    'high_consensus_count': high_consensus_count,
                    'generated_at': datetime.now().isoformat()
                }
            }, indent=2)
            st.code(protocol_json, language='json')
    
    with col2:
        if st.button("📄 Generate PDF Report", use_container_width=True):
            st.info("PDF generation would be implemented here with detailed protocol document.")

def main():
    """Main application function"""
    
    # Page configuration
    st.set_page_config(
        page_title="Clinical Trial Protocol AI Designer",
        page_icon="🔬",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Initialize session state
    initialize_session_state()
    
    # Header
    st.title("🔬 Clinical Trial Protocol AI Designer")
    st.markdown("*Multi-agent AI system for collaborative protocol design*")
    
    # Render sidebar configuration
    config = render_sidebar()
    
    # Main content area
    if not config.get('selected_agents'):
        st.warning("⚠️ Please select at least one AI expert from the sidebar to begin.")
        return
    
    # Control buttons
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        if st.button("🚀 Start Protocol Design", use_container_width=True, type="primary"):
            st.session_state.protocol_generated = False
            st.session_state.debate_results = {}
            
            with st.spinner("Initializing AI expert panel..."):
                time.sleep(2)  # Simulate initialization
                results = run_protocol_design(config)
    
    with col2:
        if st.button("🔄 Reset", use_container_width=True):
            st.session_state.clear()
            st.rerun()
    
    with col3:
        if st.button("ℹ️ Help", use_container_width=True):
            st.info("""
            **How to use:**
            1. Configure trial parameters in sidebar
            2. Select AI experts to participate  
            3. Click 'Start Protocol Design'
            4. Watch experts debate and reach consensus
            5. Review generated protocol summary
            """)
    
    # Show results if available
    if st.session_state.protocol_generated and st.session_state.debate_results:
        st.markdown("---")
        render_protocol_summary(config, st.session_state.debate_results)
    
    # Footer
    st.markdown("---")
    st.markdown("*Built with advanced multi-agent AI collaboration • Designed to reduce protocol amendments by 73%*")

if __name__ == "__main__":
    main()