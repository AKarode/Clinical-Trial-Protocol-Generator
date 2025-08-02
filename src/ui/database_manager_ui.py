"""
Database Manager UI for Protocol Management
Allows users to add, view, and manage historical protocol data
"""

import streamlit as st
import pandas as pd
import json
from datetime import datetime
from typing import Dict, List, Any
import plotly.express as px
import plotly.graph_objects as go

def render_database_manager():
    """Render the database management interface"""
    
    st.header("📊 Historical Protocol Database")
    st.markdown("Manage the historical clinical trial protocols used by the generator agent")
    
    # Database tabs
    tab1, tab2, tab3, tab4 = st.tabs([
        "📖 Browse Protocols", "➕ Add New Protocol", "📄 Import from PDFs", "📈 Database Stats"
    ])
    
    with tab1:
        render_protocol_browser()
    
    with tab2:
        render_add_protocol_form()
    
    with tab3:
        render_pdf_import_interface()
    
    with tab4:
        render_database_statistics()

def render_protocol_browser():
    """Render protocol browsing interface"""
    
    st.subheader("Browse Historical Protocols")
    
    # Filters
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        search_term = st.text_input("🔍 Search", placeholder="Enter indication, sponsor, or title")
    
    with col2:
        phase_filter = st.selectbox("Phase", ["All", "Phase I", "Phase II", "Phase III", "Phase IV"])
    
    with col3:
        min_success_rate = st.slider("Min Success Rate", 0.0, 1.0, 0.0, 0.1)
    
    with col4:
        max_amendments = st.slider("Max Amendments", 0, 10, 10)
    
    # Search button
    if st.button("🔍 Search Protocols", type="primary"):
        # Initialize database and search
        from ..database.protocol_database import ProtocolDatabase
        
        try:
            db = ProtocolDatabase()
            
            if search_term:
                filters = {}
                if phase_filter != "All":
                    filters['phase'] = phase_filter
                if min_success_rate > 0:
                    filters['min_success_rate'] = min_success_rate
                if max_amendments < 10:
                    filters['max_amendments'] = max_amendments
                
                protocols = db.search_protocols(search_term, filters)
            else:
                protocols = db.get_successful_protocols(min_success_rate, max_amendments)
            
            if protocols:
                st.success(f"Found {len(protocols)} protocols")
                
                # Display protocols
                for i, protocol in enumerate(protocols):
                    with st.expander(f"📋 {protocol.get('title', 'Untitled Protocol')} (ID: {protocol.get('protocol_id', 'N/A')})"):
                        render_protocol_details(protocol)
            else:
                st.info("No protocols found matching your criteria")
            
            db.close()
            
        except Exception as e:
            st.error(f"Database error: {str(e)}")

def render_protocol_details(protocol: Dict[str, Any]):
    """Render detailed protocol information"""
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Basic Information:**")
        st.write(f"• **Sponsor:** {protocol.get('sponsor', 'N/A')}")
        st.write(f"• **Phase:** {protocol.get('phase', 'N/A')}")
        st.write(f"• **Indication:** {protocol.get('indication', 'N/A')}")
        st.write(f"• **Sample Size:** {protocol.get('sample_size', 'N/A'):,}")
        st.write(f"• **Duration:** {protocol.get('duration_months', 'N/A')} months")
    
    with col2:
        st.write("**Success Metrics:**")
        st.write(f"• **Success Rate:** {protocol.get('success_rate', 0):.1%}")
        st.write(f"• **Amendments:** {protocol.get('amendment_count', 'N/A')}")
        st.write(f"• **Enrollment Rate:** {protocol.get('enrollment_rate', 0):.1%}")
        st.write(f"• **Cost per Patient:** ${protocol.get('cost_per_patient', 0):,.0f}")
        st.write(f"• **Status:** {protocol.get('completion_status', 'N/A')}")
    
    # Primary endpoint
    if protocol.get('primary_endpoint'):
        st.write("**Primary Endpoint:**")
        st.write(protocol['primary_endpoint'])
    
    # Key learnings
    if protocol.get('key_learnings'):
        st.write("**Key Learnings:**")
        learnings = protocol['key_learnings']
        if isinstance(learnings, list):
            for learning in learnings:
                st.write(f"• {learning}")
        else:
            st.write(learnings)

