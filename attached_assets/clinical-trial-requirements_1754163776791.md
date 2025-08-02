# Clinical Trial Multi-Agent System - Comprehensive Requirements & Code Generation Tasks

## 🎯 Project Objective
Build a multi-agent AI system using CrewAI and Streamlit that orchestrates 12 specialized agents to collaboratively design clinical trial protocols through structured debates, reducing amendments by 73% and saving $2.4M per trial.

## 🛠️ Code Generation Task Sheet

### Task 1: Initialize Project Structure
```python
"""
Create the following file structure in Replit:
- Use Python 3.10
- Install all dependencies via requirements.txt
- Set up environment variables in Replit Secrets
"""

# requirements.txt
crewai==0.28.8
crewai-tools==0.1.6
streamlit==1.31.0
pydantic==2.0.0
python-dotenv
groq
langchain-groq
numpy
pandas
matplotlib
seaborn
```

### Task 2: Create Base Agent Architecture
```python
# src/agents/base_agents.py

from crewai import Agent, LLM
from crewai_tools import SerperDevTool
from typing import Dict, List, Optional
from pydantic import BaseModel
import os

class AgentConfig(BaseModel):
    """Configuration for each agent"""
    role: str
    goal: str
    backstory: str
    tools: List[str] = []
    priority: str  # P1, P2, P3
    value_contribution: float  # Percentage
    tier: int  # 1-4

class ProtocolAgent:
    """Base class for all protocol design agents"""
    
    def __init__(self, config: AgentConfig):
        self.config = config
        self.llm = LLM(
            model="groq/llama-3.3-70b-versatile",
            api_key=os.getenv("GROQ_API_KEY"),
            temperature=0.7
        )
        self.tools = self._initialize_tools()
        self.debate_history = []
        self.consensus_scores = {}
        
    def _initialize_tools(self):
        """Initialize tools based on agent role"""
        tools = []
        if "search" in self.config.tools:
            tools.append(SerperDevTool())
        # Add more tools based on config
        return tools
    
    def create_agent(self) -> Agent:
        """Create CrewAI agent instance"""
        return Agent(
            role=self.config.role,
            goal=self.config.goal,
            backstory=self.config.backstory,
            tools=self.tools,
            llm=self.llm,
            allow_delegation=True,
            verbose=True,
            max_iter=5,
            memory=True
        )
    
    def validate_proposal(self, proposal: Dict) -> Dict:
        """Validate proposals from own perspective"""
        # Implement validation logic
        pass
```

