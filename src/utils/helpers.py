"""
Helper utility functions for the Clinical Trial Protocol AI Designer
"""

import json
import os
import logging
from typing import Dict, List, Optional, Any, Union
from datetime import datetime, timedelta
import pandas as pd
from ..models.protocol import ClinicalProtocol
from ..models.debate import DebateResult

logger = logging.getLogger(__name__)

def export_to_json(protocol: Union[Dict[str, Any], ClinicalProtocol]) -> str:
    """Export protocol data to JSON format"""
    
    try:
        if isinstance(protocol, ClinicalProtocol):
            # Use Pydantic's model_dump for proper serialization
            protocol_data = protocol.model_dump()
        else:
            protocol_data = protocol
        
        # Custom JSON encoder for datetime objects
        def json_serializer(obj):
            if isinstance(obj, datetime):
                return obj.isoformat()
            elif hasattr(obj, 'model_dump'):
                return obj.model_dump()
            elif hasattr(obj, '__dict__'):
                return obj.__dict__
            else:
                return str(obj)
        
        json_data = json.dumps(protocol_data, indent=2, default=json_serializer, ensure_ascii=False)
        
        logger.info("Protocol successfully exported to JSON")
        return json_data
        
    except Exception as e:
        logger.error(f"Failed to export protocol to JSON: {str(e)}")
        return json.dumps({
            "error": "Export failed",
            "message": str(e),
            "timestamp": datetime.now().isoformat()
        }, indent=2)

def export_to_pdf(protocol: Union[Dict[str, Any], ClinicalProtocol]) -> bytes:
    """Export protocol data to PDF format (placeholder implementation)"""
    
    try:
        # Note: This is a simplified implementation
        # In a production system, you would use libraries like reportlab, weasyprint, or similar
        
        if isinstance(protocol, ClinicalProtocol):
            protocol_data = protocol.model_dump()
        else:
            protocol_data = protocol
        
        # Create a text-based PDF content (simplified)
        pdf_content = generate_protocol_pdf_content(protocol_data)
        
        # For now, return as UTF-8 encoded bytes
        # In production, this would be actual PDF bytes
        return pdf_content.encode('utf-8')
        
    except Exception as e:
        logger.error(f"Failed to export protocol to PDF: {str(e)}")
        error_content = f"PDF Export Error: {str(e)}\nTimestamp: {datetime.now().isoformat()}"
        return error_content.encode('utf-8')

