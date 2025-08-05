"""
Progressive Wizard UI Component
4-step flow with JSONSchema validation gates
"""

import streamlit as st
import json
from typing import Dict, List, Any, Optional
from jsonschema import validate, ValidationError
from datetime import datetime

class ProgressiveWizard:
    """4-step progressive wizard with validation gates"""
    
    def __init__(self):
        self.steps = [
            {"name": "Config", "key": "config", "title": "📋 Study Configuration"},
            {"name": "Design", "key": "design", "title": "🔬 Study Design"},
            {"name": "Budget", "key": "budget", "title": "💰 Budget & Timeline"},
            {"name": "Review", "key": "review", "title": "📊 Review & Generate"}
        ]
        
        self.schema = self._get_validation_schema()
        
        # Initialize session state
        if 'wizard_step' not in st.session_state:
            st.session_state.wizard_step = 0
        if 'wizard_data' not in st.session_state:
            st.session_state.wizard_data = {}
        
        # Add demo data option
        self._add_demo_data_option()
    
    def render(self):
        """Render the progressive wizard UI"""
        
        # Demo data banner
        self.render_demo_banner()
        
        # Progress indicator
        self._render_progress_bar()
        
        # Current step content
        current_step = self.steps[st.session_state.wizard_step]
        
        st.header(current_step["title"])
        
        # Render step content
        if current_step["key"] == "config":
            self._render_config_step()
        elif current_step["key"] == "design":
            self._render_design_step()
        elif current_step["key"] == "budget":
            self._render_budget_step()
        elif current_step["key"] == "review":
            self._render_review_step()
        
        # Navigation buttons
        self._render_navigation()
    
    def _render_progress_bar(self):
        """Render progress indicator"""
        
        cols = st.columns(len(self.steps))
        
        for i, step in enumerate(self.steps):
            with cols[i]:
                if i < st.session_state.wizard_step:
                    st.success(f"✅ {step['name']}")
                elif i == st.session_state.wizard_step:
                    st.info(f"▶️ {step['name']}")
                else:
                    st.write(f"⏳ {step['name']}")
        
        st.markdown("---")
    
    def _render_config_step(self):
        """Step 1: Study Configuration"""
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Disease & Indication")
            
            disease = st.text_input(
                "Primary Indication*",
                value=st.session_state.wizard_data.get('disease', ''),
                help="❓ Specific disease or condition being studied (minimum 5 characters)",
                placeholder="e.g., Non-Small Cell Lung Cancer"
            )
            
            line_of_therapy = st.selectbox(
                "Line of Therapy*",
                ["First-line", "Second-line", "Third-line", "Fourth-line or later"],
                index=0 if not st.session_state.wizard_data.get('line_of_therapy') else 
                      ["First-line", "Second-line", "Third-line", "Fourth-line or later"].index(
                          st.session_state.wizard_data.get('line_of_therapy', 'First-line')
                      ),
                help="❓ Treatment sequence for this indication"
            )
        
        with col2:
            st.subheader("Intervention Details")
            
            inn_name = st.text_input(
                "INN/Generic Name*",
                value=st.session_state.wizard_data.get('intervention', {}).get('inn_name', ''),
                help="❓ International Nonproprietary Name or generic drug name",
                placeholder="e.g., pembrolizumab"
            )
            
            col2a, col2b = st.columns(2)
            with col2a:
                dose = st.text_input(
                    "Dose*",
                    value=st.session_state.wizard_data.get('intervention', {}).get('dose', ''),
                    help="❓ Specific dose with units",
                    placeholder="e.g., 200 mg"
                )
            
            with col2b:
                route = st.selectbox(
                    "Route*",
                    ["Intravenous", "Oral", "Subcutaneous", "Intramuscular", "Topical", "Other"],
                    index=0 if not st.session_state.wizard_data.get('intervention', {}).get('route') else
                          ["Intravenous", "Oral", "Subcutaneous", "Intramuscular", "Topical", "Other"].index(
                              st.session_state.wizard_data.get('intervention', {}).get('route', 'Intravenous')
                          ),
                    help="❓ Route of administration"
                )
            
            schedule = st.text_input(
                "Schedule*",
                value=st.session_state.wizard_data.get('intervention', {}).get('schedule', ''),
                help="❓ Dosing frequency and schedule",
                placeholder="e.g., Every 3 weeks"
            )
        
        # Validation and data storage
        config_data = {
            'disease': disease,
            'line_of_therapy': line_of_therapy,
            'intervention': {
                'inn_name': inn_name,
                'dose': dose,
                'route': route,
                'schedule': schedule
            }
        }
        
        # Update session state
        st.session_state.wizard_data.update(config_data)
        
        # Validate current step
        is_valid, errors = self._validate_step('config', config_data)
        
        if not is_valid:
            st.error("Please complete all required fields:")
            for error in errors:
                st.write(f"• {error}")
        
        return is_valid
    
    def _render_design_step(self):
        """Step 2: Study Design"""
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Study Parameters")
            
            phase = st.selectbox(
                "Study Phase*",
                ["Phase I", "Phase I/II", "Phase II", "Phase II/III", "Phase III", "Phase IV"],
                index=2 if not st.session_state.wizard_data.get('design', {}).get('phase') else
                      ["Phase I", "Phase I/II", "Phase II", "Phase II/III", "Phase III", "Phase IV"].index(
                          st.session_state.wizard_data.get('design', {}).get('phase', 'Phase II')
                      ),
                help="❓ Clinical trial phase"
            )
            
            allocation = st.selectbox(
                "Allocation*",
                ["Randomized", "Non-Randomized"],
                index=0 if not st.session_state.wizard_data.get('design', {}).get('allocation') else
                      ["Randomized", "Non-Randomized"].index(
                          st.session_state.wizard_data.get('design', {}).get('allocation', 'Randomized')
                      ),
                help="❓ How participants are assigned to groups"
            )
            
            blinding = st.selectbox(
                "Blinding*",
                ["Double-blind", "Single-blind", "Open-label"],
                index=0 if not st.session_state.wizard_data.get('design', {}).get('blinding') else
                      ["Double-blind", "Single-blind", "Open-label"].index(
                          st.session_state.wizard_data.get('design', {}).get('blinding', 'Double-blind')
                      ),
                help="❓ Level of blinding in the study"
            )
        
        with col2:
            st.subheader("Timeline & Statistics")
            
            duration_months = st.number_input(
                "Study Duration (months)*",
                min_value=6,
                max_value=120,
                value=st.session_state.wizard_data.get('design', {}).get('duration_months', 36),
                help="❓ Total study duration including follow-up"
            )
            
            col2a, col2b = st.columns(2)
            with col2a:
                alpha = st.selectbox(
                    "Alpha Level*",
                    [0.05, 0.01],
                    index=0 if st.session_state.wizard_data.get('stats', {}).get('alpha', 0.05) == 0.05 else 1,
                    help="❓ Type I error rate"
                )
            
            with col2b:
                power = st.selectbox(
                    "Statistical Power*",
                    [0.80, 0.90],
                    index=0 if st.session_state.wizard_data.get('stats', {}).get('power', 0.80) == 0.80 else 1,
                    help="❓ Desired statistical power"
                )
            
            effect_size = st.number_input(
                "Expected Effect Size*",
                min_value=0.1,
                max_value=2.0,
                value=st.session_state.wizard_data.get('stats', {}).get('effect_size', 0.5),
                step=0.1,
                help="❓ Cohen's d or hazard ratio effect size"
            )
            
            dropout_rate = st.slider(
                "Expected Dropout Rate*",
                min_value=0.0,
                max_value=0.5,
                value=st.session_state.wizard_data.get('stats', {}).get('dropout_rate', 0.15),
                step=0.05,
                format="%.0%",
                help="❓ Anticipated participant dropout rate"
            )
        
        # Validation and data storage
        design_data = {
            'design': {
                'phase': phase,
                'allocation': allocation,
                'blinding': blinding,
                'duration_months': duration_months
            },
            'stats': {
                'alpha': alpha,
                'power': power,
                'effect_size': effect_size,
                'dropout_rate': dropout_rate
            }
        }
        
        # Update session state
        st.session_state.wizard_data.update(design_data)
        
        # Validate current step
        is_valid, errors = self._validate_step('design', design_data)
        
        if not is_valid:
            st.error("Please review the following:")
            for error in errors:
                st.write(f"• {error}")
        
        return is_valid
    
    def _render_budget_step(self):
        """Step 3: Budget & Timeline"""
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Sample Size & Monitoring")
            
            target_enrollment = st.number_input(
                "Target Enrollment*",
                min_value=10,
                max_value=5000,
                value=st.session_state.wizard_data.get('target_enrollment', 300),
                help="❓ Planned total sample size"
            )
            
            dsmb_frequency = st.selectbox(
                "DSMB Meeting Frequency*",
                ["Monthly", "Quarterly", "Semi-annually", "Annually", "As needed"],
                index=1 if not st.session_state.wizard_data.get('monitoring', {}).get('dsmb_frequency') else
                      ["Monthly", "Quarterly", "Semi-annually", "Annually", "As needed"].index(
                          st.session_state.wizard_data.get('monitoring', {}).get('dsmb_frequency', 'Quarterly')
                      ),
                help="❓ Data Safety Monitoring Board meeting schedule"
            )
            
            early_stop_rules = st.text_area(
                "Early Stopping Rules*",
                value=st.session_state.wizard_data.get('monitoring', {}).get('early_stop_rules', ''),
                help="❓ Predefined criteria for early study termination",
                placeholder="e.g., Futility analysis at 50% enrollment, Safety stopping for >30% grade 3+ AEs"
            )
        
        with col2:
            st.subheader("Budget Constraints")
            
            max_per_patient_cost = st.number_input(
                "Maximum Per-Patient Cost ($)*",
                min_value=1000,
                max_value=200000,
                value=st.session_state.wizard_data.get('max_per_patient_cost', 50000),
                step=1000,
                help="❓ Budget ceiling per enrolled patient"
            )
            
            geographic_scope = st.multiselect(
                "Geographic Scope*",
                ["United States", "European Union", "Canada", "Asia-Pacific", "Latin America", "Other"],
                default=st.session_state.wizard_data.get('geographic_scope', ["United States"]),
                help="❓ Regions where study will be conducted"
            )
        
        # Validation and data storage
        budget_data = {
            'target_enrollment': target_enrollment,
            'monitoring': {
                'dsmb_frequency': dsmb_frequency,
                'early_stop_rules': early_stop_rules
            },
            'max_per_patient_cost': max_per_patient_cost,
            'geographic_scope': geographic_scope
        }
        
        # Update session state
        st.session_state.wizard_data.update(budget_data)
        
        # Validate current step
        is_valid, errors = self._validate_step('budget', budget_data)
        
        if not is_valid:
            st.error("Please complete all required fields:")
            for error in errors:
                st.write(f"• {error}")
        
        return is_valid
    
    def _render_review_step(self):
        """Step 4: Review & Generate"""
        
        st.subheader("📋 Protocol Summary")
        
        # Display summary of all inputs
        data = st.session_state.wizard_data
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Study Configuration:**")
            st.write(f"• Disease: {data.get('disease', 'Not specified')}")
            st.write(f"• Line of Therapy: {data.get('line_of_therapy', 'Not specified')}")
            st.write(f"• Intervention: {data.get('intervention', {}).get('inn_name', 'Not specified')}")
            st.write(f"• Dose: {data.get('intervention', {}).get('dose', 'Not specified')}")
            st.write(f"• Route: {data.get('intervention', {}).get('route', 'Not specified')}")
            
            st.write("**Study Design:**")
            st.write(f"• Phase: {data.get('design', {}).get('phase', 'Not specified')}")
            st.write(f"• Allocation: {data.get('design', {}).get('allocation', 'Not specified')}")
            st.write(f"• Blinding: {data.get('design', {}).get('blinding', 'Not specified')}")
            st.write(f"• Duration: {data.get('design', {}).get('duration_months', 'Not specified')} months")
        
        with col2:
            st.write("**Statistics:**")
            st.write(f"• Alpha: {data.get('stats', {}).get('alpha', 'Not specified')}")
            st.write(f"• Power: {data.get('stats', {}).get('power', 'Not specified'):.0%}")
            st.write(f"• Effect Size: {data.get('stats', {}).get('effect_size', 'Not specified')}")
            st.write(f"• Target Enrollment: {data.get('target_enrollment', 'Not specified'):,}")
            
            st.write("**Monitoring:**")
            st.write(f"• DSMB Frequency: {data.get('monitoring', {}).get('dsmb_frequency', 'Not specified')}")
            st.write(f"• Max Cost/Patient: ${data.get('max_per_patient_cost', 0):,}")
            st.write(f"• Geographic Scope: {', '.join(data.get('geographic_scope', []))}")
        
        # Generation mode selector
        st.subheader("🚀 Generation Mode")
        
        mode = st.radio(
            "Speed vs Rigor",
            ["Draft (fast)", "Review (balanced)", "Submission-ready (slow, multi-agent)"],
            index=1,
            help="❓ Draft: <30s, basic validation | Review: ~90s, full validation | Submission: >3min, comprehensive review"
        )
        
        # Store generation mode
        st.session_state.generation_mode = mode
        
        # Show what will happen
        st.markdown("---")
        st.subheader("📋 Ready to Generate")
        
        if mode == "Draft (fast)":
            st.info("🚀 **Draft Mode**: Fast generation with basic validation (~30 seconds)")
        elif mode == "Review (balanced)":
            st.info("⚖️ **Review Mode**: Comprehensive validation with full agent review (~90 seconds)")
        else:
            st.info("🎯 **Submission Mode**: Maximum rigor with multi-agent consensus (~3+ minutes)")
        
        st.write("Click 'Generate Protocol' below to start the generation process.")
        
        return True  # Review step is always valid
    
    def _render_navigation(self):
        """Render navigation buttons"""
        
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col1:
            if st.session_state.wizard_step > 0:
                if st.button("⬅️ Previous", use_container_width=True):
                    st.session_state.wizard_step -= 1
                    st.rerun()
        
        with col3:
            if st.session_state.wizard_step < len(self.steps) - 1:
                # Check if current step is valid
                current_step = self.steps[st.session_state.wizard_step]
                is_valid = self._is_current_step_valid()
                
                if st.button("Next ➡️", disabled=not is_valid, use_container_width=True):
                    st.session_state.wizard_step += 1
                    st.rerun()
                
                if not is_valid:
                    st.error("Complete all required fields to continue")
            else:
                # Generate button on final step
                generate_clicked = st.button("🎯 Generate Protocol", type="primary", use_container_width=True)
                if generate_clicked:
                    st.session_state.generate_requested = True
                    st.rerun()
                
                return st.session_state.get('generate_requested', False)
        
        return False
    
    def _is_current_step_valid(self) -> bool:
        """Check if current step has valid data"""
        
        current_step = self.steps[st.session_state.wizard_step]
        data = st.session_state.wizard_data
        
        if current_step["key"] == "config":
            return self._validate_step('config', data)[0]
        elif current_step["key"] == "design":
            return self._validate_step('design', data)[0]
        elif current_step["key"] == "budget":
            return self._validate_step('budget', data)[0]
        elif current_step["key"] == "review":
            return True
        
        return False
    
    def _validate_step(self, step_key: str, data: Dict[str, Any]) -> tuple[bool, List[str]]:
        """Validate step data against schema"""
        
        errors = []
        
        try:
            if step_key == "config":
                if not data.get('disease') or len(data.get('disease', '')) < 5:
                    errors.append("Disease must be at least 5 characters")
                
                intervention = data.get('intervention', {})
                required_fields = ['inn_name', 'dose', 'route', 'schedule']
                for field in required_fields:
                    if not intervention.get(field):
                        errors.append(f"Intervention {field} is required")
            
            elif step_key == "design":
                design = data.get('design', {})
                stats = data.get('stats', {})
                
                required_design = ['phase', 'allocation', 'blinding', 'duration_months']
                for field in required_design:
                    if not design.get(field):
                        errors.append(f"Design {field} is required")
                
                required_stats = ['alpha', 'power', 'effect_size', 'dropout_rate']
                for field in required_stats:
                    if stats.get(field) is None:
                        errors.append(f"Statistics {field} is required")
            
            elif step_key == "budget":
                monitoring = data.get('monitoring', {})
                
                if not data.get('target_enrollment'):
                    errors.append("Target enrollment is required")
                
                if not monitoring.get('dsmb_frequency'):
                    errors.append("DSMB frequency is required")
                
                if not monitoring.get('early_stop_rules'):
                    errors.append("Early stopping rules are required")
                
                if not data.get('geographic_scope'):
                    errors.append("Geographic scope is required")
        
        except Exception as e:
            errors.append(f"Validation error: {str(e)}")
        
        return len(errors) == 0, errors
    
    def _get_validation_schema(self) -> Dict[str, Any]:
        """Get JSONSchema for validation"""
        
        return {
            "type": "object",
            "required": ["disease", "intervention", "design", "stats", "monitoring"],
            "properties": {
                "disease": {
                    "type": "string",
                    "minLength": 5
                },
                "intervention": {
                    "type": "object",
                    "required": ["inn_name", "dose", "route", "schedule"],
                    "properties": {
                        "inn_name": {"type": "string", "minLength": 1},
                        "dose": {"type": "string", "minLength": 1},
                        "route": {"type": "string", "minLength": 1},
                        "schedule": {"type": "string", "minLength": 1}
                    }
                },
                "design": {
                    "type": "object",
                    "required": ["phase", "allocation", "blinding", "duration_months"],
                    "properties": {
                        "phase": {"type": "string"},
                        "allocation": {"type": "string"},
                        "blinding": {"type": "string"},
                        "duration_months": {"type": "number", "minimum": 6}
                    }
                },
                "stats": {
                    "type": "object",
                    "required": ["alpha", "power", "effect_size", "dropout_rate"],
                    "properties": {
                        "alpha": {"type": "number"},
                        "power": {"type": "number"},
                        "effect_size": {"type": "number"},
                        "dropout_rate": {"type": "number"}
                    }
                },
                "monitoring": {
                    "type": "object",
                    "required": ["dsmb_frequency", "early_stop_rules"],
                    "properties": {
                        "dsmb_frequency": {"type": "string"},
                        "early_stop_rules": {"type": "string", "minLength": 10}
                    }
                }
            }
        }
    
    def get_wizard_data(self) -> Dict[str, Any]:
        """Get completed wizard data"""
        return st.session_state.wizard_data
    
    def reset_wizard(self):
        """Reset wizard to start"""
        st.session_state.wizard_step = 0
        st.session_state.wizard_data = {}
        st.rerun()
    
    def _add_demo_data_option(self):
        """Add option to load demo data"""
        if 'demo_loaded' not in st.session_state:
            st.session_state.demo_loaded = False
    
    def load_demo_data(self):
        """Load comprehensive demo data for breast cancer trial"""
        demo_data = {
            # Study Configuration
            'disease': 'HER2-positive metastatic breast cancer',
            'line_of_therapy': 'First-line',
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
                'effect_size': 0.65,  # Hazard ratio for progression-free survival
                'dropout_rate': 0.20
            },
            
            # Budget & Monitoring
            'target_enrollment': 524,
            'monitoring': {
                'dsmb_frequency': 'Quarterly',
                'early_stop_rules': 'Futility analysis at 50% enrollment for PFS. Safety stopping rule if >15% treatment-related SAEs grade ≥3. Efficacy boundary crossed at interim analysis with O\'Brien-Fleming alpha spending.'
            },
            'max_per_patient_cost': 75000,
            'geographic_scope': ['United States', 'European Union', 'Asia-Pacific']
        }
        
        st.session_state.wizard_data = demo_data
        st.session_state.demo_loaded = True
        st.rerun()
    
    def render_demo_banner(self):
        """Render demo data loading banner"""
        if not st.session_state.demo_loaded:
            st.info("💡 **Quick Demo**: Want to see the system in action? Click below to load a realistic breast cancer trial example")
            
            col1, col2, col3 = st.columns([1, 1, 2])
            with col1:
                if st.button("🎯 Load Demo Data", type="primary"):
                    self.load_demo_data()
            with col2:
                if st.button("🔄 Start Fresh"):
                    self.reset_wizard()
            with col3:
                st.write("Demo loads HER2+ breast cancer trial with trastuzumab deruxtecan")
        else:
            st.success("📊 **Demo Data Loaded**: HER2-positive metastatic breast cancer trial with trastuzumab deruxtecan")
            col1, col2 = st.columns([1, 3])
            with col1:
                if st.button("🔄 Clear Demo"):
                    self.reset_wizard()
            with col2:
                st.write("Realistic Phase III trial based on DESTINY-Breast03 study design")