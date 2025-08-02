"""
Visualization components for the Clinical Trial Protocol AI Designer
"""

import streamlit as st
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
from datetime import datetime
import seaborn as sns

# Set style for consistent visualizations
plt.style.use('default')
sns.set_palette("husl")

def render_consensus_chart(consensus_scores: Dict[str, float]) -> None:
    """Render consensus progress chart"""
    
    if not consensus_scores:
        st.info("No consensus data available yet.")
        return
    
    # Create consensus chart
    fig, ax = plt.subplots(figsize=(10, 6))
    
    topics = list(consensus_scores.keys())
    scores = list(consensus_scores.values())
    colors = ['#ff6b6b' if score < 0.6 else '#ffa726' if score < 0.8 else '#66bb6a' for score in scores]
    
    bars = ax.barh(topics, scores, color=colors)
    
    # Add consensus threshold line
    ax.axvline(x=0.75, color='red', linestyle='--', alpha=0.7, label='Consensus Threshold (0.75)')
    
    # Customize chart
    ax.set_xlabel('Consensus Score')
    ax.set_title('Agent Consensus by Topic')
    ax.set_xlim(0, 1)
    ax.legend()
    
    # Add score labels on bars
    for bar, score in zip(bars, scores):
        width = bar.get_width()
        ax.text(width + 0.01, bar.get_y() + bar.get_height()/2, 
                f'{score:.2f}', ha='left', va='center', fontweight='bold')
    
    plt.tight_layout()
    st.pyplot(fig)
    
    # Consensus summary
    avg_consensus = sum(scores) / len(scores)
    high_consensus_topics = len([s for s in scores if s >= 0.8])
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Average Consensus", f"{avg_consensus:.2f}")
    with col2:
        st.metric("High Consensus Topics", f"{high_consensus_topics}/{len(topics)}")
    with col3:
        consensus_quality = "Excellent" if avg_consensus >= 0.8 else "Good" if avg_consensus >= 0.7 else "Needs Improvement"
        st.metric("Consensus Quality", consensus_quality)

def render_debate_flow(debate_history: List[Dict[str, Any]]) -> None:
    """Render debate flow and progression"""
    
    if not debate_history:
        st.info("No debate data available.")
        return
    
    # Create debate progression chart
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10))
    
    # Consensus progression over time
    debate_numbers = list(range(1, len(debate_history) + 1))
    consensus_progression = [debate.get('consensus_score', 0) for debate in debate_history]
    
    ax1.plot(debate_numbers, consensus_progression, marker='o', linewidth=2, markersize=8)
    ax1.axhline(y=0.75, color='red', linestyle='--', alpha=0.7, label='Consensus Threshold')
    ax1.set_xlabel('Debate Number')
    ax1.set_ylabel('Consensus Score')
    ax1.set_title('Consensus Progression Across Debates')
    ax1.set_ylim(0, 1)
    ax1.grid(True, alpha=0.3)
    ax1.legend()
    
    # Agent participation heatmap
    if debate_history:
        # Create participation matrix
        all_agents = set()
        for debate in debate_history:
            if 'arguments' in debate:
                for arg in debate['arguments']:
                    agent_id = arg.get('agent_id', arg.get('agent_role', 'Unknown'))
                    all_agents.add(agent_id)
        
        all_agents = sorted(list(all_agents))
        participation_matrix = []
        
        for debate in debate_history:
            participation_row = []
            debate_agents = set()
            if 'arguments' in debate:
                for arg in debate['arguments']:
                    agent_id = arg.get('agent_id', arg.get('agent_role', 'Unknown'))
                    debate_agents.add(agent_id)
            
            for agent in all_agents:
                participation_row.append(1 if agent in debate_agents else 0)
            participation_matrix.append(participation_row)
        
        if participation_matrix and all_agents:
            im = ax2.imshow(np.array(participation_matrix).T, cmap='Blues', aspect='auto')
            ax2.set_xlabel('Debate Number')
            ax2.set_ylabel('Agent')
            ax2.set_title('Agent Participation in Debates')
            ax2.set_yticks(range(len(all_agents)))
            ax2.set_yticklabels([agent.replace('_', ' ').title() for agent in all_agents])
            ax2.set_xticks(range(len(debate_history)))
            ax2.set_xticklabels([f"{i+1}" for i in range(len(debate_history))])
            
            # Add colorbar
            plt.colorbar(im, ax=ax2, label='Participation')
    
    plt.tight_layout()
    st.pyplot(fig)

