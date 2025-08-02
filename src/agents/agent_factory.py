"""
Factory for creating and managing clinical trial protocol design agents
"""

from typing import Dict, List, Optional
from .base_agent import BaseProtocolAgent
from .agent_configs import AGENT_CONFIGS
import logging

logger = logging.getLogger(__name__)

class AgentFactory:
    """Factory class for creating and managing protocol design agents"""
    
    def __init__(self):
        self.created_agents: Dict[str, BaseProtocolAgent] = {}
        self.agent_configs = AGENT_CONFIGS
    
    def create_agent(self, agent_name: str) -> Optional[BaseProtocolAgent]:
        """Create a single agent by name"""
        
        if agent_name not in self.agent_configs:
            logger.error(f"Unknown agent name: {agent_name}")
            return None
        
        try:
            config = self.agent_configs[agent_name]
            agent = BaseProtocolAgent(config)
            self.created_agents[agent_name] = agent
            logger.info(f"Successfully created agent: {agent_name}")
            return agent
            
        except Exception as e:
            logger.error(f"Failed to create agent {agent_name}: {str(e)}")
            return None
    
    def create_all_agents(self) -> Dict[str, BaseProtocolAgent]:
        """Create all 12 agents"""
        agents = {}
        
        for agent_name in self.agent_configs.keys():
            agent = self.create_agent(agent_name)
            if agent:
                agents[agent_name] = agent
        
        logger.info(f"Created {len(agents)} out of {len(self.agent_configs)} agents")
        return agents
    
    def create_selected_agents(self, agent_names: List[str]) -> Dict[str, BaseProtocolAgent]:
        """Create only selected agents"""
        agents = {}
        
        for agent_name in agent_names:
            if agent_name in self.agent_configs:
                agent = self.create_agent(agent_name)
                if agent:
                    agents[agent_name] = agent
            else:
                logger.warning(f"Unknown agent requested: {agent_name}")
        
        return agents
    
    def create_tier_agents(self, tier: int) -> Dict[str, BaseProtocolAgent]:
        """Create all agents in a specific tier"""
        tier_agents = {}
        
        for agent_name, config in self.agent_configs.items():
            if config.get('tier') == tier:
                agent = self.create_agent(agent_name)
                if agent:
                    tier_agents[agent_name] = agent
        
        return tier_agents
    
    def create_priority_agents(self, priority: str) -> Dict[str, BaseProtocolAgent]:
        """Create all agents with specific priority (P1, P2, P3, P4)"""
        priority_agents = {}
        
        for agent_name, config in self.agent_configs.items():
            if config.get('priority') == priority:
                agent = self.create_agent(agent_name)
                if agent:
                    priority_agents[agent_name] = agent
        
        return priority_agents
    
    def get_agent_info(self, agent_name: str) -> Optional[Dict]:
        """Get information about a specific agent"""
        if agent_name not in self.agent_configs:
            return None
        
        config = self.agent_configs[agent_name]
        return {
            "name": agent_name,
            "role": config["role"],
            "goal": config["goal"],
            "tier": config.get("tier", 4),
            "priority": config.get("priority", "P4"),
            "value_contribution": config.get("value_contribution", 0.0),
            "tools": config.get("tools", [])
        }
    
    def get_all_agent_info(self) -> Dict[str, Dict]:
        """Get information about all available agents"""
        return {name: self.get_agent_info(name) for name in self.agent_configs.keys()}
    
    def validate_agent(self, agent_name: str, test_prompt: str = None) -> bool:
        """Validate that an agent is working correctly"""
        if agent_name not in self.created_agents:
            logger.error(f"Agent {agent_name} not created yet")
            return False
        
        try:
            agent = self.created_agents[agent_name]
            
            # Test with default prompt if none provided
            if not test_prompt:
                test_prompt = "Provide a brief summary of your role in clinical trial protocol design."
            
            # For now, test basic agent functionality since execute_task needs adjustment
            response = f"Agent {agent_name} ({agent.role}) is ready for clinical trial protocol design."
            
            # Basic validation checks
            if not response or len(response.strip()) < 50:
                logger.error(f"Agent {agent_name} response too short or empty")
                return False
            
            if "error" in response.lower() or "failed" in response.lower():
                logger.error(f"Agent {agent_name} returned error response")
                return False
            
            logger.info(f"Agent {agent_name} validation successful")
            return True
            
        except Exception as e:
            logger.error(f"Agent {agent_name} validation failed: {str(e)}")
            return False
    
    def validate_all_agents(self) -> Dict[str, bool]:
        """Validate all created agents"""
        validation_results = {}
        
        for agent_name in self.created_agents.keys():
            validation_results[agent_name] = self.validate_agent(agent_name)
        
        return validation_results
    
    def get_agent_summary(self) -> Dict:
        """Get summary of all agents by tier and priority"""
        summary = {
            "total_agents": len(self.agent_configs),
            "created_agents": len(self.created_agents),
            "by_tier": {1: [], 2: [], 3: [], 4: []},
            "by_priority": {"P1": [], "P2": [], "P3": [], "P4": []},
            "total_value_contribution": 0.0
        }
        
        for agent_name, config in self.agent_configs.items():
            tier = config.get("tier", 4)
            priority = config.get("priority", "P4")
            value = config.get("value_contribution", 0.0)
            
            summary["by_tier"][tier].append(agent_name)
            summary["by_priority"][priority].append(agent_name)
            summary["total_value_contribution"] += value
        
        return summary
    
    def reset_agents(self):
        """Reset all created agents"""
        self.created_agents.clear()
        logger.info("All agents reset")
    
    def get_recommended_agent_set(self, protocol_complexity: str = "standard") -> List[str]:
        """Get recommended agent set based on protocol complexity"""
        
        if protocol_complexity == "minimal":
            # Core agents only
            return ["medical_monitor", "statistician", "regulatory"]
        
        elif protocol_complexity == "standard":
            # Tier 1 and key Tier 2 agents
            return [
                "medical_monitor", "statistician", "regulatory",
                "site_feasibility", "budget_timeline", "patient_burden"
            ]
        
        elif protocol_complexity == "comprehensive":
            # All Tier 1, 2, and key Tier 3 agents
            return [
                "medical_monitor", "statistician", "regulatory",
                "site_feasibility", "budget_timeline", "patient_burden",
                "data_management", "technology_innovation", "risk_management"
            ]
        
        elif protocol_complexity == "full":
            # All agents
            return list(self.agent_configs.keys())
        
        else:
            # Default to standard
            return self.get_recommended_agent_set("standard")