def generate_protocol_pdf_content(protocol_data: Dict[str, Any]) -> str:
    """Generate PDF-formatted content for protocol"""
    
    content = f"""
CLINICAL TRIAL PROTOCOL
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

{'='*80}
PROTOCOL OVERVIEW
{'='*80}

Title: {protocol_data.get('title', 'Not specified')}
Protocol ID: {protocol_data.get('protocol_id', 'Not assigned')}
Phase: {protocol_data.get('phase', 'Not specified')}
Indication: {protocol_data.get('indication', 'Not specified')}
Target Enrollment: {protocol_data.get('target_enrollment', 'Not specified')}

{'='*80}
PRIMARY OBJECTIVES
{'='*80}

Primary Endpoint: {protocol_data.get('primary_endpoint', 'Not defined')}

{'='*80}
STUDY DESIGN
{'='*80}

Design Type: {protocol_data.get('study_type', 'Not specified')}
Randomized: {protocol_data.get('randomized', 'Not specified')}
Controlled: {protocol_data.get('controlled', 'Not specified')}
Blinding: {protocol_data.get('blinded', 'Not specified')}

{'='*80}
AI COLLABORATION SUMMARY
{'='*80}

This protocol was designed using advanced multi-agent AI collaboration.

"""
    
    # Add consensus scores if available
    if 'consensus_scores' in protocol_data:
        content += "\nCONSENSUS SCORES BY TOPIC:\n"
        content += "-" * 40 + "\n"
        for topic, score in protocol_data['consensus_scores'].items():
            content += f"{topic}: {score:.2f}\n"
    
    # Add design decisions if available
    if 'design_decisions' in protocol_data:
        content += f"\n{'='*80}\n"
        content += "KEY DESIGN DECISIONS\n"
        content += f"{'='*80}\n"
        
        for topic, decision_data in protocol_data['design_decisions'].items():
            content += f"\n{topic}:\n"
            content += "-" * len(topic) + "\n"
            
            if isinstance(decision_data, dict):
                consensus = decision_data.get('consensus_score', 'N/A')
                decision = decision_data.get('final_decision', 'No decision recorded')
                content += f"Consensus Score: {consensus}\n"
                content += f"Decision: {decision}\n"
            else:
                content += f"{str(decision_data)}\n"
    
    # Add quality metrics
    if any(key in protocol_data for key in ['average_consensus', 'amendment_risk_score', 'estimated_cost_savings']):
        content += f"\n{'='*80}\n"
        content += "QUALITY METRICS\n"
        content += f"{'='*80}\n"
        
        if 'average_consensus' in protocol_data:
            content += f"Average Consensus Score: {protocol_data['average_consensus']:.2f}\n"
        
        if 'amendment_risk_score' in protocol_data:
            content += f"Amendment Risk Score: {protocol_data['amendment_risk_score']:.2f}\n"
        
        if 'estimated_cost_savings' in protocol_data:
            savings = protocol_data['estimated_cost_savings']
            content += f"Estimated Cost Savings: ${savings:,.0f}\n"
    
    content += f"\n{'='*80}\n"
    content += "END OF PROTOCOL DOCUMENT\n"
    content += f"{'='*80}\n"
    
    return content

def validate_protocol_data(protocol_data: Dict[str, Any]) -> Dict[str, Any]:
    """Validate protocol data structure and completeness"""
    
    validation_result = {
        "is_valid": True,
        "errors": [],
        "warnings": [],
        "completeness_score": 0.0,
        "missing_fields": [],
        "field_analysis": {}
    }
    
    try:
        # Required fields for basic protocol
        required_fields = [
            'title', 'phase', 'indication', 'primary_endpoint'
        ]
        
        # Optional but recommended fields
        recommended_fields = [
            'target_enrollment', 'study_type', 'randomized', 'controlled'
        ]
        
        # Check required fields
        missing_required = []
        for field in required_fields:
            if field not in protocol_data or not protocol_data[field]:
                missing_required.append(field)
                validation_result["errors"].append(f"Required field '{field}' is missing or empty")
        
        validation_result["missing_fields"] = missing_required
        
        # Check recommended fields
        missing_recommended = []
        for field in recommended_fields:
            if field not in protocol_data or not protocol_data[field]:
                missing_recommended.append(field)
                validation_result["warnings"].append(f"Recommended field '{field}' is missing")
        
        # Calculate completeness score
        total_fields = len(required_fields) + len(recommended_fields)
        present_fields = total_fields - len(missing_required) - len(missing_recommended)
        validation_result["completeness_score"] = present_fields / total_fields
        
        # Specific field validations
        validation_result["field_analysis"] = analyze_protocol_fields(protocol_data)
        
        # Determine overall validity
        if missing_required:
            validation_result["is_valid"] = False
        
        logger.info(f"Protocol validation completed. Valid: {validation_result['is_valid']}, Completeness: {validation_result['completeness_score']:.2f}")
        
    except Exception as e:
        logger.error(f"Protocol validation failed: {str(e)}")
        validation_result["is_valid"] = False
        validation_result["errors"].append(f"Validation process failed: {str(e)}")
    
    return validation_result

