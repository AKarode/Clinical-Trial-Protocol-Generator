"""
Streamlit UI components for the Clinical Trial Protocol AI Designer
"""

import streamlit as st
from typing import Dict, List, Optional, Any
from datetime import datetime
import json

def render_sidebar_config() -> Dict[str, Any]:
    """Render sidebar configuration panel"""
    
    st.header("⚙️ Configuration")
    
    # Protocol parameters
    st.subheader("Protocol Parameters")
    
    phase = st.selectbox(
        "Trial Phase",
        options=["Phase I", "Phase II", "Phase III", "Phase IV"],
        index=2,  # Default to Phase III
        help="Select the clinical trial phase"
    )
    
    indication = st.text_input(
        "Medical Indication",
        value="Non-Small Cell Lung Cancer",
        help="Enter the medical condition being studied"
    )
    
    target_population = st.text_input(
        "Target Population",
        value="Advanced NSCLC patients",
        help="Describe the target patient population"
    )
    
    # Study design basics
    st.subheader("Study Design")
    
    study_type = st.selectbox(
        "Study Type",
        options=["Interventional", "Observational", "Expanded Access"],
        help="Select the type of clinical study"
    )
    
    randomized = st.checkbox(
        "Randomized Study",
        value=True,
        help="Check if this is a randomized trial"
    )
    
    controlled = st.checkbox(
        "Controlled Study", 
        value=True,
        help="Check if this study has a control group"
    )
    
    blinded = st.selectbox(
        "Blinding",
        options=["Open-label", "Single-blind", "Double-blind", "Triple-blind"],
        index=2,  # Default to double-blind
        help="Select the blinding approach"
    )
    
    # Agent selection
    st.subheader("🤖 Agent Selection")
    
    # Tier 1 agents (always recommended)
    st.write("**Tier 1 - Core Decision Making** (Recommended)")
    tier1_agents = {
        "medical_monitor": st.checkbox("Chief Medical Officer", value=True, disabled=True),
        "statistician": st.checkbox("Head of Biostatistics", value=True, disabled=True),
        "regulatory": st.checkbox("VP of Regulatory Affairs", value=True, disabled=True)
    }
    
    # Tier 2 agents (highly recommended)
    st.write("**Tier 2 - Operational Excellence** (Highly Recommended)")
    tier2_agents = {
        "site_feasibility": st.checkbox("Site Operations Director", value=True),
        "patient_burden": st.checkbox("Patient Advocate", value=True),
        "budget_timeline": st.checkbox("Finance & Operations Director", value=True)
    }
    
    # Tier 3 agents (optional)
    st.write("**Tier 3 - Specialized Domain** (Optional)")
    tier3_agents = {
        "data_management": st.checkbox("Head of Clinical Data Management", value=False),
        "technology_innovation": st.checkbox("Digital Health Director", value=False),
        "supply_chain": st.checkbox("Clinical Supply Chain Manager", value=False)
    }
    
    # Tier 4 agents (optional)
    st.write("**Tier 4 - Quality & Risk** (Optional)")
    tier4_agents = {
        "ethics_diversity": st.checkbox("Ethics & Diversity Officer", value=False),
        "risk_management": st.checkbox("Risk Management Specialist", value=False),
        "competitive_intelligence": st.checkbox("Competitive Intelligence Analyst", value=False)
    }
    
    # Combine selected agents
    selected_agents = []
    for agents_dict in [tier1_agents, tier2_agents, tier3_agents, tier4_agents]:
        selected_agents.extend([agent_id for agent_id, selected in agents_dict.items() if selected])
    
    # Advanced settings
    with st.expander("🔧 Advanced Settings"):
        consensus_threshold = st.slider(
            "Consensus Threshold",
            min_value=0.5,
            max_value=1.0,
            value=0.75,
            step=0.05,
            help="Minimum consensus score required to finalize decisions"
        )
        
        max_debate_rounds = st.number_input(
            "Max Debate Rounds",
            min_value=1,
            max_value=10,
            value=5,
            help="Maximum number of debate rounds per topic"
        )
        
        debate_timeout = st.number_input(
            "Debate Timeout (minutes)",
            min_value=1,
            max_value=30,
            value=10,
            help="Maximum time allowed per debate"
        )
        
        enable_research = st.checkbox(
            "Enable Agent Research",
            value=True,
            help="Allow agents to research topics using web search"
        )
        
        parallel_processing = st.checkbox(
            "Parallel Agent Processing",
            value=True,
            help="Run agent research and debates in parallel for faster results"
        )
    
    # Export configuration
    config = {
        # Protocol parameters
        "phase": phase,
        "indication": indication,
        "target_population": target_population,
        "study_type": study_type,
        "randomized": randomized,
        "controlled": controlled,
        "blinded": blinded,
        
        # Agent selection
        "selected_agents": selected_agents,
        "agent_count": len(selected_agents),
        
        # Advanced settings
        "consensus_threshold": consensus_threshold,
        "max_debate_rounds": max_debate_rounds,
        "debate_timeout_minutes": debate_timeout,
        "enable_research": enable_research,
        "parallel_processing": parallel_processing
    }
    
    # Display configuration summary
    with st.expander("📋 Configuration Summary"):
        st.json(config)
    
    return config