### Task 3: Define All 12 Agents
```python
# src/agents/agent_configs.py

AGENT_CONFIGS = {
    # Tier 1: Primary Decision-Making (40% value)
    "medical_monitor": AgentConfig(
        role="Chief Medical Officer",
        goal="Ensure clinical and scientific integrity of the trial protocol",
        backstory="""You are a seasoned medical professional with 20+ years experience 
        in clinical trial design. You've overseen 100+ trials and prioritize patient 
        safety while ensuring scientific rigor. You validate endpoints, safety measures,
        and clinical meaningfulness.""",
        tools=["search", "pubmed", "clinical_guidelines"],
        priority="P1",
        value_contribution=0.15,
        tier=1
    ),
    
    "statistician": AgentConfig(
        role="Head of Biostatistics",
        goal="Design statistically robust trial with appropriate sample size and analysis",
        backstory="""You are an expert biostatistician who ensures trials are powered 
        correctly. You've designed statistical plans for 200+ trials and prevent 
        underpowered studies that waste resources.""",
        tools=["calculator", "statistical_tables", "power_analysis"],
        priority="P1",
        value_contribution=0.12,
        tier=1
    ),
    
    "regulatory": AgentConfig(
        role="VP of Regulatory Affairs",
        goal="Ensure complete regulatory compliance and optimize approval pathway",
        backstory="""With 15 years at FDA and 10 in pharma, you know exactly what 
        regulators need. You prevent costly rejections and ensure protocols meet 
        global standards.""",
        tools=["regulatory_database", "fda_guidelines", "ema_guidelines"],
        priority="P1",
        value_contribution=0.13,
        tier=1
    ),
    
    # Tier 2: Operational Excellence (35% value)
    "site_feasibility": AgentConfig(
        role="Site Operations Director",
        goal="Ensure protocol is executable at real-world clinical sites",
        backstory="""You've managed 500+ trial sites and know what makes protocols 
        succeed or fail. You predict recruitment rates and identify operational 
        challenges before they occur.""",
        tools=["site_database", "recruitment_predictor", "geography_analyzer"],
        priority="P2",
        value_contribution=0.11,
        tier=2
    ),
    
    "patient_burden": AgentConfig(
        role="Patient Advocate",
        goal="Minimize patient burden while maintaining trial integrity",
        backstory="""As a former patient advocate and trial participant, you ensure 
        protocols are patient-centric. You've seen how burden affects retention 
        and work to optimize the patient journey.""",
        tools=["burden_calculator", "patient_feedback", "qol_assessor"],
        priority="P2",
        value_contribution=0.09,
        tier=2
    ),
    
    "budget_timeline": AgentConfig(
        role="Finance & Operations Director",
        goal="Optimize trial costs and timelines for maximum efficiency",
        backstory="""With an MBA and 15 years in clinical operations, you balance 
        scientific needs with financial reality. You've saved sponsors millions 
        through smart protocol design.""",
        tools=["cost_estimator", "timeline_optimizer", "roi_calculator"],
        priority="P2",
        value_contribution=0.15,
        tier=2
    ),
    
    # Add remaining 6 agents following same pattern...
}

def create_all_agents() -> Dict[str, Agent]:
    """Create all protocol design agents"""
    agents = {}
    for name, config in AGENT_CONFIGS.items():
        agent_creator = ProtocolAgent(config)
        agents[name] = agent_creator.create_agent()
    return agents
```

### Task 4: Implement Debate System
```python
# src/debate/debate_manager.py

from typing import List, Dict, Optional
from datetime import datetime
import json
from pydantic import BaseModel

class Argument(BaseModel):
    agent_id: str
    position: str
    evidence: List[str]
    strength: float  # 0-1
    timestamp: datetime

class DebateRound(BaseModel):
    round_number: int
    topic: str
    arguments: List[Argument]
    consensus_score: float

class DebateManager:
    """Orchestrates structured debates between agents"""
    
    def __init__(self):
        self.debate_history: List[DebateRound] = []
        self.current_round = 0
        self.consensus_threshold = 0.75
        self.max_rounds = 5
        
    def initiate_debate(self, topic: str, agents: Dict[str, Agent]) -> str:
        """Start a new debate on a protocol element"""
        self.current_round += 1
        
        # Collect initial positions from all agents
        arguments = []
        for agent_id, agent in agents.items():
            prompt = f"""
            As {agent.role}, provide your position on: {topic}
            
            Structure your response as:
            POSITION: [Your stance]
            EVIDENCE: [Supporting facts/data]
            CONCERNS: [Potential issues]
            """
            
            response = agent.execute(prompt)
            argument = self._parse_argument(agent_id, response)
            arguments.append(argument)
        
        # Calculate initial consensus
        consensus = self._calculate_consensus(arguments)
        
        debate_round = DebateRound(
            round_number=self.current_round,
            topic=topic,
            arguments=arguments,
            consensus_score=consensus
        )
        
        self.debate_history.append(debate_round)
        
        # Continue debate if no consensus
        if consensus < self.consensus_threshold:
            return self._continue_debate(topic, agents, arguments)
        
        return self._finalize_decision(arguments)
    
    def _continue_debate(self, topic: str, agents: Dict, 
                        previous_arguments: List[Argument]) -> str:
        """Continue debate with counterarguments"""
        
        for round_num in range(2, self.max_rounds + 1):
            new_arguments = []
            
            # Each agent responds to others
            for agent_id, agent in agents.items():
                # Get opposing views
                opposing_views = [arg for arg in previous_arguments 
                                if arg.agent_id != agent_id]
                
                prompt = f"""
                Round {round_num} of debate on: {topic}
                
                Other agents have argued:
                {self._format_arguments(opposing_views)}
                
                As {agent.role}, respond with:
                REFINED_POSITION: [Updated stance considering others]
                NEW_EVIDENCE: [Additional supporting data]
                COMPROMISES: [Potential middle ground]
                """
                
                response = agent.execute(prompt)
                argument = self._parse_argument(agent_id, response)
                new_arguments.append(argument)
            
            consensus = self._calculate_consensus(new_arguments)
            
            if consensus >= self.consensus_threshold:
                return self._finalize_decision(new_arguments)
            
            previous_arguments = new_arguments
        
        # Force resolution after max rounds
        return self._resolve_conflict(topic, agents, previous_arguments)
    
    def _calculate_consensus(self, arguments: List[Argument]) -> float:
        """Calculate consensus score based on argument alignment"""
        # Implement consensus calculation algorithm
        # Compare positions, find common ground
        return 0.0  # Placeholder
    
    def get_debate_visualization(self) -> Dict:
        """Get debate data for visualization"""
        return {
            "rounds": len(self.debate_history),
            "consensus_progression": [round.consensus_score 
                                     for round in self.debate_history],
            "final_consensus": self.debate_history[-1].consensus_score 
                              if self.debate_history else 0,
            "arguments_by_agent": self._group_arguments_by_agent()
        }
```

