"""
Main application entry point for Car Finder Agent Network
"""
import asyncio
import logging
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import uvicorn

from agent_coordinator import AgentCoordinator
from models import SearchRequest, UserPreferences, CarListing, NegotiationEmail
from config import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Car Finder Agent Network",
    description="AI-powered car finding system with specialized agents",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize agent coordinator
coordinator = None

@app.on_event("startup")
async def startup_event():
    """Initialize the agent coordinator on startup"""
    global coordinator
    if not settings.openai_api_key:
        logger.error("OpenAI API key not found. Please set OPENAI_API_KEY environment variable.")
        raise RuntimeError("OpenAI API key required")
    
    coordinator = AgentCoordinator(settings.openai_api_key)
    logger.info("Car Finder Agent Network started successfully")

# API Models
class CarSearchRequest(BaseModel):
    """Request model for car search"""
    max_price: Optional[float] = None
    min_price: Optional[float] = None
    max_mileage: Optional[int] = None
    min_year: Optional[int] = None
    max_year: Optional[int] = None
    makes: Optional[List[str]] = None
    models: Optional[List[str]] = None
    fuel_types: Optional[List[str]] = None
    transmission_types: Optional[List[str]] = None
    conditions: Optional[List[str]] = None
    max_distance_miles: Optional[int] = None
    zip_code: Optional[str] = None
    must_have_features: Optional[List[str]] = None
    avoid_features: Optional[List[str]] = None
    max_results: int = 50
    sources: Optional[List[str]] = None

class NegotiationRequest(BaseModel):
    """Request model for negotiation"""
    listing: Dict[str, Any]
    user_info: Dict[str, Any]
    negotiation_params: Dict[str, Any]

class SystemStatusResponse(BaseModel):
    """Response model for system status"""
    status: str
    agents: Dict[str, Any]
    tasks: Dict[str, Any]
    system: Dict[str, Any]

# API Endpoints
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Car Finder Agent Network API",
        "version": "1.0.0",
        "status": "operational"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    if coordinator is None:
        raise HTTPException(status_code=503, detail="Service not ready")
    
    health = coordinator.get_system_health()
    return health

@app.get("/agents", response_model=Dict[str, Any])
async def get_agents():
    """Get information about all agents"""
    if coordinator is None:
        raise HTTPException(status_code=503, detail="Service not ready")
    
    return coordinator.get_agent_status()

@app.post("/search")
async def search_cars(request: CarSearchRequest):
    """Search for cars using the agent network"""
    if coordinator is None:
        raise HTTPException(status_code=503, detail="Service not ready")
    
    try:
        # Convert request to SearchRequest model
        preferences = UserPreferences(
            max_price=request.max_price,
            min_price=request.min_price,
            max_mileage=request.max_mileage,
            min_year=request.min_year,
            max_year=request.max_year,
            makes=request.makes,
            models=request.models,
            fuel_types=request.fuel_types,
            transmission_types=request.transmission_types,
            conditions=request.conditions,
            max_distance_miles=request.max_distance_miles,
            zip_code=request.zip_code,
            must_have_features=request.must_have_features,
            avoid_features=request.avoid_features
        )
        
        search_request = SearchRequest(
            preferences=preferences,
            max_results=request.max_results,
            sources=request.sources
        )
        
        # Execute search workflow
        result = await coordinator.execute_car_search_workflow(search_request)
        
        return result
        
    except Exception as e:
        logger.error(f"Search failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/negotiate")
async def negotiate_car(request: NegotiationRequest):
    """Draft and send negotiation emails"""
    if coordinator is None:
        raise HTTPException(status_code=503, detail="Service not ready")
    
    try:
        # Convert request data
        listing = CarListing(**request.listing)
        
        # Execute negotiation workflow
        result = await coordinator.execute_negotiation_workflow(
            listing=listing,
            user_info=request.user_info,
            negotiation_params=request.negotiation_params
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Negotiation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/tasks")
async def get_active_tasks():
    """Get currently active tasks"""
    if coordinator is None:
        raise HTTPException(status_code=503, detail="Service not ready")
    
    return coordinator.get_active_tasks()

@app.get("/history")
async def get_workflow_history(limit: int = 10):
    """Get recent workflow history"""
    if coordinator is None:
        raise HTTPException(status_code=503, detail="Service not ready")
    
    return coordinator.get_workflow_history(limit)

@app.post("/search/batch")
async def batch_search_cars(requests: List[CarSearchRequest]):
    """Execute multiple searches in parallel"""
    if coordinator is None:
        raise HTTPException(status_code=503, detail="Service not ready")
    
    try:
        # Convert requests to SearchRequest models
        search_requests = []
        for req in requests:
            preferences = UserPreferences(
                max_price=req.max_price,
                min_price=req.min_price,
                max_mileage=req.max_mileage,
                min_year=req.min_year,
                max_year=req.max_year,
                makes=req.makes,
                models=req.models,
                fuel_types=req.fuel_types,
                transmission_types=req.transmission_types,
                conditions=req.conditions,
                max_distance_miles=req.max_distance_miles,
                zip_code=req.zip_code,
                must_have_features=req.must_have_features,
                avoid_features=req.avoid_features
            )
            
            search_request = SearchRequest(
                preferences=preferences,
                max_results=req.max_results,
                sources=req.sources
            )
            search_requests.append(search_request)
        
        # Execute parallel searches
        results = await coordinator.execute_parallel_search(search_requests)
        
        return {
            "batch_id": f"batch_{len(results)}",
            "results": results,
            "total_searches": len(results)
        }
        
    except Exception as e:
        logger.error(f"Batch search failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Example usage endpoints
@app.get("/examples/search")
async def get_search_examples():
    """Get example search requests"""
    return {
        "basic_search": {
            "max_price": 25000,
            "min_year": 2018,
            "max_mileage": 50000,
            "makes": ["Toyota", "Honda"],
            "zip_code": "90210"
        },
        "luxury_search": {
            "max_price": 60000,
            "min_year": 2020,
            "max_mileage": 30000,
            "makes": ["BMW", "Mercedes", "Audi"],
            "must_have_features": ["leather seats", "navigation", "backup camera"]
        },
        "budget_search": {
            "max_price": 15000,
            "min_year": 2015,
            "max_mileage": 80000,
            "makes": ["Toyota", "Honda", "Nissan"],
            "avoid_features": ["accident", "salvage"]
        }
    }

@app.get("/examples/negotiation")
async def get_negotiation_examples():
    """Get example negotiation requests"""
    return {
        "friendly_negotiation": {
            "user_info": {
                "name": "John Smith",
                "email": "john@example.com",
                "phone": "555-1234"
            },
            "negotiation_params": {
                "strategy": "friendly_inquiry",
                "tone": "professional",
                "proposed_price": 22000,
                "send_email": False
            }
        },
        "aggressive_negotiation": {
            "user_info": {
                "name": "Jane Doe",
                "email": "jane@example.com",
                "phone": "555-5678"
            },
            "negotiation_params": {
                "strategy": "price_focused",
                "tone": "assertive",
                "proposed_price": 20000,
                "send_email": False
            }
        }
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