def render_add_protocol_form():
    """Render form for manually adding new protocols"""
    
    st.subheader("Add New Protocol")
    st.markdown("Manually add a historical protocol to the database")
    
    with st.form("add_protocol_form"):
        # Basic Information
        st.subheader("📋 Basic Information")
        
        col1, col2 = st.columns(2)
        
        with col1:
            protocol_id = st.text_input("Protocol ID*", help="Unique identifier for the protocol")
            title = st.text_input("Study Title*", help="Full title of the clinical study")
            sponsor = st.text_input("Sponsor", help="Study sponsor organization")
            indication = st.text_input("Indication*", help="Primary disease or condition")
        
        with col2:
            phase = st.selectbox("Phase", ["Phase I", "Phase II", "Phase III", "Phase IV", "Other"])
            study_type = st.selectbox("Study Type", ["Interventional", "Observational", "Expanded Access"])
            sample_size = st.number_input("Sample Size", min_value=1, value=100)
            duration_months = st.number_input("Duration (months)", min_value=1, value=12)
        
        # Endpoints
        st.subheader("🎯 Endpoints")
        primary_endpoint = st.text_area("Primary Endpoint*", help="Main study objective")
        secondary_endpoints = st.text_area("Secondary Endpoints", help="One per line", height=100)
        
        # Criteria
        st.subheader("👥 Patient Population")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Inclusion Criteria (one per line):**")
            inclusion_criteria = st.text_area("Inclusion Criteria", height=150, key="inclusion")
        
        with col2:
            st.write("**Exclusion Criteria (one per line):**")
            exclusion_criteria = st.text_area("Exclusion Criteria", height=150, key="exclusion")
        
        # Success Metrics
        st.subheader("📊 Success Metrics")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            success_rate = st.slider("Success Rate", 0.0, 1.0, 0.8, 0.05)
            amendment_count = st.number_input("Amendment Count", min_value=0, value=1)
        
        with col2:
            enrollment_rate = st.slider("Enrollment Rate", 0.0, 1.0, 0.85, 0.05)
            cost_per_patient = st.number_input("Cost per Patient ($)", min_value=0, value=50000, step=5000)
        
        with col3:
            regulatory_approval = st.selectbox("Regulatory Status", 
                ["FDA Approved", "EMA Approved", "Both Approved", "Pending", "Not Applicable"])
            completion_status = st.selectbox("Completion Status", 
                ["Completed", "Ongoing", "Terminated", "Suspended"])
        
        # Key Learnings
        st.subheader("💡 Key Learnings")
        key_learnings = st.text_area("Key Success Factors and Learnings", 
                                   help="Important insights from this protocol (one per line)", 
                                   height=100)
        
        # Submit button
        submitted = st.form_submit_button("➕ Add Protocol to Database", type="primary")
        
        if submitted:
            # Validate required fields
            if not protocol_id or not title or not indication or not primary_endpoint:
                st.error("Please fill in all required fields marked with *")
                return
            
            # Prepare protocol data
            protocol_data = {
                'protocol_id': protocol_id,
                'title': title,
                'sponsor': sponsor,
                'phase': phase,
                'indication': indication,
                'study_type': study_type,
                'sample_size': sample_size,
                'duration_months': duration_months,
                'primary_endpoint': primary_endpoint,
                'secondary_endpoints': [line.strip() for line in secondary_endpoints.split('\n') if line.strip()],
                'inclusion_criteria': [line.strip() for line in inclusion_criteria.split('\n') if line.strip()],
                'exclusion_criteria': [line.strip() for line in exclusion_criteria.split('\n') if line.strip()],
                'success_rate': success_rate,
                'amendment_count': amendment_count,
                'enrollment_rate': enrollment_rate,
                'cost_per_patient': cost_per_patient,
                'regulatory_approval': regulatory_approval,
                'completion_status': completion_status,
                'key_learnings': [line.strip() for line in key_learnings.split('\n') if line.strip()],
                'study_design': {
                    'design_type': 'User-entered protocol',
                    'randomization': True,
                    'blinding': 'Not specified',
                    'control_type': 'Not specified'
                }
            }
            
            # Add to database
            try:
                from ..database.protocol_database import ProtocolDatabase
                
                db = ProtocolDatabase()
                success = db.add_protocol(protocol_data)
                
                if success:
                    st.success(f"✅ Protocol '{title}' added successfully!")
                    st.balloons()
                else:
                    st.error("❌ Failed to add protocol to database")
                
                db.close()
                
            except Exception as e:
                st.error(f"Database error: {str(e)}")

