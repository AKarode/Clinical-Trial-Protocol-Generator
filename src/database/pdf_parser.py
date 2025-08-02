"""
PDF Parser for Clinical Trial Protocols
Extracts structured data from protocol PDFs
"""

import re
import json
import logging
from typing import Dict, List, Optional, Any
from pathlib import Path
import os

try:
    import pdfplumber
except ImportError:
    pdfplumber = None

logger = logging.getLogger(__name__)

class ProtocolPDFParser:
    """Parser for extracting structured data from clinical trial protocol PDFs"""
    
    def __init__(self):
        self.protocol_patterns = {
            'title': [
                r'(?i)protocol title[:：]\s*(.+?)(?:\n|$)',
                r'(?i)title[:：]\s*(.+?)(?:\n|$)',
                r'(?i)study title[:：]\s*(.+?)(?:\n|$)',
                r'(?i)official protocol title[:：]\s*(.+?)(?:\n|$)'
            ],
            'sponsor': [
                r'(?i)sponsor[:：]\s*(.+?)(?:\n|$)',
                r'(?i)study sponsor[:：]\s*(.+?)(?:\n|$)',
                r'(?i)sponsor[:\s]*(.+?)(?:\n|Address|Phone|$)'
            ],
            'phase': [
                r'(?i)phase[:：\s]*([IVX1-4]+)(?:\s|$)',
                r'(?i)study phase[:：\s]*([IVX1-4]+)(?:\s|$)',
                r'(?i)clinical phase[:：\s]*([IVX1-4]+)(?:\s|$)'
            ],
            'indication': [
                r'(?i)indication[:：]\s*(.+?)(?:\n|$)',
                r'(?i)disease[:：]\s*(.+?)(?:\n|$)',
                r'(?i)condition[:：]\s*(.+?)(?:\n|$)',
                r'(?i)target disease[:：]\s*(.+?)(?:\n|$)'
            ],
            'sample_size': [
                r'(?i)sample size[:：]\s*(\d+)',
                r'(?i)target enrollment[:：]\s*(\d+)',
                r'(?i)planned enrollment[:：]\s*(\d+)',
                r'(?i)total sample size[:：]\s*(\d+)',
                r'(?i)n\s*=\s*(\d+)',
                r'(\d+)\s*(?:participants|patients|subjects)'
            ],
            'primary_endpoint': [
                r'(?i)primary endpoint[:：]\s*(.+?)(?:\n\n|secondary|$)',
                r'(?i)primary objective[:：]\s*(.+?)(?:\n\n|secondary|$)',
                r'(?i)main endpoint[:：]\s*(.+?)(?:\n\n|secondary|$)'
            ],
            'study_duration': [
                r'(?i)study duration[:：]\s*(\d+)\s*(?:months|years|weeks)',
                r'(?i)treatment duration[:：]\s*(\d+)\s*(?:months|years|weeks)',
                r'(?i)follow[- ]up[:：]\s*(\d+)\s*(?:months|years|weeks)'
            ]
        }
    
    def parse_pdf(self, pdf_path: str) -> Dict[str, Any]:
        """Parse a clinical trial protocol PDF and extract structured data"""
        
        if not pdfplumber:
            logger.error("pdfplumber not available for PDF parsing")
            return self._create_empty_protocol()
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                # Extract text from all pages
                full_text = ""
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        full_text += page_text + "\n"
                
                # Parse the extracted text
                protocol_data = self._parse_text(full_text)
                protocol_data['source_file'] = os.path.basename(pdf_path)
                protocol_data['raw_text'] = full_text[:5000]  # Store first 5000 chars
                
                return protocol_data
                
        except Exception as e:
            logger.error(f"Failed to parse PDF {pdf_path}: {str(e)}")
            return self._create_empty_protocol()
    
    def _parse_text(self, text: str) -> Dict[str, Any]:
        """Parse text content to extract protocol information"""
        
        protocol_data = self._create_empty_protocol()
        
        # Extract basic information using patterns
        for field, patterns in self.protocol_patterns.items():
            for pattern in patterns:
                match = re.search(pattern, text, re.MULTILINE | re.DOTALL)
                if match:
                    value = match.group(1).strip()
                    
                    # Clean up the extracted value
                    value = re.sub(r'\s+', ' ', value)  # Normalize whitespace
                    value = value.replace('\n', ' ').strip()
                    
                    if field == 'sample_size':
                        try:
                            protocol_data[field] = int(value.replace(',', ''))
                        except ValueError:
                            continue
                    elif field == 'study_duration':
                        # Extract number and convert to months
                        duration_match = re.search(r'(\d+)', value)
                        if duration_match:
                            duration = int(duration_match.group(1))
                            if 'year' in value.lower():
                                duration *= 12
                            elif 'week' in value.lower():
                                duration = duration // 4
                            protocol_data['duration_months'] = duration
                    else:
                        protocol_data[field] = value
                    break
        
        # Extract inclusion/exclusion criteria
        protocol_data['inclusion_criteria'] = self._extract_criteria(text, "inclusion")
        protocol_data['exclusion_criteria'] = self._extract_criteria(text, "exclusion")
        
        # Extract endpoints
        protocol_data['endpoints'] = self._extract_endpoints(text)
        
        # Extract study design information
        protocol_data['study_design'] = self._extract_study_design(text)
        
        # Generate a protocol ID if not found
        if not protocol_data.get('protocol_id'):
            title_part = protocol_data.get('title', 'Protocol')[:20].replace(' ', '_')
            protocol_data['protocol_id'] = f"{title_part}_{hash(text) % 100000}"
        
        return protocol_data
    
    def _extract_criteria(self, text: str, criteria_type: str) -> List[str]:
        """Extract inclusion or exclusion criteria"""
        
        criteria = []
        
        # Look for criteria sections
        pattern = rf'(?i){criteria_type}\s+criteria[:：]?\s*(.*?)(?=exclusion criteria|inclusion criteria|endpoints|objectives|$)'
        match = re.search(pattern, text, re.DOTALL | re.MULTILINE)
        
        if match:
            criteria_text = match.group(1)
            
            # Extract numbered or bulleted items
            bullet_patterns = [
                r'(?:^|\n)\s*(\d+\.?\s+.+?)(?=\n\s*\d+\.|\n\s*[•·]\s*|\n\n|$)',
                r'(?:^|\n)\s*([•·]\s*.+?)(?=\n\s*[•·]\s*|\n\n|$)',
                r'(?:^|\n)\s*(-\s*.+?)(?=\n\s*-\s*|\n\n|$)'
            ]
            
            for pattern in bullet_patterns:
                matches = re.findall(pattern, criteria_text, re.MULTILINE)
                if matches:
                    criteria.extend([match.strip() for match in matches if len(match.strip()) > 10])
                    break
            
            # If no structured criteria found, try to extract sentences
            if not criteria:
                sentences = re.split(r'[.!?]+', criteria_text)
                criteria = [s.strip() for s in sentences if len(s.strip()) > 20 and len(s.strip()) < 200]
        
        return criteria[:10]  # Limit to 10 criteria
    
    def _extract_endpoints(self, text: str) -> List[Dict[str, str]]:
        """Extract study endpoints"""
        
        endpoints = []
        
        # Look for endpoints section
        endpoint_section = re.search(
            r'(?i)endpoints?[:：]?\s*(.*?)(?=objectives|design|methods|$)',
            text, re.DOTALL | re.MULTILINE
        )
        
        if endpoint_section:
            endpoint_text = endpoint_section.group(1)
            
            # Extract primary endpoints
            primary_match = re.search(
                r'(?i)primary\s+endpoint[:：]?\s*(.*?)(?=secondary|$)',
                endpoint_text, re.DOTALL
            )
            
            if primary_match:
                primary_text = primary_match.group(1).strip()
                endpoints.append({
                    'name': primary_text[:100],
                    'type': 'primary',
                    'description': primary_text
                })
            
            # Extract secondary endpoints
            secondary_match = re.search(
                r'(?i)secondary\s+endpoint[:：]?\s*(.*?)(?=tertiary|$)',
                endpoint_text, re.DOTALL
            )
            
            if secondary_match:
                secondary_text = secondary_match.group(1).strip()
                
                # Try to split multiple secondary endpoints
                secondary_items = re.split(r'(?:\n\s*[•·-]\s*|\n\s*\d+\.)', secondary_text)
                
                for item in secondary_items[:5]:  # Limit to 5 secondary endpoints
                    if len(item.strip()) > 10:
                        endpoints.append({
                            'name': item.strip()[:100],
                            'type': 'secondary',
                            'description': item.strip()
                        })
        
        return endpoints
    
    def _extract_study_design(self, text: str) -> Dict[str, Any]:
        """Extract study design information"""
        
        design = {
            'design_type': 'Not specified',
            'randomization': False,
            'blinding': 'Not specified',
            'control_type': 'Not specified'
        }
        
        # Look for design keywords
        text_lower = text.lower()
        
        # Design type
        if 'randomized' in text_lower:
            design['randomization'] = True
            if 'controlled' in text_lower:
                design['design_type'] = 'Randomized controlled trial'
            else:
                design['design_type'] = 'Randomized trial'
        elif 'observational' in text_lower:
            design['design_type'] = 'Observational study'
        elif 'single-arm' in text_lower or 'single arm' in text_lower:
            design['design_type'] = 'Single-arm study'
        
        # Blinding
        if 'double-blind' in text_lower or 'double blind' in text_lower:
            design['blinding'] = 'Double-blind'
        elif 'single-blind' in text_lower or 'single blind' in text_lower:
            design['blinding'] = 'Single-blind'
        elif 'open-label' in text_lower or 'open label' in text_lower:
            design['blinding'] = 'Open-label'
        
        # Control type
        if 'placebo' in text_lower:
            design['control_type'] = 'Placebo'
        elif 'active control' in text_lower:
            design['control_type'] = 'Active control'
        elif 'historical control' in text_lower:
            design['control_type'] = 'Historical control'
        
        return design
    
    def _create_empty_protocol(self) -> Dict[str, Any]:
        """Create an empty protocol structure"""
        
        return {
            'protocol_id': '',
            'title': '',
            'sponsor': '',
            'phase': '',
            'indication': '',
            'study_type': 'Interventional',
            'sample_size': 0,
            'duration_months': 0,
            'primary_endpoint': '',
            'secondary_endpoints': [],
            'inclusion_criteria': [],
            'exclusion_criteria': [],
            'study_design': {},
            'endpoints': [],
            'success_rate': 0.8,  # Default assumption
            'amendment_count': 1,  # Default assumption
            'enrollment_rate': 0.85,  # Default assumption
            'cost_per_patient': 50000,  # Default assumption
            'regulatory_approval': 'Unknown',
            'completion_status': 'Completed',
            'key_learnings': [],
            'raw_data': {},
            'source_file': ''
        }
    
    def parse_multiple_pdfs(self, pdf_directory: str) -> List[Dict[str, Any]]:
        """Parse multiple PDFs from a directory"""
        
        protocols = []
        pdf_path = Path(pdf_directory)
        
        if not pdf_path.exists():
            logger.error(f"Directory not found: {pdf_directory}")
            return protocols
        
        pdf_files = list(pdf_path.glob("*.pdf"))
        logger.info(f"Found {len(pdf_files)} PDF files to parse")
        
        for pdf_file in pdf_files:
            try:
                protocol_data = self.parse_pdf(str(pdf_file))
                if protocol_data.get('title'):  # Only add if we got some meaningful data
                    protocols.append(protocol_data)
                    logger.info(f"Successfully parsed: {pdf_file.name}")
                else:
                    logger.warning(f"No meaningful data extracted from: {pdf_file.name}")
            except Exception as e:
                logger.error(f"Failed to parse {pdf_file.name}: {str(e)}")
        
        return protocols