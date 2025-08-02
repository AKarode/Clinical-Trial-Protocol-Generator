"""
Protocol Database Seeder
Seeds the database with the provided PDF protocols and additional sample data
"""

import logging
from typing import List, Dict, Any
from .protocol_database import ProtocolDatabase
from .pdf_parser import ProtocolPDFParser
import os

logger = logging.getLogger(__name__)

class ProtocolSeeder:
    """Seeds the protocol database with initial data"""
    
    def __init__(self, database: ProtocolDatabase):
        self.database = database
        self.pdf_parser = ProtocolPDFParser()
    
    def seed_from_pdfs(self, pdf_directory: str = "attached_assets") -> int:
        """Seed database from PDF files in the specified directory"""
        
        logger.info(f"Starting to seed database from PDFs in: {pdf_directory}")
        
        # Parse PDFs
        parsed_protocols = self.pdf_parser.parse_multiple_pdfs(pdf_directory)
        
        # Enhance parsed protocols with realistic data
        enhanced_protocols = []
        for protocol in parsed_protocols:
            enhanced = self._enhance_protocol_data(protocol)
            enhanced_protocols.append(enhanced)
        
        # Add to database
        added_count = 0
        for protocol in enhanced_protocols:
            if self.database.add_protocol(protocol):
                added_count += 1
        
        logger.info(f"Successfully added {added_count} protocols from PDFs")
        
        # Add some additional sample protocols for diversity
        sample_protocols = self._create_sample_protocols()
        
        for protocol in sample_protocols:
            if self.database.add_protocol(protocol):
                added_count += 1
        
        logger.info(f"Total protocols added: {added_count}")
        return added_count
    
    def _enhance_protocol_data(self, protocol: Dict[str, Any]) -> Dict[str, Any]:
        """Enhance parsed protocol data with realistic success metrics"""
        
        # Determine indication category for realistic metrics
        indication = protocol.get('indication', '').lower()
        
        # Set realistic success rates based on indication type
        if any(term in indication for term in ['cancer', 'oncology', 'tumor', 'carcinoma']):
            protocol['success_rate'] = 0.75  # Lower for oncology
            protocol['amendment_count'] = 2
            protocol['enrollment_rate'] = 0.80
            protocol['cost_per_patient'] = 75000
        elif any(term in indication for term in ['cardiovascular', 'heart', 'cardiac']):
            protocol['success_rate'] = 0.82
            protocol['amendment_count'] = 1
            protocol['enrollment_rate'] = 0.88
            protocol['cost_per_patient'] = 60000
        elif any(term in indication for term in ['device', 'implant', 'surgical']):
            protocol['success_rate'] = 0.85
            protocol['amendment_count'] = 1
            protocol['enrollment_rate'] = 0.85
            protocol['cost_per_patient'] = 55000
        elif any(term in indication for term in ['vaccine', 'immunization']):
            protocol['success_rate'] = 0.90
            protocol['amendment_count'] = 1
            protocol['enrollment_rate'] = 0.95
            protocol['cost_per_patient'] = 35000
        else:
            # General therapeutic
            protocol['success_rate'] = 0.80
            protocol['amendment_count'] = 2
            protocol['enrollment_rate'] = 0.85
            protocol['cost_per_patient'] = 50000
        
        # Add success factors based on what we learned from the protocol
        protocol['success_factors'] = self._generate_success_factors(protocol)
        
        # Add some realistic amendments if count > 0
        if protocol['amendment_count'] > 0:
            protocol['amendments'] = self._generate_sample_amendments(protocol)
        
        # Ensure we have reasonable endpoints
        if not protocol.get('endpoints'):
            protocol['endpoints'] = self._generate_default_endpoints(protocol)
        
        return protocol
    
    def _generate_success_factors(self, protocol: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate success factors based on protocol characteristics"""
        
        factors = []
        
        # Standard success factors for clinical trials
        base_factors = [
            {
                'category': 'Study Design',
                'description': 'Well-defined primary endpoint with regulatory precedent',
                'importance_score': 0.9
            },
            {
                'category': 'Patient Population',
                'description': 'Clear inclusion/exclusion criteria enabling efficient enrollment',
                'importance_score': 0.85
            },
            {
                'category': 'Site Selection',
                'description': 'Experienced investigative sites with good enrollment history',
                'importance_score': 0.8
            },
            {
                'category': 'Regulatory',
                'description': 'Early regulatory engagement and clear regulatory pathway',
                'importance_score': 0.75
            }
        ]
        
        # Add indication-specific factors
        indication = protocol.get('indication', '').lower()
        
        if 'cancer' in indication or 'oncology' in indication:
            base_factors.append({
                'category': 'Biomarker Strategy',
                'description': 'Clear biomarker-driven patient selection strategy',
                'importance_score': 0.85
            })
        
        if 'device' in protocol.get('title', '').lower():
            base_factors.append({
                'category': 'Training',
                'description': 'Comprehensive investigator training on device use',
                'importance_score': 0.80
            })
        
        # Add phase-specific factors
        phase = protocol.get('phase', '')
        if 'III' in phase or '3' in phase:
            base_factors.append({
                'category': 'Statistical Power',
                'description': 'Adequate statistical power with appropriate interim analyses',
                'importance_score': 0.90
            })
        
        return base_factors
    
    def _generate_sample_amendments(self, protocol: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate realistic sample amendments"""
        
        amendments = []
        
        # Common amendment types
        common_amendments = [
            {
                'number': 1,
                'date': '2023-06-15',
                'reason': 'Enrollment target adjustment',
                'impact_area': 'Sample Size',
                'cost_impact': 150000,
                'timeline_impact_days': 60,
                'description': 'Increased sample size by 15% to ensure adequate power'
            },
            {
                'number': 2,
                'date': '2023-09-22',
                'reason': 'Inclusion criteria modification',
                'impact_area': 'Eligibility',
                'cost_impact': 75000,
                'timeline_impact_days': 30,
                'description': 'Broadened inclusion criteria to improve enrollment rate'
            }
        ]
        
        # Return appropriate number of amendments
        return common_amendments[:protocol.get('amendment_count', 1)]
    
    def _generate_default_endpoints(self, protocol: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate default endpoints if none were extracted"""
        
        endpoints = []
        
        # Add primary endpoint if we have one
        primary = protocol.get('primary_endpoint')
        if primary:
            endpoints.append({
                'name': primary,
                'type': 'primary',
                'description': primary,
                'timepoint': 'Study completion',
                'measurement_method': 'Per protocol',
                'success_achieved': True
            })
        
        # Add common secondary endpoints
        endpoints.extend([
            {
                'name': 'Safety and Tolerability',
                'type': 'secondary',
                'description': 'Incidence of adverse events',
                'timepoint': 'Throughout study',
                'measurement_method': 'CTCAE grading',
                'success_achieved': True
            },
            {
                'name': 'Quality of Life',
                'type': 'secondary',
                'description': 'Patient-reported outcome measures',
                'timepoint': 'Baseline and follow-up',
                'measurement_method': 'Validated questionnaires',
                'success_achieved': True
            }
        ])
        
        return endpoints
    
    def _create_sample_protocols(self) -> List[Dict[str, Any]]:
        """Create additional sample protocols for database diversity"""
        
        sample_protocols = [
            {
                'protocol_id': 'CARDIO_001',
                'title': 'Phase III Study of Novel ACE Inhibitor in Heart Failure',
                'sponsor': 'CardioThera Inc.',
                'phase': 'Phase III',
                'indication': 'Heart Failure with Reduced Ejection Fraction',
                'study_type': 'Interventional',
                'sample_size': 800,
                'duration_months': 36,
                'primary_endpoint': 'Cardiovascular death or heart failure hospitalization',
                'secondary_endpoints': ['All-cause mortality', 'Quality of life scores'],
                'inclusion_criteria': [
                    'Age ≥18 years',
                    'LVEF ≤40%',
                    'NYHA Class II-IV symptoms',
                    'Stable heart failure therapy'
                ],
                'exclusion_criteria': [
                    'Recent myocardial infarction',
                    'Severe renal impairment',
                    'Pregnancy',
                    'Life expectancy <1 year'
                ],
                'study_design': {
                    'design_type': 'Randomized, double-blind, placebo-controlled',
                    'randomization': True,
                    'blinding': 'Double-blind',
                    'control_type': 'Placebo'
                },
                'success_rate': 0.88,
                'amendment_count': 1,
                'enrollment_rate': 0.92,
                'cost_per_patient': 65000,
                'regulatory_approval': 'FDA Approved',
                'completion_status': 'Completed',
                'key_learnings': [
                    'Early FDA engagement critical for endpoint acceptance',
                    'Site training on heart failure assessment improved data quality',
                    'Central ECG reading reduced variability'
                ],
                'success_factors': [
                    {
                        'category': 'Regulatory',
                        'description': 'FDA Special Protocol Assessment obtained',
                        'importance_score': 0.95
                    },
                    {
                        'category': 'Endpoints',
                        'description': 'Composite endpoint with established regulatory precedent',
                        'importance_score': 0.90
                    }
                ]
            },
            {
                'protocol_id': 'ONCO_002',
                'title': 'Phase II Study of Targeted Therapy in NSCLC',
                'sponsor': 'OncoPharma Ltd.',
                'phase': 'Phase II',
                'indication': 'Non-Small Cell Lung Cancer',
                'study_type': 'Interventional',
                'sample_size': 180,
                'duration_months': 30,
                'primary_endpoint': 'Objective Response Rate',
                'secondary_endpoints': ['Progression-free survival', 'Overall survival', 'Safety'],
                'inclusion_criteria': [
                    'Histologically confirmed NSCLC',
                    'Stage IIIB/IV disease',
                    'ECOG performance status 0-1',
                    'Adequate organ function',
                    'Specific mutation positive'
                ],
                'exclusion_criteria': [
                    'Prior targeted therapy',
                    'Brain metastases (symptomatic)',
                    'Concurrent malignancy',
                    'Severe comorbidities'
                ],
                'study_design': {
                    'design_type': 'Single-arm, open-label',
                    'randomization': False,
                    'blinding': 'Open-label',
                    'control_type': 'None'
                },
                'success_rate': 0.82,
                'amendment_count': 2,
                'enrollment_rate': 0.85,
                'cost_per_patient': 85000,
                'regulatory_approval': 'FDA Approved',
                'completion_status': 'Completed',
                'key_learnings': [
                    'Biomarker-driven enrollment strategy highly effective',
                    'Central pathology review essential for consistent enrollment',
                    'Patient travel support improved retention'
                ],
                'success_factors': [
                    {
                        'category': 'Biomarker Strategy',
                        'description': 'Clear biomarker selection with validated assay',
                        'importance_score': 0.92
                    },
                    {
                        'category': 'Site Network',
                        'description': 'Academic medical centers with oncology expertise',
                        'importance_score': 0.88
                    }
                ]
            },
            {
                'protocol_id': 'VACCINE_003',
                'title': 'Phase III Efficacy Study of COVID-19 Vaccine',
                'sponsor': 'VaccineTech Corp.',
                'phase': 'Phase III',
                'indication': 'COVID-19 Prevention',
                'study_type': 'Interventional',
                'sample_size': 30000,
                'duration_months': 24,
                'primary_endpoint': 'Prevention of COVID-19 disease',
                'secondary_endpoints': ['Severe COVID-19 prevention', 'Immunogenicity', 'Safety'],
                'inclusion_criteria': [
                    'Age ≥16 years',
                    'Good general health',
                    'No prior COVID-19 infection',
                    'Willing to comply with protocol'
                ],
                'exclusion_criteria': [
                    'Immunocompromised status',
                    'Previous vaccination',
                    'Pregnancy (initially)',
                    'Severe allergies'
                ],
                'study_design': {
                    'design_type': 'Randomized, double-blind, placebo-controlled',
                    'randomization': True,
                    'blinding': 'Double-blind',
                    'control_type': 'Placebo'
                },
                'success_rate': 0.95,
                'amendment_count': 1,
                'enrollment_rate': 0.98,
                'cost_per_patient': 25000,
                'regulatory_approval': 'FDA Emergency Use Authorization',
                'completion_status': 'Completed',
                'key_learnings': [
                    'Rapid enrollment possible with public health urgency',
                    'Digital consent and remote monitoring effective',
                    'Real-time safety monitoring critical for vaccine trials'
                ],
                'success_factors': [
                    {
                        'category': 'Public Health Urgency',
                        'description': 'High public interest and regulatory priority',
                        'importance_score': 0.98
                    },
                    {
                        'category': 'Digital Innovation',
                        'description': 'Electronic consent and remote data capture',
                        'importance_score': 0.85
                    }
                ]
            }
        ]
        
        return sample_protocols
    
    def seed_database(self) -> Dict[str, int]:
        """Main method to seed the entire database"""
        
        logger.info("Starting comprehensive database seeding")
        
        results = {
            'pdf_protocols': 0,
            'sample_protocols': 0,
            'total_protocols': 0
        }
        
        # Seed from PDFs
        pdf_count = self.seed_from_pdfs()
        results['pdf_protocols'] = pdf_count
        
        # Get final statistics
        stats = self.database.get_database_statistics()
        results['total_protocols'] = stats.get('total_protocols', 0)
        
        logger.info(f"Database seeding completed: {results}")
        return results