def analyze_protocol_fields(protocol_data: Dict[str, Any]) -> Dict[str, Any]:
    """Analyze individual protocol fields for quality and completeness"""
    
    field_analysis = {}
    
    # Analyze title
    title = protocol_data.get('title', '')
    field_analysis['title'] = {
        "present": bool(title),
        "length": len(title),
        "quality": "good" if len(title) > 20 else "needs_improvement" if len(title) > 5 else "poor"
    }
    
    # Analyze phase
    phase = protocol_data.get('phase', '')
    valid_phases = ['Phase I', 'Phase II', 'Phase III', 'Phase IV']
    field_analysis['phase'] = {
        "present": bool(phase),
        "valid": phase in valid_phases,
        "value": phase
    }
    
    # Analyze indication
    indication = protocol_data.get('indication', '')
    field_analysis['indication'] = {
        "present": bool(indication),
        "length": len(indication),
        "quality": "good" if len(indication) > 10 else "needs_improvement" if len(indication) > 3 else "poor"
    }
    
    # Analyze target enrollment
    enrollment = protocol_data.get('target_enrollment')
    if enrollment is not None:
        try:
            enrollment_num = int(enrollment)
            field_analysis['target_enrollment'] = {
                "present": True,
                "numeric": True,
                "value": enrollment_num,
                "reasonable": 10 <= enrollment_num <= 10000
            }
        except (ValueError, TypeError):
            field_analysis['target_enrollment'] = {
                "present": True,
                "numeric": False,
                "error": "Not a valid number"
            }
    else:
        field_analysis['target_enrollment'] = {"present": False}
    
    # Analyze consensus scores if present
    if 'consensus_scores' in protocol_data:
        consensus_scores = protocol_data['consensus_scores']
        if consensus_scores:
            avg_consensus = sum(consensus_scores.values()) / len(consensus_scores)
            field_analysis['consensus_scores'] = {
                "present": True,
                "count": len(consensus_scores),
                "average": avg_consensus,
                "quality": "excellent" if avg_consensus >= 0.8 else "good" if avg_consensus >= 0.7 else "needs_improvement"
            }
    
    return field_analysis

def format_currency(amount: Union[int, float], currency: str = "USD") -> str:
    """Format currency amounts for display"""
    
    try:
        if currency == "USD":
            if amount >= 1_000_000:
                return f"${amount/1_000_000:.1f}M"
            elif amount >= 1_000:
                return f"${amount/1_000:.0f}K"
            else:
                return f"${amount:,.0f}"
        else:
            return f"{amount:,.2f} {currency}"
    except (TypeError, ValueError):
        return f"Invalid amount: {amount}"

def format_duration(months: Union[int, float]) -> str:
    """Format duration in months to human-readable format"""
    
    try:
        months = float(months)
        
        if months < 1:
            weeks = months * 4.33
            return f"{weeks:.1f} weeks"
        elif months < 12:
            return f"{months:.1f} months"
        else:
            years = months / 12
            remaining_months = months % 12
            if remaining_months < 1:
                return f"{years:.1f} years"
            else:
                return f"{int(years)} years, {remaining_months:.0f} months"
    except (TypeError, ValueError):
        return f"Invalid duration: {months}"