def render_pdf_import_interface():
    """Render PDF import interface"""
    
    st.subheader("Import Protocols from PDFs")
    st.markdown("Upload and parse clinical trial protocol PDFs to extract structured data")
    
    # File uploader
    uploaded_files = st.file_uploader(
        "Choose PDF files", 
        type=['pdf'], 
        accept_multiple_files=True,
        help="Upload one or more clinical trial protocol PDFs"
    )
    
    if uploaded_files:
        st.write(f"📄 {len(uploaded_files)} files selected")
        
        # Display file list
        for file in uploaded_files:
            st.write(f"• {file.name} ({file.size:,} bytes)")
        
        if st.button("🔄 Parse and Import PDFs", type="primary"):
            
            # Initialize progress
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            try:
                from ..database.pdf_parser import ProtocolPDFParser
                from ..database.protocol_database import ProtocolDatabase
                
                parser = ProtocolPDFParser()
                db = ProtocolDatabase()
                
                imported_count = 0
                total_files = len(uploaded_files)
                
                for i, uploaded_file in enumerate(uploaded_files):
                    status_text.text(f"Processing {uploaded_file.name}...")
                    
                    # Save uploaded file temporarily
                    import tempfile
                    import os
                    
                    with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
                        tmp_file.write(uploaded_file.getvalue())
                        tmp_file_path = tmp_file.name
                    
                    try:
                        # Parse PDF
                        protocol_data = parser.parse_pdf(tmp_file_path)
                        
                        if protocol_data.get('title'):
                            # Add to database
                            if db.add_protocol(protocol_data):
                                imported_count += 1
                                st.success(f"✅ Imported: {uploaded_file.name}")
                            else:
                                st.error(f"❌ Failed to import: {uploaded_file.name}")
                        else:
                            st.warning(f"⚠️ No meaningful data extracted from: {uploaded_file.name}")
                    
                    finally:
                        # Clean up temporary file
                        os.unlink(tmp_file_path)
                    
                    # Update progress
                    progress_bar.progress((i + 1) / total_files)
                
                status_text.text("Import completed!")
                
                st.success(f"🎉 Successfully imported {imported_count} out of {total_files} protocols")
                
                if imported_count > 0:
                    st.balloons()
                
                db.close()
                
            except Exception as e:
                st.error(f"Import failed: {str(e)}")
    
    # Auto-import from attached assets
    st.subheader("📁 Import from Attached Assets")
    
    if st.button("📂 Import PDFs from Attached Assets Folder"):
        try:
            from ..database.protocol_seeder import ProtocolSeeder
            from ..database.protocol_database import ProtocolDatabase
            
            db = ProtocolDatabase()
            seeder = ProtocolSeeder(db)
            
            with st.spinner("Parsing and importing protocols..."):
                results = seeder.seed_database()
            
            st.success(f"🎉 Successfully imported {results['total_protocols']} protocols!")
            
            # Show breakdown
            if results['pdf_protocols'] > 0:
                st.info(f"📄 PDF protocols: {results['pdf_protocols']}")
            
            db.close()
            
        except Exception as e:
            st.error(f"Auto-import failed: {str(e)}")