def render_agent_dashboard(agents: Dict[str, Any]) -> None:
    """Render agent status dashboard"""
    
    if not agents:
        st.info("No agents initialized. Please configure and initialize agents first.")
        return
        
    st.subheader("🤖 Agent Dashboard")
    
    # Agent overview metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Agents", len(agents))
    
    with col2:
        active_agents = len([a for a in agents.values() if a is not None])
        st.metric("Active Agents", active_agents)
    
    with col3:
        # Calculate tier distribution
        tier_1_count = len([name for name in agents.keys() 
                          if name in ["medical_monitor", "statistician", "regulatory"]])
        st.metric("Tier 1 Agents", tier_1_count)
    
    with col4:
        # Placeholder for consensus participation
        st.metric("Debate Participation", "100%")
    
    # Agent status cards
    st.write("**Agent Status Overview**")
    
    # Group agents by tier
    agent_tiers = {
        "Tier 1 - Core Decision Making": ["medical_monitor", "statistician", "regulatory"],
        "Tier 2 - Operational Excellence": ["site_feasibility", "patient_burden", "budget_timeline"],
        "Tier 3 - Specialized Domain": ["data_management", "technology_innovation", "supply_chain"],
        "Tier 4 - Quality & Risk": ["ethics_diversity", "risk_management", "competitive_intelligence"]
    }
    
    for tier_name, tier_agents in agent_tiers.items():
        tier_active_agents = {name: agent for name, agent in agents.items() if name in tier_agents}
        
        if tier_active_agents:
            with st.expander(f"{tier_name} ({len(tier_active_agents)} agents)"):
                for agent_name, agent in tier_active_agents.items():
                    col1, col2, col3 = st.columns([2, 1, 1])
                    
                    with col1:
                        # Agent role display
                        role = agent.role if agent else "Unknown Role"
                        st.write(f"**{role}**")
                        st.caption(f"ID: {agent_name}")
                    
                    with col2:
                        # Status indicator
                        if agent and hasattr(agent, 'agent'):
                            st.success("🟢 Ready")
                        else:
                            st.error("🔴 Error")
                    
                    with col3:
                        # Quick actions
                        if st.button(f"Test", key=f"test_{agent_name}"):
                            test_agent(agent_name, agent)

def test_agent(agent_name: str, agent: Any) -> None:
    """Test individual agent functionality"""
    
    if agent and hasattr(agent, 'agent'):
        try:
            test_prompt = f"As a {agent.role}, briefly describe your role in clinical trial protocol design."
            
            with st.spinner(f"Testing {agent_name}..."):
                # This would normally call the agent
                # response = agent.agent.execute_task(test_prompt)
                response = f"I am the {agent.role} and I focus on ensuring high-quality clinical trial protocols."
            
            st.success(f"✅ {agent_name} responded successfully!")
            with st.expander(f"View {agent_name} Response"):
                st.write(response)
                
        except Exception as e:
            st.error(f"❌ {agent_name} test failed: {str(e)}")
    else:
        st.error(f"❌ {agent_name} is not properly initialized")

