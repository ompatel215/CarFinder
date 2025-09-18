"""
Base agent class for the Car Finder Agent Network
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain.tools import BaseTool
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.schema import BaseMessage
from models import AgentTask
import asyncio
import logging

logger = logging.getLogger(__name__)

class BaseAgent(ABC):
    """Base class for all agents in the Car Finder network"""
    
    def __init__(self, name: str, description: str, openai_api_key: str):
        self.name = name
        self.description = description
        self.llm = ChatOpenAI(
            model="gpt-4",
            temperature=0.1,
            openai_api_key=openai_api_key
        )
        self.tools = self._initialize_tools()
        self.agent_executor = self._create_agent_executor()
        
    @abstractmethod
    def _initialize_tools(self) -> List[BaseTool]:
        """Initialize agent-specific tools"""
        pass
    
    @abstractmethod
    def _get_system_prompt(self) -> str:
        """Get the system prompt for this agent"""
        pass
    
    def _create_agent_executor(self) -> AgentExecutor:
        """Create the agent executor with tools and prompt"""
        prompt = ChatPromptTemplate.from_messages([
            ("system", self._get_system_prompt()),
            ("user", "{input}"),
            ("placeholder", "{agent_scratchpad}")
        ])
        
        agent = create_openai_tools_agent(
            llm=self.llm,
            tools=self.tools,
            prompt=prompt
        )
        
        return AgentExecutor(
            agent=agent,
            tools=self.tools,
            verbose=True,
            handle_parsing_errors=True
        )
    
    async def execute_task(self, task: AgentTask) -> Dict[str, Any]:
        """Execute a task and return results"""
        try:
            logger.info(f"Agent {self.name} executing task {task.task_id}")
            task.status = "in_progress"
            
            result = await self._process_task(task)
            
            task.status = "completed"
            task.result = result
            task.completed_at = task.created_at
            
            logger.info(f"Agent {self.name} completed task {task.task_id}")
            return result
            
        except Exception as e:
            logger.error(f"Agent {self.name} failed task {task.task_id}: {str(e)}")
            task.status = "failed"
            task.error_message = str(e)
            raise
    
    @abstractmethod
    async def _process_task(self, task: AgentTask) -> Dict[str, Any]:
        """Process the specific task for this agent"""
        pass
    
    def get_capabilities(self) -> List[str]:
        """Return list of agent capabilities"""
        return [tool.name for tool in self.tools]