def render_agent_activity(agents: Dict[str, Any], debate_history: List[Dict[str, Any]]) -> None:
    """Render agent activity and contribution analysis"""
    
    if not agents or not debate_history:
        st.info("No agent activity data available.")
        return
    
    st.subheader("🤖 Agent Activity Analysis")
    
    # Calculate agent statistics
    agent_stats = {}
    
    for agent_name, agent in agents.items():
        if agent:
            agent_role = getattr(agent, 'role', agent_name.replace('_', ' ').title())
            agent_stats[agent_role] = {
                'total_arguments': 0,
                'avg_argument_strength': 0.0,
                'debates_participated': 0,
                'evidence_provided': 0
            }
    
    # Analyze debate participation
    for debate in debate_history:
        if 'arguments' in debate:
            debate_participants = set()
            for arg in debate['arguments']:
                agent_role = arg.get('agent_role', arg.get('agent_id', 'Unknown'))
                if agent_role in agent_stats:
                    agent_stats[agent_role]['total_arguments'] += 1
                    agent_stats[agent_role]['avg_argument_strength'] += arg.get('strength', 0.0)
                    agent_stats[agent_role]['evidence_provided'] += len(arg.get('evidence', []))
                    debate_participants.add(agent_role)
            
            # Count unique debate participation
            for participant in debate_participants:
                if participant in agent_stats:
                    agent_stats[participant]['debates_participated'] += 1
    
    # Calculate averages
    for agent_role, stats in agent_stats.items():
        if stats['total_arguments'] > 0:
            stats['avg_argument_strength'] = stats['avg_argument_strength'] / stats['total_arguments']
    
    # Create visualization
    if agent_stats:
        # Convert to DataFrame for easier plotting
        df_stats = pd.DataFrame(agent_stats).T
        df_stats = df_stats.fillna(0)
        
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
        
        # Arguments per agent
        df_stats['total_arguments'].plot(kind='bar', ax=ax1, color='skyblue')
        ax1.set_title('Total Arguments by Agent')
        ax1.set_ylabel('Number of Arguments')
        ax1.tick_params(axis='x', rotation=45)
        
        # Debate participation
        df_stats['debates_participated'].plot(kind='bar', ax=ax2, color='lightgreen')
        ax2.set_title('Debates Participated by Agent')
        ax2.set_ylabel('Number of Debates')
        ax2.tick_params(axis='x', rotation=45)
        
        # Average argument strength
        df_stats['avg_argument_strength'].plot(kind='bar', ax=ax3, color='orange')
        ax3.set_title('Average Argument Strength by Agent')
        ax3.set_ylabel('Argument Strength')
        ax3.set_ylim(0, 1)
        ax3.tick_params(axis='x', rotation=45)
        
        # Evidence provided
        df_stats['evidence_provided'].plot(kind='bar', ax=ax4, color='salmon')
        ax4.set_title('Evidence Points Provided by Agent')
        ax4.set_ylabel('Number of Evidence Points')
        ax4.tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        st.pyplot(fig)
        
        # Agent performance summary table
        st.subheader("📊 Agent Performance Summary")
        
        # Format the data for display
        display_df = df_stats.copy()
        display_df['avg_argument_strength'] = display_df['avg_argument_strength'].round(2)
        display_df.columns = ['Total Arguments', 'Avg Strength', 'Debates Joined', 'Evidence Points']
        
        st.dataframe(display_df)

