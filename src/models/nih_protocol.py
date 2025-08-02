"""
NIH Protocol Template Compliance Model
Based on NIH IND/IDE Protocol Template Version 1.0
"""

from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any
from datetime import datetime
from enum import Enum

class NIHProtocolSection(BaseModel):
    """Base class for NIH protocol sections"""
    section_number: str = Field(..., description="Section number (e.g., '1.0', '2.1')")
    section_title: str = Field(..., description="Section title")
    content: str = Field(..., description="Section content")
    subsections: List['NIHProtocolSection'] = Field(default=[], description="Subsections")

class NIHProtocol(BaseModel):
    """NIH-compliant clinical trial protocol structure"""
    
    # TITLE PAGE
    protocol_title: str = Field(..., description="Full protocol title")
    protocol_id: str = Field(..., description="Protocol identification number")
    version_number: str = Field(default="1.0", description="Protocol version")
    version_date: datetime = Field(default_factory=datetime.now, description="Version date")
    
    # Principal Investigator
    principal_investigator: Dict[str, str] = Field(..., description="PI information")
    sponsor: str = Field(..., description="Study sponsor")
    ind_ide_number: Optional[str] = Field(None, description="IND/IDE number if applicable")
    
    # TABLE OF CONTENTS (auto-generated)
    
    # 1.0 OBJECTIVES AND ENDPOINTS
    objectives_and_endpoints: Dict[str, Any] = Field(..., description="Section 1.0 content")
    
    # 2.0 BACKGROUND AND RATIONALE
    background_and_rationale: Dict[str, Any] = Field(..., description="Section 2.0 content")
    
    # 3.0 STUDY DESIGN
    study_design: Dict[str, Any] = Field(..., description="Section 3.0 content")
    
    # 4.0 STUDY POPULATION
    study_population: Dict[str, Any] = Field(..., description="Section 4.0 content")
    
    # 5.0 STUDY INTERVENTION(S)
    study_interventions: Dict[str, Any] = Field(..., description="Section 5.0 content")
    
    # 6.0 STUDY ACTIVITIES AND ASSESSMENTS
    study_activities: Dict[str, Any] = Field(..., description="Section 6.0 content")
    
    # 7.0 SAFETY CONSIDERATIONS
    safety_considerations: Dict[str, Any] = Field(..., description="Section 7.0 content")
    
    # 8.0 STATISTICAL CONSIDERATIONS
    statistical_considerations: Dict[str, Any] = Field(..., description="Section 8.0 content")
    
    # 9.0 DATA MANAGEMENT AND CONFIDENTIALITY
    data_management: Dict[str, Any] = Field(..., description="Section 9.0 content")
    
    # 10.0 QUALITY CONTROL AND QUALITY ASSURANCE
    quality_control: Dict[str, Any] = Field(..., description="Section 10.0 content")
    
    # 11.0 ETHICS
    ethics: Dict[str, Any] = Field(..., description="Section 11.0 content")
    
    # 12.0 DATA HANDLING AND RECORD KEEPING
    data_handling: Dict[str, Any] = Field(..., description="Section 12.0 content")
    
    # 13.0 PUBLICATION AND DISSEMINATION POLICY
    publication_policy: Dict[str, Any] = Field(..., description="Section 13.0 content")
    
    # 14.0 REFERENCES
    references: List[str] = Field(default=[], description="Reference list")
    
    # 15.0 APPENDICES
    appendices: List[Dict[str, Any]] = Field(default=[], description="Protocol appendices")
    
    def generate_table_of_contents(self) -> List[Dict[str, str]]:
        """Generate table of contents based on sections"""
        toc = [
            {"section": "1.0", "title": "Objectives and Endpoints", "page": "TBD"},
            {"section": "2.0", "title": "Background and Rationale", "page": "TBD"},
            {"section": "3.0", "title": "Study Design", "page": "TBD"},
            {"section": "4.0", "title": "Study Population", "page": "TBD"},
            {"section": "5.0", "title": "Study Intervention(s)", "page": "TBD"},
            {"section": "6.0", "title": "Study Activities and Assessments", "page": "TBD"},
            {"section": "7.0", "title": "Safety Considerations", "page": "TBD"},
            {"section": "8.0", "title": "Statistical Considerations", "page": "TBD"},
            {"section": "9.0", "title": "Data Management and Confidentiality", "page": "TBD"},
            {"section": "10.0", "title": "Quality Control and Quality Assurance", "page": "TBD"},
            {"section": "11.0", "title": "Ethics", "page": "TBD"},
            {"section": "12.0", "title": "Data Handling and Record Keeping", "page": "TBD"},
            {"section": "13.0", "title": "Publication and Dissemination Policy", "page": "TBD"},
            {"section": "14.0", "title": "References", "page": "TBD"},
            {"section": "15.0", "title": "Appendices", "page": "TBD"}
        ]
        return toc
    
    def export_to_word_format(self) -> str:
        """Export protocol in Word-compatible format"""
        # Implementation would generate formatted text suitable for Word document
        content = f"""
{self.protocol_title}
Protocol ID: {self.protocol_id}
Version: {self.version_number}
Date: {self.version_date.strftime('%B %d, %Y')}

Principal Investigator: {self.principal_investigator.get('name', 'TBD')}
Sponsor: {self.sponsor}

TABLE OF CONTENTS
{self._format_table_of_contents()}

1.0 OBJECTIVES AND ENDPOINTS
{self._format_section_content(self.objectives_and_endpoints)}

2.0 BACKGROUND AND RATIONALE  
{self._format_section_content(self.background_and_rationale)}

3.0 STUDY DESIGN
{self._format_section_content(self.study_design)}

4.0 STUDY POPULATION
{self._format_section_content(self.study_population)}

5.0 STUDY INTERVENTION(S)
{self._format_section_content(self.study_interventions)}

6.0 STUDY ACTIVITIES AND ASSESSMENTS
{self._format_section_content(self.study_activities)}

7.0 SAFETY CONSIDERATIONS
{self._format_section_content(self.safety_considerations)}

8.0 STATISTICAL CONSIDERATIONS
{self._format_section_content(self.statistical_considerations)}

9.0 DATA MANAGEMENT AND CONFIDENTIALITY
{self._format_section_content(self.data_management)}

10.0 QUALITY CONTROL AND QUALITY ASSURANCE
{self._format_section_content(self.quality_control)}

11.0 ETHICS
{self._format_section_content(self.ethics)}

12.0 DATA HANDLING AND RECORD KEEPING
{self._format_section_content(self.data_handling)}

13.0 PUBLICATION AND DISSEMINATION POLICY
{self._format_section_content(self.publication_policy)}

14.0 REFERENCES
{self._format_references()}

15.0 APPENDICES
{self._format_appendices()}
"""
        return content
    
    def _format_table_of_contents(self) -> str:
        """Format table of contents section"""
        toc = self.generate_table_of_contents()
        formatted = ""
        for item in toc:
            formatted += f"{item['section']} {item['title']} ........ {item['page']}\n"
        return formatted
    
    def _format_section_content(self, section_data: Dict[str, Any]) -> str:
        """Format a section's content"""
        if not section_data:
            return "[Content to be completed]"
        
        content = ""
        for key, value in section_data.items():
            if isinstance(value, str):
                content += f"{value}\n\n"
            elif isinstance(value, list):
                for item in value:
                    content += f"• {item}\n"
                content += "\n"
            elif isinstance(value, dict):
                content += f"{key.title()}:\n"
                for subkey, subvalue in value.items():
                    content += f"  {subkey}: {subvalue}\n"
                content += "\n"
        
        return content
    
    def _format_references(self) -> str:
        """Format references section"""
        if not self.references:
            return "[References to be added]"
        
        formatted = ""
        for i, ref in enumerate(self.references, 1):
            formatted += f"{i}. {ref}\n"
        return formatted
    
    def _format_appendices(self) -> str:
        """Format appendices section"""
        if not self.appendices:
            return "[Appendices to be added as applicable]"
        
        formatted = ""
        for i, appendix in enumerate(self.appendices, 1):
            title = appendix.get('title', f'Appendix {i}')
            content = appendix.get('content', '[Content to be completed]')
            formatted += f"Appendix {i}: {title}\n{content}\n\n"
        
        return formatted

# Update the main protocol to include NIH sections
NIHProtocolSection.model_rebuild()