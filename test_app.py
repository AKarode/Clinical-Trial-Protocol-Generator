"""
Test the protocol generation system with different diseases
"""

import streamlit as st
from src.agents.generator_agent import ProtocolGeneratorAgent
from src.database.protocol_database import ProtocolDatabase
from src.database.protocol_seeder import ProtocolSeeder

def test_protocol_generation():
    """Test protocol generation with different diseases"""
    
    st.title("🧪 Protocol Generation Test")
    
    # Initialize database if needed
    db = ProtocolDatabase()
    stats = db.get_database_statistics()
    
    if stats.get('total_protocols', 0) == 0:
        st.info("Initializing database with historical protocols...")
        seeder = ProtocolSeeder(db)
        results = seeder.seed_database()
        st.success(f"Loaded {results['total_protocols']} historical protocols")
    
    st.write(f"Database contains {stats.get('total_protocols', 0)} historical protocols")
    
    # Test different diseases
    test_diseases = [
        {
            'indication': 'Type 2 Diabetes',
            'phase': 'Phase III',
            'target_enrollment': 500,
            'intervention_type': 'Drug'
        },
        {
            'indication': 'Alzheimer Disease',
            'phase': 'Phase II',
            'target_enrollment': 300,
            'intervention_type': 'Drug'
        },
        {
            'indication': 'Chronic Kidney Disease',
            'phase': 'Phase III',
            'target_enrollment': 800,
            'intervention_type': 'Drug'
        }
    ]
    
    for i, disease_params in enumerate(test_diseases):
        st.subheader(f"Test {i+1}: {disease_params['indication']}")
        
        if st.button(f"Generate Protocol for {disease_params['indication']}", key=f"gen_{i}"):
            try:
                generator = ProtocolGeneratorAgent()
                
                with st.spinner(f"Generating protocol for {disease_params['indication']}..."):
                    protocol = generator.generate_protocol(disease_params)
                    
                # Display results
                st.success("Protocol generated successfully!")
                
                protocol_summary = protocol.get_protocol_summary()
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write("**Basic Information:**")
                    st.write(f"Title: {protocol_summary.get('title', 'N/A')}")
                    st.write(f"Phase: {protocol_summary.get('phase', 'N/A')}")
                    st.write(f"Sample Size: {protocol_summary.get('sample_size', 'N/A')}")
                    st.write(f"Duration: {protocol_summary.get('duration_months', 'N/A')} months")
                
                with col2:
                    st.write("**Quality Metrics:**")
                    st.write(f"Consensus Score: {protocol_summary.get('consensus_score', 0):.1%}")
                    st.write(f"Amendment Risk: {protocol_summary.get('amendment_risk', 0):.1%}")
                    st.write(f"Estimated Cost: ${protocol_summary.get('estimated_cost', 0):,.0f}")
                
                # Show primary endpoints
                if hasattr(protocol, 'primary_endpoints') and protocol.primary_endpoints:
                    st.write("**Primary Endpoints:**")
                    for endpoint in protocol.primary_endpoints:
                        st.write(f"• {endpoint.description}")
                
                # Show inclusion criteria sample
                if hasattr(protocol, 'inclusion_criteria') and protocol.inclusion_criteria:
                    st.write("**Sample Inclusion Criteria:**")
                    for i, criteria in enumerate(protocol.inclusion_criteria[:3]):
                        st.write(f"• {criteria.description}")
                
            except Exception as e:
                st.error(f"Generation failed: {str(e)}")
                st.exception(e)
    
    db.close()

if __name__ == "__main__":
    test_protocol_generation()