def render_protocol_metrics(protocol: Dict[str, Any]) -> None:
    """Render protocol quality and success metrics"""
    
    if not protocol:
        st.info("No protocol metrics available.")
        return
    
    st.subheader("📈 Protocol Quality Metrics")
    
    # Extract key metrics
    metrics_data = {
        'Consensus Score': protocol.get('average_consensus', 0.0),
        'Amendment Risk': 1.0 - protocol.get('amendment_risk_score', 0.5),  # Invert for display
        'Feasibility Score': protocol.get('feasibility_score', 0.8),
        'Completeness': protocol.get('completeness_score', 0.7),
        'Regulatory Alignment': protocol.get('regulatory_score', 0.8)
    }
    
    # Create radar chart
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
    
    # Radar chart
    categories = list(metrics_data.keys())
    values = list(metrics_data.values())
    
    # Calculate angle for each axis
    angles = [n / float(len(categories)) * 2 * np.pi for n in range(len(categories))]
    angles += angles[:1]  # Complete the circle
    values += values[:1]  # Complete the circle
    
    ax1.plot(angles, values, 'o-', linewidth=2, color='#1f77b4')
    ax1.fill(angles, values, alpha=0.25, color='#1f77b4')
    ax1.set_xticks(angles[:-1])
    ax1.set_xticklabels(categories)
    ax1.set_ylim(0, 1)
    ax1.set_title('Protocol Quality Radar Chart')
    ax1.grid(True)
    
    # Add gridlines
    for value in [0.2, 0.4, 0.6, 0.8, 1.0]:
        ax1.plot(angles, [value] * len(angles), 'k-', alpha=0.2, linewidth=0.5)
    
    # Metrics bar chart
    colors = ['#66bb6a' if v >= 0.8 else '#ffa726' if v >= 0.6 else '#ff6b6b' for v in values[:-1]]
    bars = ax2.bar(categories, values[:-1], color=colors)
    ax2.set_title('Protocol Quality Scores')
    ax2.set_ylabel('Score')
    ax2.set_ylim(0, 1)
    ax2.tick_params(axis='x', rotation=45)
    
    # Add value labels on bars
    for bar, value in zip(bars, values[:-1]):
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                f'{value:.2f}', ha='center', va='bottom', fontweight='bold')
    
    plt.tight_layout()
    st.pyplot(fig)
    
    # Cost-benefit analysis
    if 'estimated_cost_savings' in protocol:
        st.subheader("💰 Cost-Benefit Analysis")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            savings = protocol['estimated_cost_savings']
            st.metric("Estimated Cost Savings", f"${savings:,.0f}")
        
        with col2:
            amendment_prevention = protocol.get('amendments_prevented', [])
            st.metric("Amendments Prevented", len(amendment_prevention))
        
        with col3:
            roi_multiplier = savings / 100000 if savings > 0 else 0  # Assuming $100K AI system cost
            st.metric("ROI Multiplier", f"{roi_multiplier:.1f}x")
        
        # Amendment risk breakdown
        if protocol.get('amendment_risk_score'):
            st.write("**Amendment Risk Analysis**")
            
            risk_categories = {
                'Endpoint Issues': 0.15,
                'Sample Size Problems': 0.12,
                'Site Feasibility': 0.10,
                'Regulatory Concerns': 0.18,
                'Operational Issues': 0.08
            }
            
            base_risk = protocol['amendment_risk_score']
            
            fig, ax = plt.subplots(figsize=(10, 6))
            
            categories = list(risk_categories.keys())
            risk_scores = [base_risk * weight for weight in risk_categories.values()]
            
            bars = ax.bar(categories, risk_scores, color='lightcoral')
            ax.set_title('Amendment Risk by Category')
            ax.set_ylabel('Risk Score')
            ax.set_ylim(0, max(risk_scores) * 1.2)
            ax.tick_params(axis='x', rotation=45)
            
            # Add value labels
            for bar, score in zip(bars, risk_scores):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + 0.001,
                       f'{score:.3f}', ha='center', va='bottom')
            
            plt.tight_layout()
            st.pyplot(fig)