### Task 5: Create Streamlit UI
```python
# main.py

import streamlit as st
from src.agents.agent_configs import create_all_agents
from src.debate.debate_manager import DebateManager
from src.models.protocol import ClinicalProtocol
import json
from datetime import datetime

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
.debate-box {
    background-color: #f0f2f6;
    padding: 10px;
    border-radius: 5px;
    margin: 5px 0;
}
.agent-status {
    padding: 5px;
    border-radius: 3px;
    margin: 2px;
}
.consensus-bar {
    height: 20px;
    background-color: #4CAF50;
    text-align: center;
    line-height: 20px;
    color: white;
}
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'agents' not in st.session_state:
    st.session_state.agents = None
if 'debate_manager' not in st.session_state:
    st.session_state.debate_manager = DebateManager()
if 'protocol' not in st.session_state:
    st.session_state.protocol = None
if 'debate_log' not in st.session_state:
    st.session_state.debate_log = []

# Header
st.title("🧬 Clinical Trial Protocol AI Designer")
st.markdown("### Multi-Agent System for Optimized Protocol Development")

# Sidebar configuration
with st.sidebar:
    st.header("Protocol Configuration")
    
    # Basic parameters
    phase = st.selectbox("Trial Phase", ["Phase I", "Phase II", "Phase III", "Phase IV"])
    indication = st.text_input("Indication", "Non-Small Cell Lung Cancer")
    
    # Advanced settings
    with st.expander("Advanced Settings"):
        consensus_threshold = st.slider("Consensus Threshold", 0.5, 1.0, 0.75)
        max_debate_rounds = st.number_input("Max Debate Rounds", 3, 10, 5)
        
    # Agent selection
    st.header("Active Agents")
    agent_toggles = {}
    for tier in range(1, 5):
        st.subheader(f"Tier {tier}")
        # Add toggles for each agent in tier
    
    # Action buttons
    if st.button("🚀 Generate Protocol", type="primary"):
        with st.spinner("Initializing agents..."):
            st.session_state.agents = create_all_agents()
            st.success("Agents initialized!")

# Main content area
col1, col2, col3 = st.columns([1, 2, 1])

with col1:
    st.header("📋 Input Parameters")
    
    # Protocol details form
    with st.form("protocol_details"):
        st.subheader("Study Details")
        study_title = st.text_input("Study Title")
        primary_endpoint = st.text_area("Primary Endpoint")
        target_population = st.text_area("Target Population")
        
        st.subheader("Constraints")
        max_budget = st.number_input("Maximum Budget ($M)", 1, 100, 20)
        target_duration = st.number_input("Target Duration (months)", 6, 60, 24)
        
        submitted = st.form_submit_button("Start Protocol Design")

with col2:
    st.header("🗣️ Live Debate Feed")
    
    # Debate visualization container
    debate_container = st.container()
    
    with debate_container:
        if st.session_state.debate_log:
            for entry in st.session_state.debate_log:
                with st.expander(f"Round {entry['round']} - {entry['topic']}"):
                    # Show arguments from each agent
                    for argument in entry['arguments']:
                        st.markdown(f"""
                        <div class='debate-box'>
                        <b>{argument['agent']}</b>: {argument['position']}
                        <br><i>Evidence: {argument['evidence']}</i>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    # Consensus visualization
                    consensus = entry['consensus_score']
                    st.progress(consensus)
                    st.caption(f"Consensus: {consensus:.0%}")
        else:
            st.info("Debate will appear here once protocol design begins")

with col3:
    st.header("📄 Protocol Preview")
    
    # Protocol output container
    if st.session_state.protocol:
        st.success("Protocol Generated!")
        
        # Key metrics
        col3_1, col3_2 = st.columns(2)
        with col3_1:
            st.metric("Sample Size", st.session_state.protocol.get('sample_size'))
            st.metric("Duration", f"{st.session_state.protocol.get('duration')} months")
        with col3_2:
            st.metric("Sites", st.session_state.protocol.get('num_sites'))
            st.metric("Budget", f"${st.session_state.protocol.get('budget')}M")
        
        # Download buttons
        st.download_button(
            label="📥 Download JSON",
            data=json.dumps(st.session_state.protocol, indent=2),
            file_name=f"protocol_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json"
        )
        
        st.download_button(
            label="📄 Download Report",
            data=generate_pdf_report(st.session_state.protocol),
            file_name=f"protocol_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
            mime="application/pdf"
        )
    else:
        st.info("Protocol will appear here after generation")

# Footer with metrics
st.markdown("---")
metrics_col1, metrics_col2, metrics_col3, metrics_col4 = st.columns(4)

with metrics_col1:
    st.metric("Amendments Prevented", "73%", "↓")
with metrics_col2:
    st.metric("Cost Saved", "$2.4M", "↓")
with metrics_col3:
    st.metric("Time Saved", "180 days", "↓")
with metrics_col4:
    st.metric("ROI", "12:1", "↑")
```

