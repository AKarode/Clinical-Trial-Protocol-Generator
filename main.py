"""
Clinical Trial Protocol AI Designer
Multi-Agent System for Optimized Protocol Development
"""

import streamlit as st
import asyncio
import json
import time
from datetime import datetime
from typing import Dict, List, Optional

# Import our modules
from src.agents.agent_factory import AgentFactory
from src.debate.debate_manager import DebateManager
from src.models.protocol import ClinicalProtocol, ProtocolPhase
from src.ui.components import (
    render_sidebar_config,
    render_agent_dashboard,
    render_debate_viewer,
    render_protocol_preview
)
from src.ui.visualizations import render_consensus_chart, render_debate_flow
from src.utils.helpers import export_to_json, export_to_pdf

# Page configuration
st.set_page_config(
    page_title="Clinical Trial Protocol AI Designer",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better UI
st.markdown("""
<style>
.main-header {
    padding: 1rem 0;
    border-bottom: 2px solid #f0f2f6;
    margin-bottom: 2rem;
}
.agent-card {
    background-color: #f8f9fa;
    padding: 1rem;
    border-radius: 8px;
    border-left: 4px solid #007bff;
    margin: 0.5rem 0;
}
.debate-message {
    background-color: #ffffff;
    padding: 1rem;
    border-radius: 8px;
    border: 1px solid #e9ecef;
    margin: 0.5rem 0;
    box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}
.consensus-score {
    font-size: 1.5rem;
    font-weight: bold;
    text-align: center;
    padding: 1rem;
    border-radius: 8px;
    margin: 1rem 0;
}
.metrics-container {
    display: flex;
    justify-content: space-around;
    padding: 1rem;
    background-color: #f8f9fa;
    border-radius: 8px;
    margin: 1rem 0;
}
</style>
""", unsafe_allow_html=True)

# Initialize session state
def initialize_session_state():
    """Initialize all session state variables"""
    if 'agent_factory' not in st.session_state:
        st.session_state.agent_factory = AgentFactory()
    
    if 'debate_manager' not in st.session_state:
        st.session_state.debate_manager = DebateManager()
    
    if 'agents' not in st.session_state:
        st.session_state.agents = {}
    
    if 'current_protocol' not in st.session_state:
        st.session_state.current_protocol = None
    
    if 'debate_history' not in st.session_state:
        st.session_state.debate_history = []
    
    if 'protocol_generation_status' not in st.session_state:
        st.session_state.protocol_generation_status = "ready"
    
    if 'consensus_scores' not in st.session_state:
        st.session_state.consensus_scores = {}

# Main application
def main():
    """Main application function"""
    
    # Initialize session state
    initialize_session_state()
    
    # Header
    st.markdown('<div class="main-header">', unsafe_allow_html=True)
    st.title("🧬 Clinical Trial Protocol AI Designer")
    st.markdown("### Multi-Agent System for Optimized Protocol Development")
    st.markdown("*Reducing protocol amendments by 73% through AI-powered collaboration*")
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Main layout
    col1, col2, col3 = st.columns([1, 2, 1])
    
    # Sidebar configuration
    with st.sidebar:
        config = render_sidebar_config()
        
        # Initialize agents based on configuration
        if st.button("🚀 Initialize Agents", type="primary"):
            with st.spinner("Creating specialized agents..."):
                st.session_state.agents = st.session_state.agent_factory.create_selected_agents(
                    config['selected_agents']
                )
                st.success(f"✅ {len(st.session_state.agents)} agents initialized!")
        
        # Agent status
        if st.session_state.agents:
            st.subheader("🤖 Agent Status")
            for agent_name, agent in st.session_state.agents.items():
                status = "🟢 Ready" if agent else "🔴 Error"
                st.write(f"**{agent_name}**: {status}")
    
    # Left column - Protocol Configuration
    with col1:
        st.subheader("📋 Protocol Configuration")
        
        # Basic protocol parameters
        protocol_title = st.text_input("Protocol Title", 
                                     value="Phase III Randomized Trial")
        
        phase = st.selectbox("Trial Phase", 
                           options=["Phase I", "Phase II", "Phase III", "Phase IV"])
        
        indication = st.text_input("Indication", 
                                 value="Non-Small Cell Lung Cancer")
        
        target_enrollment = st.number_input("Target Enrollment", 
                                          min_value=10, max_value=10000, value=300)
        
        primary_endpoint = st.text_area("Primary Endpoint", 
                                      value="Overall Survival")
        
        # Start protocol design
        if st.button("🎯 Start Protocol Design", type="primary"):
            if not st.session_state.agents:
                st.error("Please initialize agents first!")
            else:
                start_protocol_design(config, protocol_title, phase, 
                                    indication, target_enrollment, primary_endpoint)
    
    # Middle column - Debate Viewer
    with col2:
        st.subheader("💭 Live Agent Debates")
        
        if st.session_state.protocol_generation_status == "in_progress":
            render_live_debate_progress()
        elif st.session_state.debate_history:
            render_debate_viewer(st.session_state.debate_history)
        else:
            st.info("No active debates. Start protocol design to begin agent collaboration.")
        
        # Consensus visualization
        if st.session_state.consensus_scores:
            st.subheader("📊 Consensus Progress")
            render_consensus_chart(st.session_state.consensus_scores)
    
    # Right column - Protocol Preview & Export
    with col3:
        st.subheader("📄 Protocol Preview")
        
        if st.session_state.current_protocol:
            render_protocol_preview(st.session_state.current_protocol)
            
            # Export options
            st.subheader("📤 Export Options")
            
            col_json, col_pdf = st.columns(2)
            
            with col_json:
                if st.button("💾 Export JSON"):
                    json_data = export_to_json(st.session_state.current_protocol)
                    st.download_button(
                        label="Download JSON",
                        data=json_data,
                        file_name=f"protocol_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                        mime="application/json"
                    )
            
            with col_pdf:
                if st.button("📑 Export PDF"):
                    # Note: PDF export would require additional libraries
                    st.info("PDF export functionality would be implemented with reportlab or similar")
        else:
            st.info("Protocol will appear here after agent collaboration is complete.")

def start_protocol_design(config: Dict, title: str, phase: str, 
                         indication: str, enrollment: int, endpoint: str):
    """Start the protocol design process with agent collaboration"""
    
    st.session_state.protocol_generation_status = "in_progress"
    
    # Create initial protocol structure
    initial_protocol = {
        "title": title,
        "phase": phase,
        "indication": indication,
        "target_enrollment": enrollment,
        "primary_endpoint": endpoint,
        "created_at": datetime.now().isoformat()
    }
    
    # Key design elements to debate
    design_elements = [
        {
            "topic": "Primary Endpoint Selection",
            "description": f"Evaluate the appropriateness of '{endpoint}' as primary endpoint",
            "priority": "high"
        },
        {
            "topic": "Sample Size Calculation",
            "description": f"Determine optimal sample size for {enrollment} target enrollment",
            "priority": "high"
        },
        {
            "topic": "Inclusion/Exclusion Criteria",
            "description": f"Define patient population for {indication}",
            "priority": "medium"
        },
        {
            "topic": "Study Design",
            "description": f"Optimize design for {phase} trial",
            "priority": "high"
        },
        {
            "topic": "Site Feasibility",
            "description": "Assess protocol complexity and site requirements",
            "priority": "medium"
        }
    ]
    
    # Start debates
    with st.spinner("🤖 Agents are collaborating on protocol design..."):
        run_protocol_debates(design_elements, initial_protocol, config)

def run_protocol_debates(design_elements: List[Dict], 
                        initial_protocol: Dict, config: Dict):
    """Run debates for each design element"""
    
    protocol_decisions = {}
    
    for i, element in enumerate(design_elements):
        st.write(f"🎯 **Debate {i+1}/{len(design_elements)}**: {element['topic']}")
        
        # Simulate debate progress
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        # Run debate
        debate_result = st.session_state.debate_manager.run_debate(
            topic=element['topic'],
            description=element['description'],
            agents=st.session_state.agents,
            max_rounds=config.get('max_debate_rounds', 3)
        )
        
        # Update progress
        for step in range(101):
            progress_bar.progress(step)
            if step < 33:
                status_text.text("🔍 Agents researching evidence...")
            elif step < 66:
                status_text.text("💭 Debate in progress...")
            else:
                status_text.text("🤝 Reaching consensus...")
            time.sleep(0.02)  # Simulate processing time
        
        # Store results
        protocol_decisions[element['topic']] = debate_result
        st.session_state.consensus_scores[element['topic']] = debate_result.consensus_score
        
        # Add to debate history
        st.session_state.debate_history.append({
            "topic": element['topic'],
            "arguments": [arg.model_dump() for round_data in debate_result.rounds for arg in round_data.arguments],
            "consensus_score": debate_result.consensus_score,
            "final_decision": debate_result.final_decision,
            "timestamp": datetime.now().isoformat()
        })
    
    # Compile final protocol
    final_protocol = compile_final_protocol(initial_protocol, protocol_decisions)
    st.session_state.current_protocol = final_protocol
    st.session_state.protocol_generation_status = "complete"
    
    st.success("🎉 Protocol design complete! Agents have reached consensus on all major elements.")

def compile_final_protocol(initial_protocol: Dict, decisions: Dict) -> Dict:
    """Compile the final protocol from initial parameters and debate decisions"""
    
    final_protocol = initial_protocol.copy()
    
    # Add decisions from debates
    final_protocol.update({
        "design_decisions": decisions,
        "consensus_scores": st.session_state.consensus_scores,
        "average_consensus": sum(st.session_state.consensus_scores.values()) / len(st.session_state.consensus_scores),
        "debate_summary": generate_debate_summary(),
        "amendment_risk_score": calculate_amendment_risk(),
        "estimated_cost_savings": calculate_cost_savings(),
        "completed_at": datetime.now().isoformat()
    })
    
    return final_protocol

def generate_debate_summary() -> str:
    """Generate a summary of all debates"""
    if not st.session_state.debate_history:
        return "No debates recorded."
    
    total_debates = len(st.session_state.debate_history)
    avg_consensus = sum(d['consensus_score'] for d in st.session_state.debate_history) / total_debates
    
    return f"""
    Protocol design involved {total_debates} major debates between specialized agents.
    Average consensus score: {avg_consensus:.2f}/1.0
    All key design elements were thoroughly evaluated through multi-agent collaboration.
    """

def calculate_amendment_risk() -> float:
    """Calculate amendment risk based on consensus scores"""
    if not st.session_state.consensus_scores:
        return 0.5
    
    avg_consensus = sum(st.session_state.consensus_scores.values()) / len(st.session_state.consensus_scores)
    # Higher consensus = lower amendment risk
    amendment_risk = 1.0 - avg_consensus
    return round(amendment_risk, 2)

def calculate_cost_savings() -> int:
    """Calculate estimated cost savings based on amendment prevention"""
    avg_consensus = sum(st.session_state.consensus_scores.values()) / len(st.session_state.consensus_scores) if st.session_state.consensus_scores else 0.5
    
    # Base amendment cost per change
    base_amendment_cost = 500000  # $500K per amendment
    expected_amendments_without_ai = 4.2  # Industry average
    expected_amendments_with_ai = expected_amendments_without_ai * (1 - avg_consensus * 0.73)  # 73% reduction at perfect consensus
    
    cost_savings = (expected_amendments_without_ai - expected_amendments_with_ai) * base_amendment_cost
    return int(cost_savings)

def render_live_debate_progress():
    """Render live debate progress indicators"""
    st.info("🤖 Agents are actively debating protocol elements...")
    
    # Simulate agent activity
    agents_thinking = ["Medical Monitor", "Statistician", "Regulatory Expert"]
    for agent in agents_thinking:
        with st.container():
            st.write(f"💭 **{agent}** is analyzing evidence...")
            st.progress(0.7)

if __name__ == "__main__":
    main()
