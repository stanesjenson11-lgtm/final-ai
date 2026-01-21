"""
Agents router - agent CRUD and execution
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
import uuid
from ..core.database import get_db
from ..models.agent import Agent, AgentStatus

router = APIRouter(prefix="/api/agents", tags=["agents"])


class AgentCreate(BaseModel):
    name: str
    description: Optional[str] = None
    system_prompt: str
    model: str = "mistral-7b"
    skills: List[str] = []
    temperature: float = 0.7
    max_tokens: int = 2048


class AgentUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    system_prompt: Optional[str] = None
    model: Optional[str] = None
    skills: Optional[List[str]] = None
    temperature: Optional[float] = None
    max_tokens: Optional[int] = None


class AgentResponse(BaseModel):
    id: str
    name: str
    description: Optional[str]
    model: str
    skills: List[str]
    status: str
    execution_count: int
    
    class Config:
        from_attributes = True


@router.get("/", response_model=List[AgentResponse])
async def list_agents(
    tenant_id: str,
    db: Session = Depends(get_db)
):
    """List agents for tenant"""
    
    agents = db.query(Agent).filter(
        Agent.tenant_id == tenant_id,
        Agent.status != AgentStatus.ARCHIVED
    ).all()
    
    return agents


@router.post("/", response_model=AgentResponse)
async def create_agent(
    tenant_id: str,
    user_id: str,
    req: AgentCreate,
    db: Session = Depends(get_db)
):
    """Create new agent"""
    
    agent = Agent(
        id=uuid.uuid4(),
        tenant_id=tenant_id,
        name=req.name,
        description=req.description,
        system_prompt=req.system_prompt,
        model=req.model,
        skills=req.skills,
        temperature=req.temperature,
        max_tokens=req.max_tokens,
        status=AgentStatus.DRAFT,
        created_by=user_id,
    )
    
    db.add(agent)
    db.commit()
    db.refresh(agent)
    
    return agent


@router.get("/{agent_id}", response_model=AgentResponse)
async def get_agent(
    agent_id: str,
    db: Session = Depends(get_db)
):
    """Get agent details"""
    
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    return agent


@router.put("/{agent_id}", response_model=AgentResponse)
async def update_agent(
    agent_id: str,
    req: AgentUpdate,
    db: Session = Depends(get_db)
):
    """Update agent"""
    
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    for key, value in req.dict(exclude_unset=True).items():
        setattr(agent, key, value)
    
    db.commit()
    db.refresh(agent)
    
    return agent


@router.delete("/{agent_id}")
async def delete_agent(
    agent_id: str,
    db: Session = Depends(get_db)
):
    """Delete agent (soft delete)"""
    
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    agent.status = AgentStatus.ARCHIVED
    db.commit()
    
    return {"status": "deleted"}


@router.post("/{agent_id}/execute")
async def execute_agent(
    agent_id: str,
    input_text: str,
    tenant_id: str,
    user_id: str,
    db: Session = Depends(get_db)
):
    """Execute agent"""
    
    agent = db.query(Agent).filter(Agent.id == agent_id).first()
    
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    if agent.status != AgentStatus.ACTIVE:
        raise HTTPException(status_code=400, detail="Agent is not active")
    
    # TODO: Implement agent execution
    
    return {
        "status": "executing",
        "agent_id": agent_id,
        "input": input_text,
    }