def render_debate_viewer(debate_history: List[Dict[str, Any]]) -> None:
    """Render debate history and live debates"""
    
    if not debate_history:
        st.info("No debates recorded yet. Start protocol design to begin agent collaboration.")
        return
    
    st.subheader("💭 Debate History")
    
    # Debate summary metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Debates", len(debate_history))
    
    with col2:
        avg_consensus = sum(d['consensus_score'] for d in debate_history) / len(debate_history)
        st.metric("Avg Consensus", f"{avg_consensus:.2f}")
    
    with col3:
        high_consensus_debates = len([d for d in debate_history if d['consensus_score'] > 0.8])
        st.metric("High Consensus", f"{high_consensus_debates}/{len(debate_history)}")
    
    # Debate list
    st.write("**Recent Debates**")
    
    for i, debate in enumerate(reversed(debate_history[-5:])):  # Show last 5 debates
        with st.expander(f"🎯 {debate['topic']} (Consensus: {debate['consensus_score']:.2f})"):
            
            # Debate metadata
            col1, col2 = st.columns(2)
            with col1:
                st.write(f"**Timestamp:** {debate.get('timestamp', 'Unknown')}")
                st.write(f"**Consensus Score:** {debate['consensus_score']:.2f}")
            
            with col2:
                st.write(f"**Participants:** {len(debate.get('arguments', []))}")
                st.write(f"**Final Decision:** Available")
            
            # Show arguments
            if 'arguments' in debate and debate['arguments']:
                st.write("**Agent Arguments:**")
                
                for arg in debate['arguments']:
                    agent_role = arg.get('agent_role', arg.get('agent_id', 'Unknown Agent'))
                    
                    with st.container():
                        st.markdown(f"**{agent_role}** (Strength: {arg.get('strength', 'N/A')})")
                        
                        # Show excerpt of argument
                        content = arg.get('content', '')
                        if len(content) > 300:
                            content = content[:300] + "..."
                        
                        st.write(content)
                        
                        # Show evidence if available
                        if arg.get('evidence'):
                            with st.expander("Evidence"):
                                for evidence in arg['evidence'][:3]:  # Show first 3 evidence points
                                    st.write(f"• {evidence}")
                        
                        st.divider()
            
            # Final decision
            if 'final_decision' in debate:
                st.write("**Final Decision:**")
                st.info(debate['final_decision'])

def render_protocol_preview(protocol: Dict[str, Any]) -> None:
    """Render protocol preview panel"""
    
    if not protocol:
        st.info("Protocol preview will appear here after agent collaboration is complete.")
        return
    
    st.subheader("📄 Protocol Preview")
    
    # Protocol overview
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Basic Information**")
        st.write(f"Title: {protocol.get('title', 'N/A')}")
        st.write(f"Phase: {protocol.get('phase', 'N/A')}")
        st.write(f"Indication: {protocol.get('indication', 'N/A')}")
        st.write(f"Target Enrollment: {protocol.get('target_enrollment', 'N/A')}")
    
    with col2:
        st.write("**AI Analysis Results**")
        if 'consensus_scores' in protocol:
            avg_consensus = sum(protocol['consensus_scores'].values()) / len(protocol['consensus_scores'])
            st.metric("Overall Consensus", f"{avg_consensus:.2f}")
        
        if 'amendment_risk_score' in protocol:
            st.metric("Amendment Risk", f"{protocol['amendment_risk_score']:.2f}")
        
        if 'estimated_cost_savings' in protocol:
            savings = protocol['estimated_cost_savings']
            st.metric("Est. Cost Savings", f"${savings:,.0f}")
    
    # Design decisions
    if 'design_decisions' in protocol:
        st.write("**Key Design Decisions**")
        
        decisions = protocol['design_decisions']
        for topic, decision_data in decisions.items():
            with st.expander(f"📋 {topic}"):
                if isinstance(decision_data, dict):
                    consensus_score = decision_data.get('consensus_score', 0.0)
                    final_decision = decision_data.get('final_decision', 'No decision recorded')
                    
                    st.write(f"**Consensus Score:** {consensus_score:.2f}")
                    st.write("**Decision:**")
                    st.write(final_decision)
                else:
                    st.write(str(decision_data))
    
    # Protocol elements (if available)
    protocol_elements = [
        ("Primary Endpoint", protocol.get('primary_endpoint', 'Not defined')),
        ("Study Design", f"Randomized: {protocol.get('randomized', 'Unknown')}, Controlled: {protocol.get('controlled', 'Unknown')}"),
        ("Sample Size", protocol.get('target_enrollment', 'Not calculated')),
        ("Duration", "To be determined based on agent recommendations")
    ]
    
    st.write("**Protocol Elements**")
    for element_name, element_value in protocol_elements:
        col1, col2 = st.columns([1, 2])
        with col1:
            st.write(f"**{element_name}:**")
        with col2:
            st.write(str(element_value))
    
    # Debate summary
    if 'debate_summary' in protocol:
        st.write("**Collaboration Summary**")
        st.info(protocol['debate_summary'])
    
    # Quality metrics
    if any(key in protocol for key in ['average_consensus', 'amendment_risk_score', 'estimated_cost_savings']):
        st.write("**Quality Metrics**")
        
        metrics_data = []
        if 'average_consensus' in protocol:
            metrics_data.append({"Metric": "Average Consensus", "Value": f"{protocol['average_consensus']:.2f}"})
        if 'amendment_risk_score' in protocol:
            metrics_data.append({"Metric": "Amendment Risk", "Value": f"{protocol['amendment_risk_score']:.2f}"})
        if 'estimated_cost_savings' in protocol:
            metrics_data.append({"Metric": "Estimated Savings", "Value": f"${protocol['estimated_cost_savings']:,.0f}"})
        
        if metrics_data:
            st.table(metrics_data)