def render_timeline_visualization(timeline_data: Dict[str, Any]) -> None:
    """Render protocol timeline visualization"""
    
    if not timeline_data:
        st.info("No timeline data available.")
        return
    
    st.subheader("📅 Protocol Timeline")
    
    # Create Gantt-style chart
    phases = [
        ('Startup', timeline_data.get('startup_months', 3)),
        ('Enrollment', timeline_data.get('enrollment_months', 12)),
        ('Treatment', timeline_data.get('treatment_months', 6)),
        ('Follow-up', timeline_data.get('followup_months', 12)),
        ('Analysis', timeline_data.get('analysis_months', 6))
    ]
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    # Calculate start positions
    start_positions = [0]
    for i in range(len(phases) - 1):
        start_positions.append(start_positions[-1] + phases[i][1])
    
    colors = ['#ff9999', '#66b3ff', '#99ff99', '#ffcc99', '#ff99cc']
    
    for i, ((phase, duration), start, color) in enumerate(zip(phases, start_positions, colors)):
        ax.barh(0, duration, left=start, height=0.5, color=color, alpha=0.7, label=phase)
        
        # Add phase labels
        ax.text(start + duration/2, 0, f'{phase}\n({duration}m)', 
               ha='center', va='center', fontweight='bold')
    
    ax.set_xlim(0, sum(phase[1] for phase in phases))
    ax.set_ylim(-0.5, 0.5)
    ax.set_xlabel('Timeline (Months)')
    ax.set_title('Protocol Timeline Overview')
    ax.set_yticks([])
    ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    
    plt.tight_layout()
    st.pyplot(fig)
    
    # Timeline summary
    total_duration = sum(phase[1] for phase in phases)
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Duration", f"{total_duration} months")
    
    with col2:
        enrollment_phase = next((p for p in phases if p[0] == 'Enrollment'), ('', 0))
        st.metric("Enrollment Period", f"{enrollment_phase[1]} months")
    
    with col3:
        critical_path_months = max(phase[1] for phase in phases)
        st.metric("Longest Phase", f"{critical_path_months} months")

def render_risk_heatmap(risk_data: Dict[str, Any]) -> None:
    """Render protocol risk assessment heatmap"""
    
    if not risk_data:
        st.info("No risk assessment data available.")
        return
    
    st.subheader("🚨 Risk Assessment Heatmap")
    
    # Define risk categories and factors
    risk_categories = {
        'Scientific': ['Endpoint validity', 'Statistical power', 'Biomarker strategy'],
        'Regulatory': ['Guidance alignment', 'Approval pathway', 'Safety requirements'],
        'Operational': ['Site feasibility', 'Patient recruitment', 'Supply chain'],
        'Financial': ['Budget adequacy', 'Cost overruns', 'Timeline delays'],
        'Quality': ['Data integrity', 'Protocol deviations', 'GCP compliance']
    }
    
    # Create risk matrix (simplified simulation)
    risk_matrix = []
    risk_labels = []
    
    for category, factors in risk_categories.items():
        category_risks = []
        for factor in factors:
            # Simulate risk score based on protocol data
            base_risk = risk_data.get('overall_risk_score', 0.3)
            factor_risk = np.random.uniform(base_risk * 0.5, base_risk * 1.5)
            category_risks.append(min(1.0, factor_risk))
        
        risk_matrix.append(category_risks)
        risk_labels.extend([f"{category}\n{factor}" for factor in factors])
    
    # Create heatmap
    fig, ax = plt.subplots(figsize=(12, 8))
    
    risk_array = np.array(risk_matrix)
    im = ax.imshow(risk_array, cmap='RdYlGn_r', aspect='auto', vmin=0, vmax=1)
    
    # Set ticks and labels
    ax.set_xticks(range(len(risk_categories['Scientific'])))  # Assuming all categories have same number of factors
    ax.set_xticklabels(['Factor 1', 'Factor 2', 'Factor 3'])
    ax.set_yticks(range(len(risk_categories)))
    ax.set_yticklabels(list(risk_categories.keys()))
    
    # Add colorbar
    cbar = plt.colorbar(im, ax=ax)
    cbar.set_label('Risk Level')
    
    # Add text annotations
    for i in range(len(risk_categories)):
        for j in range(len(risk_categories['Scientific'])):
            text = ax.text(j, i, f'{risk_array[i, j]:.2f}',
                          ha='center', va='center', color='white' if risk_array[i, j] > 0.5 else 'black')
    
    ax.set_title('Protocol Risk Assessment Heatmap')
    plt.tight_layout()
    st.pyplot(fig)
    
    # Risk summary
    overall_risk = np.mean(risk_array)
    high_risk_count = np.sum(risk_array > 0.7)
    total_factors = risk_array.size
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Overall Risk Level", f"{overall_risk:.2f}")
    
    with col2:
        st.metric("High Risk Factors", f"{high_risk_count}/{total_factors}")
    
    with col3:
        risk_category = "Low" if overall_risk < 0.3 else "Medium" if overall_risk < 0.7 else "High"
        st.metric("Risk Category", risk_category)