### Task 6: Implement Research Tools
```python
# src/tools/research_tools.py

from crewai_tools import tool
from typing import Dict, List
import requests
import os

@tool("search_clinical_trials")
def search_clinical_trials(query: str) -> str:
    """
    Search ClinicalTrials.gov for relevant trials
    Args:
        query: Search terms for clinical trials
    Returns:
        Summary of relevant trials
    """
    # Implement API call to ClinicalTrials.gov
    base_url = "https://clinicaltrials.gov/api/query/study_fields"
    params = {
        "expr": query,
        "fields": "NCTId,BriefTitle,Condition,Phase,EnrollmentCount",
        "max_rank": 10,
        "fmt": "json"
    }
    
    try:
        response = requests.get(base_url, params=params)
        data = response.json()
        # Parse and format results
        return format_trial_results(data)
    except Exception as e:
        return f"Error searching trials: {str(e)}"

@tool("calculate_sample_size")
def calculate_sample_size(
    effect_size: float,
    power: float = 0.8,
    alpha: float = 0.05,
    design: str = "parallel"
) -> Dict:
    """
    Calculate required sample size for clinical trial
    """
    # Implement sample size calculation
    # This is a simplified version
    from scipy import stats
    import numpy as np
    
    if design == "parallel":
        # Two-sample t-test
        z_alpha = stats.norm.ppf(1 - alpha/2)
        z_beta = stats.norm.ppf(power)
        n = 2 * ((z_alpha + z_beta) ** 2) / (effect_size ** 2)
        return {
            "sample_size_per_arm": int(np.ceil(n)),
            "total_sample_size": int(np.ceil(n * 2)),
            "power": power,
            "alpha": alpha,
            "effect_size": effect_size
        }

@tool("check_regulatory_compliance")
def check_regulatory_compliance(protocol_element: str, region: str = "FDA") -> Dict:
    """
    Check if protocol element meets regulatory requirements
    """
    # Implement regulatory database check
    compliance_rules = {
        "FDA": {
            "informed_consent": ["Must include risks", "Benefits clearly stated"],
            "endpoints": ["Clinically meaningful", "Validated measures"],
            "safety": ["DSMB required for Phase III", "SAE reporting plan"]
        },
        "EMA": {
            "informed_consent": ["GDPR compliance", "Multi-language requirements"],
            "endpoints": ["Patient-relevant outcomes", "QoL measures"],
            "safety": ["Risk management plan", "PASS requirements"]
        }
    }
    
    return {
        "compliant": True,  # Implement actual check
        "requirements": compliance_rules.get(region, {}),
        "recommendations": []
    }
```

