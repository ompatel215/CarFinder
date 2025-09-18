"""
Agent Coordinator for managing the Car Finder Agent Network
"""
import asyncio
import json
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
from dataclasses import dataclass
from enum import Enum

from agents.scraping_agent import ScrapingAgent
from agents.filtering_agent import FilteringAgent
from agents.negotiator_agent import NegotiatorAgent
from models import (
    SearchRequest, UserPreferences, CarListing, FilteredListing, 
    NegotiationEmail, AgentTask
)
from config import settings

logger = logging.getLogger(__name__)

class TaskStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"

@dataclass
class WorkflowStep:
    """Represents a step in the agent workflow"""
    step_id: str
    agent_name: str
    task_type: str
    dependencies: List[str]
    status: TaskStatus = TaskStatus.PENDING
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None

class AgentCoordinator:
    """Coordinates the Car Finder Agent Network"""
    
    def __init__(self, openai_api_key: str):
        self.openai_api_key = openai_api_key
        self.agents = self._initialize_agents()
        self.active_tasks: Dict[str, AgentTask] = {}
        self.workflow_history: List[Dict[str, Any]] = []
        
    def _initialize_agents(self) -> Dict[str, Any]:
        """Initialize all agents"""
        return {
            "scraping": ScrapingAgent(self.openai_api_key),
            "filtering": FilteringAgent(self.openai_api_key),
            "negotiator": NegotiatorAgent(self.openai_api_key)
        }
    
    async def execute_car_search_workflow(self, search_request: SearchRequest) -> Dict[str, Any]:
        """Execute the complete car search workflow"""
        workflow_id = f"search_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        logger.info(f"Starting car search workflow {workflow_id}")
        
        try:
            # Step 1: Scrape car listings
            scraping_task = AgentTask(
                task_id=f"{workflow_id}_scrape",
                task_type="scrape",
                payload=search_request.dict()
            )
            
            scraping_result = await self._execute_agent_task("scraping", scraping_task)
            
            if not scraping_result.get("listings"):
                return {
                    "workflow_id": workflow_id,
                    "status": "completed",
                    "message": "No listings found",
                    "results": []
                }
            
            # Step 2: Filter listings
            filtering_task = AgentTask(
                task_id=f"{workflow_id}_filter",
                task_type="filter",
                payload={
                    "listings": scraping_result["listings"],
                    "preferences": search_request.preferences.dict()
                }
            )
            
            filtering_result = await self._execute_agent_task("filtering", filtering_task)
            
            # Step 3: Prepare negotiation strategies (optional)
            negotiation_strategies = []
            if filtering_result.get("filtered_listings"):
                for listing_data in filtering_result["filtered_listings"][:5]:  # Top 5 matches
                    strategy_task = AgentTask(
                        task_id=f"{workflow_id}_strategy_{listing_data['listing']['id']}",
                        task_type="analyze_strategy",
                        payload={
                            "listing": listing_data["listing"],
                            "market_data": {
                                "days_listed": 0,  # Would be calculated from actual data
                                "market_average_price": listing_data["listing"]["price"] * 0.95,
                                "seller_urgency": False
                            }
                        }
                    )
                    
                    strategy_result = await self._execute_agent_task("negotiator", strategy_task)
                    negotiation_strategies.append({
                        "listing": listing_data,
                        "strategy": strategy_result.get("strategy", {})
                    })
            
            # Compile final results
            final_results = {
                "workflow_id": workflow_id,
                "status": "completed",
                "search_summary": {
                    "total_listings_found": len(scraping_result.get("listings", [])),
                    "total_matches": len(filtering_result.get("filtered_listings", [])),
                    "sources_searched": scraping_result.get("sources_searched", []),
                    "filtering_summary": filtering_result.get("filtering_summary", {})
                },
                "filtered_listings": filtering_result.get("filtered_listings", []),
                "negotiation_strategies": negotiation_strategies,
                "execution_time": datetime.now().isoformat()
            }
            
            # Store workflow history
            self.workflow_history.append(final_results)
            
            logger.info(f"Completed car search workflow {workflow_id}")
            return final_results
            
        except Exception as e:
            logger.error(f"Workflow {workflow_id} failed: {str(e)}")
            return {
                "workflow_id": workflow_id,
                "status": "failed",
                "error": str(e),
                "execution_time": datetime.now().isoformat()
            }
    
    async def execute_negotiation_workflow(self, listing: CarListing, user_info: Dict[str, Any], 
                                         negotiation_params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute negotiation workflow for a specific listing"""
        workflow_id = f"negotiate_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        logger.info(f"Starting negotiation workflow {workflow_id}")
        
        try:
            # Step 1: Analyze negotiation strategy
            strategy_task = AgentTask(
                task_id=f"{workflow_id}_strategy",
                task_type="analyze_strategy",
                payload={
                    "listing": listing.dict(),
                    "market_data": negotiation_params.get("market_data", {})
                }
            )
            
            strategy_result = await self._execute_agent_task("negotiator", strategy_task)
            
            # Step 2: Draft negotiation email
            email_task = AgentTask(
                task_id=f"{workflow_id}_draft",
                task_type="draft_email",
                payload={
                    "listing": listing.dict(),
                    "user_info": user_info,
                    "negotiation_params": {
                        **negotiation_params,
                        **strategy_result.get("strategy", {})
                    }
                }
            )
            
            email_result = await self._execute_agent_task("negotiator", email_task)
            
            # Step 3: Send email (if requested)
            send_result = None
            if negotiation_params.get("send_email", False):
                send_task = AgentTask(
                    task_id=f"{workflow_id}_send",
                    task_type="send_email",
                    payload={
                        "email": email_result.get("email_draft")
                    }
                )
                
                send_result = await self._execute_agent_task("negotiator", send_task)
            
            return {
                "workflow_id": workflow_id,
                "status": "completed",
                "strategy": strategy_result.get("strategy", {}),
                "email_draft": email_result.get("email_draft", {}),
                "send_result": send_result,
                "execution_time": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Negotiation workflow {workflow_id} failed: {str(e)}")
            return {
                "workflow_id": workflow_id,
                "status": "failed",
                "error": str(e),
                "execution_time": datetime.now().isoformat()
            }
    
    async def _execute_agent_task(self, agent_name: str, task: AgentTask) -> Dict[str, Any]:
        """Execute a task with a specific agent"""
        if agent_name not in self.agents:
            raise ValueError(f"Unknown agent: {agent_name}")
        
        agent = self.agents[agent_name]
        self.active_tasks[task.task_id] = task
        
        try:
            result = await agent.execute_task(task)
            return result
        finally:
            if task.task_id in self.active_tasks:
                del self.active_tasks[task.task_id]
    
    def get_agent_status(self) -> Dict[str, Any]:
        """Get status of all agents"""
        return {
            agent_name: {
                "name": agent.name,
                "description": agent.description,
                "capabilities": agent.get_capabilities(),
                "status": "active"
            }
            for agent_name, agent in self.agents.items()
        }
    
    def get_active_tasks(self) -> List[Dict[str, Any]]:
        """Get list of currently active tasks"""
        return [
            {
                "task_id": task.task_id,
                "task_type": task.task_type,
                "status": task.status,
                "created_at": task.created_at.isoformat(),
                "agent": "unknown"  # Would need to track which agent is handling each task
            }
            for task in self.active_tasks.values()
        ]
    
    def get_workflow_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent workflow history"""
        return self.workflow_history[-limit:]
    
    async def execute_parallel_search(self, search_requests: List[SearchRequest]) -> List[Dict[str, Any]]:
        """Execute multiple searches in parallel"""
        tasks = [
            self.execute_car_search_workflow(request) 
            for request in search_requests
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Handle any exceptions
        processed_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                processed_results.append({
                    "workflow_id": f"parallel_search_{i}",
                    "status": "failed",
                    "error": str(result)
                })
            else:
                processed_results.append(result)
        
        return processed_results
    
    def get_system_health(self) -> Dict[str, Any]:
        """Get overall system health status"""
        return {
            "agents": {
                "total": len(self.agents),
                "active": len([a for a in self.agents.values() if a is not None]),
                "status": "healthy"
            },
            "tasks": {
                "active": len(self.active_tasks),
                "recent_completed": len([w for w in self.workflow_history if w.get("status") == "completed"]),
                "recent_failed": len([w for w in self.workflow_history if w.get("status") == "failed"])
            },
            "system": {
                "status": "operational",
                "last_updated": datetime.now().isoformat()
            }
        }