def render_database_statistics():
    """Render database statistics and analytics"""
    
    st.subheader("Database Statistics")
    
    try:
        from ..database.protocol_database import ProtocolDatabase
        
        db = ProtocolDatabase()
        stats = db.get_database_statistics()
        
        if stats.get('total_protocols', 0) == 0:
            st.info("No protocols in database yet. Use the import features to add protocols.")
            return
        
        # Overview metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Protocols", stats.get('total_protocols', 0))
        
        with col2:
            st.metric("Average Success Rate", f"{stats.get('average_success_rate', 0):.1%}")
        
        with col3:
            st.metric("Average Amendments", f"{stats.get('average_amendments', 0):.1f}")
        
        with col4:
            successful_protocols = sum(1 for _ in db.get_successful_protocols(0.8, 2))
            st.metric("High-Quality Protocols", successful_protocols)
        
        # Phase distribution
        if stats.get('by_phase'):
            st.subheader("📊 Protocols by Phase")
            
            phase_data = stats['by_phase']
            phases = list(phase_data.keys())
            counts = list(phase_data.values())
            
            fig = px.pie(values=counts, names=phases, title="Protocol Distribution by Phase")
            st.plotly_chart(fig, use_container_width=True)
        
        # Top indications
        if stats.get('top_indications'):
            st.subheader("🏥 Top Indications")
            
            indications_data = stats['top_indications']
            indications_df = pd.DataFrame(indications_data, columns=['Indication', 'Count'])
            
            fig = px.bar(indications_df, x='Count', y='Indication', 
                        orientation='h', title="Most Common Indications")
            st.plotly_chart(fig, use_container_width=True)
        
        # Success rate distribution
        st.subheader("📈 Success Rate Analysis")
        
        successful_protocols = db.get_successful_protocols(0.0, 10)  # Get all protocols
        
        if successful_protocols:
            success_rates = [p.get('success_rate', 0) for p in successful_protocols if p.get('success_rate')]
            amendment_counts = [p.get('amendment_count', 0) for p in successful_protocols if p.get('amendment_count') is not None]
            
            col1, col2 = st.columns(2)
            
            with col1:
                if success_rates:
                    fig = px.histogram(x=success_rates, nbins=20, title="Success Rate Distribution")
                    fig.update_xaxis(title="Success Rate")
                    fig.update_yaxis(title="Number of Protocols")
                    st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                if amendment_counts:
                    fig = px.histogram(x=amendment_counts, nbins=10, title="Amendment Count Distribution")
                    fig.update_xaxis(title="Number of Amendments")
                    fig.update_yaxis(title="Number of Protocols")
                    st.plotly_chart(fig, use_container_width=True)
        
        db.close()
        
    except Exception as e:
        st.error(f"Failed to load database statistics: {str(e)}")

def render_database_export_options():
    """Render options for exporting database data"""
    
    st.subheader("📤 Export Options")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📊 Export as CSV", use_container_width=True):
            try:
                from ..database.protocol_database import ProtocolDatabase
                
                db = ProtocolDatabase()
                protocols = db.get_successful_protocols(0.0, 10)  # Get all protocols
                
                if protocols:
                    # Convert to DataFrame
                    df_data = []
                    for protocol in protocols:
                        df_data.append({
                            'Protocol ID': protocol.get('protocol_id'),
                            'Title': protocol.get('title'),
                            'Sponsor': protocol.get('sponsor'),
                            'Phase': protocol.get('phase'),
                            'Indication': protocol.get('indication'),
                            'Sample Size': protocol.get('sample_size'),
                            'Success Rate': protocol.get('success_rate'),
                            'Amendment Count': protocol.get('amendment_count'),
                            'Enrollment Rate': protocol.get('enrollment_rate'),
                            'Cost per Patient': protocol.get('cost_per_patient')
                        })
                    
                    df = pd.DataFrame(df_data)
                    csv = df.to_csv(index=False)
                    
                    st.download_button(
                        label="📥 Download CSV",
                        data=csv,
                        file_name="protocol_database.csv",
                        mime="text/csv"
                    )
                else:
                    st.info("No protocols to export")
                
                db.close()
                
            except Exception as e:
                st.error(f"Export failed: {str(e)}")
    
    with col2:
        if st.button("📋 Export as JSON", use_container_width=True):
            try:
                from ..database.protocol_database import ProtocolDatabase
                
                db = ProtocolDatabase()
                protocols = db.get_successful_protocols(0.0, 10)  # Get all protocols
                
                if protocols:
                    export_data = {
                        'export_timestamp': datetime.now().isoformat(),
                        'total_protocols': len(protocols),
                        'protocols': protocols
                    }
                    
                    json_str = json.dumps(export_data, indent=2, default=str)
                    
                    st.download_button(
                        label="📥 Download JSON",
                        data=json_str,
                        file_name="protocol_database.json",
                        mime="application/json"
                    )
                else:
                    st.info("No protocols to export")
                
                db.close()
                
            except Exception as e:
                st.error(f"Export failed: {str(e)}")
    
    with col3:
        if st.button("🗑️ Clear Database", use_container_width=True):
            st.warning("This action cannot be undone!")
            
            if st.button("⚠️ Confirm Clear Database"):
                try:
                    import os
                    if os.path.exists("protocol_database.db"):
                        os.remove("protocol_database.db")
                        st.success("Database cleared successfully")
                        st.rerun()
                    else:
                        st.info("Database file not found")
                except Exception as e:
                    st.error(f"Failed to clear database: {str(e)}")