def calculate_metrics(protocol_data: Dict[str, Any]) -> Dict[str, Any]:
    """Calculate derived metrics from protocol data"""
    
    metrics = {
        "calculated_at": datetime.now().isoformat(),
        "basic_metrics": {},
        "quality_metrics": {},
        "risk_metrics": {},
        "financial_metrics": {}
    }
    
    try:
        # Basic metrics
        metrics["basic_metrics"] = {
            "has_primary_endpoint": bool(protocol_data.get('primary_endpoint')),
            "has_target_enrollment": bool(protocol_data.get('target_enrollment')),
            "protocol_completeness": calculate_completeness_percentage(protocol_data),
            "estimated_complexity": estimate_protocol_complexity(protocol_data)
        }
        
        # Quality metrics
        if 'consensus_scores' in protocol_data and protocol_data['consensus_scores']:
            consensus_scores = list(protocol_data['consensus_scores'].values())
            metrics["quality_metrics"] = {
                "average_consensus": sum(consensus_scores) / len(consensus_scores),
                "min_consensus": min(consensus_scores),
                "max_consensus": max(consensus_scores),
                "consensus_variance": calculate_variance(consensus_scores),
                "high_consensus_topics": len([s for s in consensus_scores if s >= 0.8])
            }
        
        # Risk metrics
        amendment_risk = protocol_data.get('amendment_risk_score', 0.5)
        metrics["risk_metrics"] = {
            "amendment_risk_score": amendment_risk,
            "amendment_risk_category": categorize_risk(amendment_risk),
            "estimated_amendments_prevented": calculate_amendments_prevented(protocol_data),
            "overall_risk_level": calculate_overall_risk(protocol_data)
        }
        
        # Financial metrics
        if 'estimated_cost_savings' in protocol_data:
            cost_savings = protocol_data['estimated_cost_savings']
            metrics["financial_metrics"] = {
                "estimated_cost_savings": cost_savings,
                "cost_savings_category": categorize_savings(cost_savings),
                "roi_estimate": calculate_roi_estimate(cost_savings),
                "cost_per_patient_saved": calculate_cost_per_patient_saved(protocol_data)
            }
        
        logger.info("Protocol metrics calculated successfully")
        
    except Exception as e:
        logger.error(f"Failed to calculate metrics: {str(e)}")
        metrics["error"] = str(e)
    
    return metrics

def calculate_completeness_percentage(protocol_data: Dict[str, Any]) -> float:
    """Calculate protocol completeness as a percentage"""
    
    essential_fields = [
        'title', 'phase', 'indication', 'primary_endpoint', 'target_enrollment',
        'study_type', 'randomized', 'controlled'
    ]
    
    present_fields = sum(1 for field in essential_fields 
                        if field in protocol_data and protocol_data[field])
    
    return (present_fields / len(essential_fields)) * 100

def estimate_protocol_complexity(protocol_data: Dict[str, Any]) -> str:
    """Estimate protocol complexity based on various factors"""
    
    complexity_score = 0
    
    # Phase complexity
    phase = protocol_data.get('phase', '')
    if phase == 'Phase III':
        complexity_score += 3
    elif phase == 'Phase II':
        complexity_score += 2
    elif phase == 'Phase I':
        complexity_score += 1
    
    # Enrollment complexity
    enrollment = protocol_data.get('target_enrollment', 0)
    try:
        enrollment_num = int(enrollment)
        if enrollment_num > 1000:
            complexity_score += 3
        elif enrollment_num > 300:
            complexity_score += 2
        elif enrollment_num > 50:
            complexity_score += 1
    except (ValueError, TypeError):
        pass
    
    # Design complexity
    if protocol_data.get('randomized'):
        complexity_score += 1
    if protocol_data.get('controlled'):
        complexity_score += 1
    if protocol_data.get('blinded') in ['Double-blind', 'Triple-blind']:
        complexity_score += 1
    
    # Categorize complexity
    if complexity_score <= 3:
        return "Low"
    elif complexity_score <= 6:
        return "Medium"
    else:
        return "High"

def calculate_variance(values: List[float]) -> float:
    """Calculate variance of a list of values"""
    
    if not values:
        return 0.0
    
    mean = sum(values) / len(values)
    variance = sum((x - mean) ** 2 for x in values) / len(values)
    return variance

def categorize_risk(risk_score: float) -> str:
    """Categorize risk score into descriptive categories"""
    
    if risk_score <= 0.3:
        return "Low Risk"
    elif risk_score <= 0.6:
        return "Medium Risk"
    else:
        return "High Risk"

def calculate_amendments_prevented(protocol_data: Dict[str, Any]) -> int:
    """Calculate estimated number of amendments prevented"""
    
    # Base amendment rate without AI assistance
    base_amendments = 4.2  # Industry average
    
    # Get consensus score
    consensus_scores = protocol_data.get('consensus_scores', {})
    if consensus_scores:
        avg_consensus = sum(consensus_scores.values()) / len(consensus_scores)
        # Higher consensus leads to more amendments prevented
        reduction_factor = avg_consensus * 0.73  # Up to 73% reduction
        amendments_prevented = base_amendments * reduction_factor
        return round(amendments_prevented)
    
    return 2  # Default estimate