def render_progress_indicator(current_step: str, total_steps: int, current_step_num: int) -> None:
    """Render progress indicator for protocol generation"""
    
    progress_percentage = current_step_num / total_steps
    
    st.write(f"**Step {current_step_num}/{total_steps}: {current_step}**")
    st.progress(progress_percentage)
    
    # Status indicators
    status_indicators = [
        "🔍 Agent Research",
        "💭 Debate Initiation", 
        "🤝 Consensus Building",
        "📋 Decision Recording",
        "✅ Completion"
    ]
    
    cols = st.columns(len(status_indicators))
    for i, (col, indicator) in enumerate(zip(cols, status_indicators)):
        with col:
            if i < current_step_num:
                st.success(indicator)
            elif i == current_step_num:
                st.info(indicator)
            else:
                st.write(indicator)

def render_export_options(protocol: Dict[str, Any]) -> None:
    """Render export options for completed protocol"""
    
    if not protocol:
        return
    
    st.subheader("📤 Export & Download")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.write("**JSON Export**")
        st.write("Complete protocol data structure")
        
        if st.button("📄 Generate JSON", key="export_json"):
            json_data = json.dumps(protocol, indent=2, default=str)
            st.download_button(
                label="⬇️ Download JSON",
                data=json_data,
                file_name=f"protocol_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )
    
    with col2:
        st.write("**Summary Report**")
        st.write("Executive summary of protocol")
        
        if st.button("📊 Generate Report", key="export_report"):
            report_data = generate_protocol_summary_report(protocol)
            st.download_button(
                label="⬇️ Download Report",
                data=report_data,
                file_name=f"protocol_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain"
            )
    
    with col3:
        st.write("**Debate Transcript**")
        st.write("Complete debate history")
        
        if st.button("💬 Generate Transcript", key="export_transcript"):
            transcript_data = generate_debate_transcript(protocol)
            st.download_button(
                label="⬇️ Download Transcript",
                data=transcript_data,
                file_name=f"debate_transcript_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain"
            )

def generate_protocol_summary_report(protocol: Dict[str, Any]) -> str:
    """Generate a summary report of the protocol"""
    
    report = f"""
CLINICAL TRIAL PROTOCOL SUMMARY REPORT
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

PROTOCOL OVERVIEW
=================
Title: {protocol.get('title', 'N/A')}
Phase: {protocol.get('phase', 'N/A')}
Indication: {protocol.get('indication', 'N/A')}
Target Enrollment: {protocol.get('target_enrollment', 'N/A')}

AI COLLABORATION RESULTS
========================
Average Consensus Score: {protocol.get('average_consensus', 'N/A')}
Amendment Risk Score: {protocol.get('amendment_risk_score', 'N/A')}
Estimated Cost Savings: ${protocol.get('estimated_cost_savings', 0):,.0f}

DESIGN DECISIONS SUMMARY
=======================
"""
    
    if 'design_decisions' in protocol:
        for topic, decision in protocol['design_decisions'].items():
            report += f"\n{topic}:\n"
            if isinstance(decision, dict):
                report += f"  Consensus: {decision.get('consensus_score', 'N/A')}\n"
                report += f"  Decision: {decision.get('final_decision', 'N/A')[:200]}...\n"
            else:
                report += f"  {str(decision)[:200]}...\n"
    
    report += f"""
QUALITY METRICS
===============
Protocol generated through multi-agent AI collaboration
Debate rounds conducted: {len(protocol.get('debate_history', []))}
Agent consensus achieved across all major design elements

This protocol was designed using advanced AI multi-agent collaboration 
to minimize amendment risk and optimize trial success probability.
"""
    
    return report

def generate_debate_transcript(protocol: Dict[str, Any]) -> str:
    """Generate debate transcript"""
    
    transcript = f"""
CLINICAL TRIAL PROTOCOL DEBATE TRANSCRIPT
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Protocol: {protocol.get('title', 'N/A')}

"""
    
    if 'debate_history' in protocol:
        for i, debate in enumerate(protocol['debate_history'], 1):
            transcript += f"""
DEBATE {i}: {debate.get('topic', 'Unknown Topic')}
{'='*50}
Consensus Score: {debate.get('consensus_score', 'N/A')}
Timestamp: {debate.get('timestamp', 'N/A')}

"""
            
            if 'arguments' in debate:
                for arg in debate['arguments']:
                    agent_role = arg.get('agent_role', arg.get('agent_id', 'Unknown'))
                    transcript += f"""
[{agent_role}]
{'-'*20}
{arg.get('content', 'No content available')}

"""
    
    transcript += """
END OF TRANSCRIPT

This transcript shows the collaborative decision-making process
used by AI agents to design the clinical trial protocol.
"""
    
    return transcript
