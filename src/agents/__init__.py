"""
Agent management module for clinical trial protocol design
"""

from .agent_factory import AgentFactory
from .base_agent import BaseProtocolAgent
from .agent_configs import AGENT_CONFIGS

__all__ = ['AgentFactory', 'BaseProtocolAgent', 'AGENT_CONFIGS']
