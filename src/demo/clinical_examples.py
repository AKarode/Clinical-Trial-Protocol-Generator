"""
Clinical Trial Demo Examples
Real-world clinical trial examples for demonstration
"""

class ClinicalTrialExamples:
    """Collection of realistic clinical trial examples"""
    
    @staticmethod
    def get_breast_cancer_example():
        """
        HER2-positive metastatic breast cancer trial
        Based on DESTINY-Breast03 design
        """
        return {
            'study_name': 'HER2+ Metastatic Breast Cancer Study',
            'description': 'Phase III randomized trial of trastuzumab deruxtecan vs trastuzumab emtansine',
            'data': {
                # Study Configuration
                'disease': 'HER2-positive metastatic breast cancer',
                'line_of_therapy': 'Second-line',
                'intervention': {
                    'inn_name': 'trastuzumab deruxtecan',
                    'dose': '5.4 mg/kg',
                    'route': 'Intravenous',
                    'schedule': 'Every 3 weeks'
                },
                
                # Study Design
                'design': {
                    'phase': 'Phase III',
                    'allocation': 'Randomized',
                    'blinding': 'Open-label',
                    'duration_months': 48
                },
                'stats': {
                    'alpha': 0.05,
                    'power': 0.90,
                    'effect_size': 0.72,  # HR for PFS from actual study
                    'dropout_rate': 0.15
                },
                
                # Budget & Monitoring
                'target_enrollment': 524,  # Actual DESTINY-Breast03 enrollment
                'monitoring': {
                    'dsmb_frequency': 'Quarterly',
                    'early_stop_rules': 'Futility analysis at 50% enrollment for PFS. Safety stopping rule if >20% treatment-related grade ≥3 ILD/pneumonitis. Efficacy boundary using O\'Brien-Fleming alpha spending function.'
                },
                'max_per_patient_cost': 85000,
                'geographic_scope': ['United States', 'European Union', 'Asia-Pacific', 'Canada']
            }
        }
    
    @staticmethod
    def get_lung_cancer_example():
        """
        Non-small cell lung cancer immunotherapy trial
        Based on KEYNOTE-189 design
        """
        return {
            'study_name': 'NSCLC First-line Immunotherapy Study',
            'description': 'Phase III trial of pembrolizumab plus chemotherapy vs chemotherapy alone',
            'data': {
                # Study Configuration
                'disease': 'Non-small cell lung cancer (nonsquamous)',
                'line_of_therapy': 'First-line',
                'intervention': {
                    'inn_name': 'pembrolizumab',
                    'dose': '200 mg',
                    'route': 'Intravenous',
                    'schedule': 'Every 3 weeks'
                },
                
                # Study Design
                'design': {
                    'phase': 'Phase III',
                    'allocation': 'Randomized',
                    'blinding': 'Double-blind',
                    'duration_months': 60
                },
                'stats': {
                    'alpha': 0.05,
                    'power': 0.85,
                    'effect_size': 0.49,  # HR for OS from KEYNOTE-189
                    'dropout_rate': 0.25
                },
                
                # Budget & Monitoring
                'target_enrollment': 616,
                'monitoring': {
                    'dsmb_frequency': 'Every 6 months',
                    'early_stop_rules': 'Interim analysis for efficacy at 75% of events. Futility analysis at 50% enrollment. Safety monitoring for immune-related adverse events >grade 3 in >10% of patients.'
                },
                'max_per_patient_cost': 120000,
                'geographic_scope': ['United States', 'European Union', 'Asia-Pacific', 'Latin America']
            }
        }
    
    @staticmethod
    def get_diabetes_example():
        """
        Type 2 diabetes cardiovascular outcomes trial
        Based on SUSTAIN-6 design
        """
        return {
            'study_name': 'T2DM Cardiovascular Outcomes Study',
            'description': 'Phase III trial of semaglutide vs placebo for cardiovascular outcomes',
            'data': {
                # Study Configuration
                'disease': 'Type 2 diabetes mellitus with high cardiovascular risk',
                'line_of_therapy': 'Add-on therapy',
                'intervention': {
                    'inn_name': 'semaglutide',
                    'dose': '0.5-1.0 mg',
                    'route': 'Subcutaneous',
                    'schedule': 'Once weekly'
                },
                
                # Study Design
                'design': {
                    'phase': 'Phase III',
                    'allocation': 'Randomized',
                    'blinding': 'Double-blind',
                    'duration_months': 104  # ~8.5 years median follow-up
                },
                'stats': {
                    'alpha': 0.05,
                    'power': 0.90,
                    'effect_size': 0.74,  # HR for MACE from SUSTAIN-6
                    'dropout_rate': 0.30
                },
                
                # Budget & Monitoring
                'target_enrollment': 3297,
                'monitoring': {
                    'dsmb_frequency': 'Semi-annually',
                    'early_stop_rules': 'Interim analysis for safety and efficacy at 50% of adjudicated MACE events. Futility analysis if conditional power <20%. Safety stopping for severe hypoglycemia rate >5% annually.'
                },
                'max_per_patient_cost': 45000,
                'geographic_scope': ['United States', 'European Union', 'Canada', 'Asia-Pacific']
            }
        }
    
    @staticmethod
    def get_all_examples():
        """Get all available clinical trial examples"""
        return {
            'breast_cancer': ClinicalTrialExamples.get_breast_cancer_example(),
            'lung_cancer': ClinicalTrialExamples.get_lung_cancer_example(),
            'diabetes': ClinicalTrialExamples.get_diabetes_example()
        }
    
    @staticmethod
    def get_example_names():
        """Get list of available example names"""
        examples = ClinicalTrialExamples.get_all_examples()
        return [(key, example['study_name']) for key, example in examples.items()]