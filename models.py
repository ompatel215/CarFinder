"""
Data models for the Car Finder Agent Network
"""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum

class CarCondition(str, Enum):
    EXCELLENT = "excellent"
    GOOD = "good"
    FAIR = "fair"
    POOR = "poor"

class FuelType(str, Enum):
    GASOLINE = "gasoline"
    DIESEL = "diesel"
    HYBRID = "hybrid"
    ELECTRIC = "electric"

class TransmissionType(str, Enum):
    MANUAL = "manual"
    AUTOMATIC = "automatic"
    CVT = "cvt"

class UserPreferences(BaseModel):
    """User preferences for car filtering"""
    max_price: Optional[float] = None
    min_price: Optional[float] = None
    max_mileage: Optional[int] = None
    min_year: Optional[int] = None
    max_year: Optional[int] = None
    makes: Optional[List[str]] = None
    models: Optional[List[str]] = None
    fuel_types: Optional[List[FuelType]] = None
    transmission_types: Optional[List[TransmissionType]] = None
    conditions: Optional[List[CarCondition]] = None
    max_distance_miles: Optional[int] = None
    zip_code: Optional[str] = None
    must_have_features: Optional[List[str]] = None
    avoid_features: Optional[List[str]] = None

class CarListing(BaseModel):
    """Individual car listing data"""
    id: str
    title: str
    price: float
    mileage: Optional[int] = None
    year: Optional[int] = None
    make: Optional[str] = None
    model: Optional[str] = None
    condition: Optional[CarCondition] = None
    fuel_type: Optional[FuelType] = None
    transmission: Optional[TransmissionType] = None
    location: Optional[str] = None
    zip_code: Optional[str] = None
    description: Optional[str] = None
    features: Optional[List[str]] = None
    images: Optional[List[str]] = None
    seller_name: Optional[str] = None
    seller_contact: Optional[str] = None
    listing_url: str
    source: str  # e.g., "craigslist", "autotrader", "cars.com"
    scraped_at: datetime = Field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        return self.dict()

class FilteredListing(BaseModel):
    """Car listing with filtering results"""
    listing: CarListing
    match_score: float = Field(ge=0.0, le=1.0)
    matched_preferences: List[str] = []
    unmatched_preferences: List[str] = []
    confidence: float = Field(ge=0.0, le=1.0)
    reasoning: str = ""

class NegotiationEmail(BaseModel):
    """Email draft for car negotiation"""
    to_email: str
    subject: str
    body: str
    listing: CarListing
    user_name: str
    user_phone: Optional[str] = None
    user_email: Optional[str] = None
    proposed_price: Optional[float] = None
    negotiation_strategy: str = ""
    tone: str = "professional"  # professional, friendly, assertive
    created_at: datetime = Field(default_factory=datetime.now)

class SearchRequest(BaseModel):
    """Request for car search"""
    preferences: UserPreferences
    search_terms: Optional[List[str]] = None
    max_results: int = 50
    sources: Optional[List[str]] = None  # Which sites to search

class AgentTask(BaseModel):
    """Task for agent execution"""
    task_id: str
    task_type: str  # "scrape", "filter", "negotiate"
    payload: Dict[str, Any]
    status: str = "pending"  # pending, in_progress, completed, failed
    created_at: datetime = Field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    result: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None
