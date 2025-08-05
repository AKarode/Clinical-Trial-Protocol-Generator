"""
Validation Dashboard UI Component
Shows protocol validation results and regulatory readiness
"""

import streamlit as st
from typing import List, Dict, Any
from ..validation.protocol_validator import ValidationIssue, ValidationSeverity

def render_validation_dashboard(validation_report: Dict[str, Any]):
    """Render comprehensive validation dashboard"""
    
    st.header("🔍 Protocol Validation Results")
    
    # Overall score and readiness
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        score = validation_report['overall_score']
        st.metric("Validation Score", f"{score:.1%}", 
                 delta="High quality" if score > 0.8 else "Needs improvement",
                 delta_color="normal" if score > 0.8 else "inverse")
    
    with col2:
        readiness = validation_report['regulatory_readiness']
        color = "🟢" if "GREEN" in readiness else "🟡" if "YELLOW" in readiness else "🔴"
        st.metric("Regulatory Status", f"{color} {readiness.split(' - ')[0]}")
    
    with col3:
        total_issues = validation_report['total_issues']
        st.metric("Total Issues", total_issues,
                 delta="Excellent" if total_issues == 0 else f"{total_issues} to resolve",
                 delta_color="normal" if total_issues == 0 else "inverse")
    
    with col4:
        critical_count = validation_report['issue_counts']['critical']
        st.metric("Critical Issues", critical_count,
                 delta="Protocol ready" if critical_count == 0 else "Must fix",
                 delta_color="normal" if critical_count == 0 else "inverse")
    
    # Issue summary
    st.subheader("📊 Issue Breakdown")
    
    issue_counts = validation_report['issue_counts']
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if issue_counts['critical'] > 0:
            st.error(f"🔴 {issue_counts['critical']} Critical")
        else:
            st.success("✅ No Critical Issues")
    
    with col2:
        if issue_counts['high'] > 0:
            st.warning(f"🟠 {issue_counts['high']} High Priority")
        else:
            st.success("✅ No High Priority Issues")
    
    with col3:
        if issue_counts['medium'] > 0:
            st.info(f"🟡 {issue_counts['medium']} Medium Priority")
        else:
            st.success("✅ No Medium Priority Issues")
    
    with col4:
        if issue_counts['low'] > 0:
            st.info(f"🔵 {issue_counts['low']} Low Priority")
        else:
            st.success("✅ No Low Priority Issues")
    
    # Detailed issues by category
    st.subheader("📋 Detailed Issues")
    
    issues_by_category = validation_report['issues_by_category']
    
    if not issues_by_category:
        st.success("🎉 No validation issues found! Protocol is ready for submission.")
        return
    
    # Create tabs for each category
    category_tabs = st.tabs(list(issues_by_category.keys()))
    
    for i, (category, issues) in enumerate(issues_by_category.items()):
        with category_tabs[i]:
            st.write(f"**{category} Issues ({len(issues)})**")
            
            for j, issue in enumerate(issues, 1):
                severity = issue['severity']
                
                # Color code by severity
                if severity == 'critical':
                    st.error(f"**Issue {j}: {issue['issue']}**")
                elif severity == 'high':
                    st.warning(f"**Issue {j}: {issue['issue']}**")
                elif severity == 'medium':
                    st.info(f"**Issue {j}: {issue['issue']}**")
                else:
                    st.write(f"**Issue {j}: {issue['issue']}**")
                
                # Show details
                with st.expander(f"Details for Issue {j}"):
                    st.write(f"**Location:** {issue['location']}")
                    st.write(f"**Fix Suggestion:** {issue['fix_suggestion']}")
                    st.write(f"**Regulatory Impact:** {issue['regulatory_impact']}")
                
                st.markdown("---")
    
    # Recommendations
    st.subheader("💡 Recommendations")
    
    recommendations = validation_report.get('recommendations', [])
    
    if recommendations:
        for i, rec in enumerate(recommendations, 1):
            st.write(f"{i}. {rec}")
    else:
        st.success("No specific recommendations - protocol validation passed!")
    
    # Action buttons
    st.subheader("🚀 Next Steps")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🔄 Re-run Validation", use_container_width=True):
            st.rerun()
    
    with col2:
        if issue_counts['critical'] == 0:
            if st.button("✅ Approve for Review", use_container_width=True):
                st.success("Protocol approved for expert review!")
        else:
            st.error("Fix critical issues before approval")
    
    with col3:
        if st.button("📋 Export Validation Report", use_container_width=True):
            # Generate validation report
            import json
            report_json = json.dumps(validation_report, indent=2, default=str)
            
            st.download_button(
                label="📥 Download Validation Report",
                data=report_json,
                file_name=f"validation_report_{st.session_state.get('protocol_id', 'unknown')}.json",
                mime="application/json"
            )

def render_validation_summary_card(validation_report: Dict[str, Any]):
    """Render compact validation summary card"""
    
    score = validation_report['overall_score']
    readiness = validation_report['regulatory_readiness']
    total_issues = validation_report['total_issues']
    
    # Determine card color
    if "GREEN" in readiness:
        card_color = "success"
    elif "YELLOW" in readiness:
        card_color = "warning"
    else:
        card_color = "error"
    
    if card_color == "success":
        st.success(f"✅ **Validation Passed** - Score: {score:.1%} - {total_issues} issues")
    elif card_color == "warning":
        st.warning(f"⚠️ **Needs Review** - Score: {score:.1%} - {total_issues} issues")
    else:
        st.error(f"❌ **Critical Issues** - Score: {score:.1%} - {total_issues} issues")

def render_regulatory_readiness_indicator(protocol):
    """Render regulatory readiness indicator"""
    
    from ..validation.protocol_validator import ProtocolValidator
    
    validator = ProtocolValidator()
    issues = validator.validate_protocol(protocol)
    report = validator.generate_validation_report(issues)
    
    # Simple indicator
    readiness = report['regulatory_readiness']
    
    if "GREEN" in readiness:
        st.success("🟢 Ready for Regulatory Submission")
    elif "YELLOW" in readiness:
        st.warning("🟡 Needs Minor Revisions")
    else:
        st.error("🔴 Critical Issues - Not Ready")
    
    return report