def calculate_overall_risk(protocol_data: Dict[str, Any]) -> float:
    """Calculate overall protocol risk score"""
    
    risk_factors = []
    
    # Amendment risk
    amendment_risk = protocol_data.get('amendment_risk_score', 0.5)
    risk_factors.append(amendment_risk)
    
    # Consensus risk (inverse of consensus)
    consensus_scores = protocol_data.get('consensus_scores', {})
    if consensus_scores:
        avg_consensus = sum(consensus_scores.values()) / len(consensus_scores)
        consensus_risk = 1.0 - avg_consensus
        risk_factors.append(consensus_risk)
    
    # Completeness risk
    completeness = calculate_completeness_percentage(protocol_data) / 100
    completeness_risk = 1.0 - completeness
    risk_factors.append(completeness_risk)
    
    # Calculate weighted average
    if risk_factors:
        return sum(risk_factors) / len(risk_factors)
    else:
        return 0.5  # Default moderate risk

def categorize_savings(cost_savings: Union[int, float]) -> str:
    """Categorize cost savings into descriptive categories"""
    
    try:
        savings = float(cost_savings)
        
        if savings >= 2_000_000:
            return "Excellent Savings"
        elif savings >= 1_000_000:
            return "High Savings"
        elif savings >= 500_000:
            return "Moderate Savings"
        elif savings >= 100_000:
            return "Low Savings"
        else:
            return "Minimal Savings"
    except (TypeError, ValueError):
        return "Unknown"

def calculate_roi_estimate(cost_savings: Union[int, float]) -> float:
    """Calculate ROI estimate based on cost savings"""
    
    try:
        savings = float(cost_savings)
        # Assume AI system cost of $100,000
        ai_system_cost = 100_000
        roi = savings / ai_system_cost if ai_system_cost > 0 else 0
        return round(roi, 1)
    except (TypeError, ValueError):
        return 0.0

def calculate_cost_per_patient_saved(protocol_data: Dict[str, Any]) -> float:
    """Calculate cost savings per patient"""
    
    try:
        cost_savings = float(protocol_data.get('estimated_cost_savings', 0))
        target_enrollment = float(protocol_data.get('target_enrollment', 1))
        
        if target_enrollment > 0:
            return round(cost_savings / target_enrollment, 2)
        else:
            return 0.0
    except (TypeError, ValueError):
        return 0.0

def generate_protocol_summary(protocol_data: Dict[str, Any]) -> str:
    """Generate a human-readable protocol summary"""
    
    summary = f"""
PROTOCOL SUMMARY
===============

Title: {protocol_data.get('title', 'Not specified')}
Phase: {protocol_data.get('phase', 'Not specified')}
Indication: {protocol_data.get('indication', 'Not specified')}
Target Enrollment: {protocol_data.get('target_enrollment', 'Not specified')}

DESIGN CHARACTERISTICS
=====================
Study Type: {protocol_data.get('study_type', 'Not specified')}
Randomized: {protocol_data.get('randomized', 'Not specified')}
Controlled: {protocol_data.get('controlled', 'Not specified')}
Blinding: {protocol_data.get('blinded', 'Not specified')}

AI COLLABORATION RESULTS
========================
"""
    
    # Add consensus information
    if 'consensus_scores' in protocol_data and protocol_data['consensus_scores']:
        consensus_scores = protocol_data['consensus_scores']
        avg_consensus = sum(consensus_scores.values()) / len(consensus_scores)
        summary += f"Average Consensus Score: {avg_consensus:.2f}\n"
        summary += f"Number of Debates: {len(consensus_scores)}\n"
    
    # Add quality metrics
    if 'estimated_cost_savings' in protocol_data:
        savings = protocol_data['estimated_cost_savings']
        summary += f"Estimated Cost Savings: {format_currency(savings)}\n"
    
    if 'amendment_risk_score' in protocol_data:
        risk = protocol_data['amendment_risk_score']
        summary += f"Amendment Risk Score: {risk:.2f}\n"
    
    summary += f"\nGenerated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    
    return summary

