"""
Data models for clinical trial protocol design system
"""

from .protocol import ClinicalProtocol, ProtocolPhase, Endpoint, StudyDesign
from .debate import DebateRound, Argument, DebateResult

__all__ = [
    'ClinicalProtocol', 'ProtocolPhase', 'Endpoint', 'StudyDesign',
    'DebateRound', 'Argument', 'DebateResult'
]