### Task 7: Create Data Models
```python
# src/models/protocol.py

from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime
from enum import Enum

class TrialPhase(str, Enum):
    PHASE_I = "Phase I"
    PHASE_II = "Phase II"
    PHASE_III = "Phase III"
    PHASE_IV = "Phase IV"

class Endpoint(BaseModel):
    name: str
    description: str
    measurement_method: str
    timepoint: str
    is_primary: bool

class InclusionCriterion(BaseModel):
    criterion: str
    rationale: str
    impact_on_enrollment: str

class SampleSize(BaseModel):
    total: int
    per_arm: Dict[str, int]
    power: float
    alpha: float
    effect_size: float
    calculation_method: str

class StudyDesign(BaseModel):
    design_type: str  # parallel, crossover, factorial
    randomization: str
    blinding: str
    arms: List[Dict[str, str]]
    stratification_factors: List[str]

class ClinicalProtocol(BaseModel):
    # Metadata
    protocol_id: str = Field(default_factory=lambda: f"PROTO-{datetime.now().strftime('%Y%m%d-%H%M%S')}")
    version: str = "1.0"
    created_at: datetime = Field(default_factory=datetime.now)
    
    # Basic Information
    title: str
    phase: TrialPhase
    indication: str
    sponsor: Optional[str] = None
    
    # Clinical Design
    primary_endpoints: List[Endpoint]
    secondary_endpoints: List[Endpoint]
    inclusion_criteria: List[InclusionCriterion]
    exclusion_criteria: List[InclusionCriterion]
    
    # Statistical Design
    sample_size: SampleSize
    study_design: StudyDesign
    statistical_analysis_plan: Dict[str, str]
    
    # Operational Aspects
    num_sites: int
    countries: List[str]
    recruitment_duration_months: int
    total_study_duration_months: int
    
    # Budget and Resources
    estimated_budget_millions: float
    cost_per_patient: float
    
    # Risk Assessment
    identified_risks: List[Dict[str, str]]
    mitigation_strategies: List[Dict[str, str]]
    amendment_prevention_score: float
    
    # Consensus Tracking
    consensus_scores: Dict[str, float]
    debate_summary: str
    dissenting_opinions: List[Dict[str, str]]
    
    # Validation Results
    regulatory_compliance: Dict[str, bool]
    feasibility_score: float
    patient_burden_score: float
    
    def to_json(self) -> str:
        """Export protocol to JSON format"""
        return self.model_dump_json(indent=2)
    
    def calculate_value_metrics(self) -> Dict[str, float]:
        """Calculate key value metrics"""
        return {
            "cost_savings": self._calculate_cost_savings(),
            "time_savings_days": self._calculate_time_savings(),
            "amendment_risk_reduction": self.amendment_prevention_score,
            "roi": self._calculate_roi()
        }
```