def create_debate_export(debate_history: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Create structured export of debate history"""
    
    export_data = {
        "export_metadata": {
            "created_at": datetime.now().isoformat(),
            "total_debates": len(debate_history),
            "export_version": "1.0"
        },
        "debate_summary": {
            "total_debates": len(debate_history),
            "average_consensus": 0.0,
            "total_arguments": 0,
            "unique_participants": set(),
            "debate_topics": []
        },
        "debates": []
    }
    
    total_consensus = 0.0
    total_arguments = 0
    
    for debate in debate_history:
        # Process individual debate
        debate_export = {
            "topic": debate.get('topic', 'Unknown'),
            "timestamp": debate.get('timestamp', datetime.now().isoformat()),
            "consensus_score": debate.get('consensus_score', 0.0),
            "arguments": debate.get('arguments', []),
            "final_decision": debate.get('final_decision', '')
        }
        
        export_data["debates"].append(debate_export)
        
        # Update summary statistics
        export_data["debate_summary"]["debate_topics"].append(debate.get('topic', 'Unknown'))
        total_consensus += debate.get('consensus_score', 0.0)
        
        if 'arguments' in debate:
            total_arguments += len(debate['arguments'])
            for arg in debate['arguments']:
                participant = arg.get('agent_role', arg.get('agent_id', 'Unknown'))
                export_data["debate_summary"]["unique_participants"].add(participant)
    
    # Calculate final summary statistics
    if len(debate_history) > 0:
        export_data["debate_summary"]["average_consensus"] = total_consensus / len(debate_history)
    
    export_data["debate_summary"]["total_arguments"] = total_arguments
    export_data["debate_summary"]["unique_participants"] = list(export_data["debate_summary"]["unique_participants"])
    
    return export_data

def sanitize_filename(filename: str) -> str:
    """Sanitize filename for safe file system usage"""
    
    import re
    
    # Remove or replace invalid characters
    sanitized = re.sub(r'[<>:"/\\|?*]', '_', filename)
    
    # Remove leading/trailing spaces and dots
    sanitized = sanitized.strip(' .')
    
    # Limit length
    if len(sanitized) > 200:
        sanitized = sanitized[:200]
    
    # Ensure not empty
    if not sanitized:
        sanitized = "protocol_export"
    
    return sanitized

def create_backup_data(protocol_data: Dict[str, Any], debate_history: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Create comprehensive backup of all system data"""
    
    backup_data = {
        "backup_metadata": {
            "created_at": datetime.now().isoformat(),
            "version": "1.0",
            "system": "Clinical Trial Protocol AI Designer"
        },
        "protocol_data": protocol_data,
        "debate_history": debate_history,
        "calculated_metrics": calculate_metrics(protocol_data),
        "validation_results": validate_protocol_data(protocol_data)
    }
    
    return backup_data

def restore_from_backup(backup_data: Dict[str, Any]) -> tuple[Dict[str, Any], List[Dict[str, Any]]]:
    """Restore protocol and debate data from backup"""
    
    try:
        protocol_data = backup_data.get('protocol_data', {})
        debate_history = backup_data.get('debate_history', [])
        
        # Validate restored data
        validation = validate_protocol_data(protocol_data)
        if not validation['is_valid']:
            logger.warning("Restored protocol data has validation issues")
        
        logger.info("Successfully restored data from backup")
        return protocol_data, debate_history
        
    except Exception as e:
        logger.error(f"Failed to restore from backup: {str(e)}")
        return {}, []