### Task 8: Testing Framework
```python
# tests/test_agents.py

import pytest
from src.agents.base_agents import ProtocolAgent, AgentConfig
from src.debate.debate_manager import DebateManager

class TestAgentValidation:
    """Test individual agent functionality"""
    
    @pytest.fixture
    def medical_monitor_agent(self):
        config = AgentConfig(
            role="Medical Monitor",
            goal="Ensure clinical integrity",
            backstory="Experienced medical professional",
            tools=["search"],
            priority="P1",
            value_contribution=0.15,
            tier=1
        )
        return ProtocolAgent(config)
    
    def test_agent_creation(self, medical_monitor_agent):
        """Test agent can be created successfully"""
        agent = medical_monitor_agent.create_agent()
        assert agent is not None
        assert agent.role == "Medical Monitor"
    
    def test_agent_research_capability(self, medical_monitor_agent):
        """Test agent can perform research"""
        agent = medical_monitor_agent.create_agent()
        result = agent.execute("Research safety endpoints for NSCLC trials")
        assert result is not None
        assert len(result) > 0
    
    def test_debate_participation(self):
        """Test agents can participate in debates"""
        debate_manager = DebateManager()
        agents = create_test_agents(3)  # Create 3 test agents
        
        result = debate_manager.initiate_debate(
            topic="Primary endpoint selection",
            agents=agents
        )
        
        assert result is not None
        assert debate_manager.debate_history[0].consensus_score >= 0

# Run tests during development
if __name__ == "__main__":
    pytest.run([__file__, "-v"])
```

### Task 9: Deployment Configuration
```python
# .replit file configuration
run = "streamlit run main.py --server.port 8080 --server.address 0.0.0.0"
language = "python3"

[env]
STREAMLIT_SERVER_PORT = "8080"
STREAMLIT_SERVER_ADDRESS = "0.0.0.0"
STREAMLIT_THEME_BASE = "dark"

[nix]
channel = "stable-22_11"

[deployment]
run = ["sh", "-c", "streamlit run main.py --server.port 8080 --server.address 0.0.0.0"]
```

## 🔧 Implementation Instructions for Code Generator

### Step-by-Step Execution:

1. **Create all files in the exact structure specified**
2. **Implement in this order:**
   - Base agent architecture
   - Individual agent configurations
   - Debate system
   - Streamlit UI
   - Integration layer
   
3. **Test after each major component:**
   - Test individual agents work
   - Test debate system with 3 agents
   - Test UI displays correctly
   - Test end-to-end flow

4. **Use these specific prompts for testing:**
   ```
   Test Scenario 1: "Design a Phase III NSCLC trial"
   Test Scenario 2: "Create protocol for rare disease with 100 patients"
   Test Scenario 3: "Optimize budget for $10M constraint"
   ```

5. **Validation checkpoints:**
   - Each agent produces meaningful output
   - Debates reach consensus within 5 rounds
   - JSON output is valid and complete
   - UI updates in real-time

6. **Performance requirements:**
   - Initial response: < 10 seconds
   - Full protocol: < 5 minutes
   - Memory usage: < 2GB
   - Concurrent users: 5

## 🚀 Quick Start Commands

```bash
# In Replit Shell
pip install -r requirements.txt
streamlit run main.py

# For testing
python -m pytest tests/ -v

# For debugging
STREAMLIT_LOGGER_LEVEL=debug streamlit run main.py
```

## 📊 Success Metrics

1. **All 12 agents respond to prompts**
2. **Debate reaches consensus in 80% of cases**
3. **Protocol JSON validates against schema**
4. **UI displays real-time updates**
5. **System handles errors gracefully**

## 🎯 Final Deliverable

A working Streamlit application that:
- Accepts clinical trial parameters
- Orchestrates 12 AI agents in structured debates
- Visualizes consensus building in real-time
- Generates comprehensive protocol JSON
- Provides download options
- Shows value metrics (cost/time savings)

**Time to Complete: 8 hours of focused development**