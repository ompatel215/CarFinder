"""
Filtering Agent for matching car listings with user preferences
"""
import json
import math
from typing import List, Dict, Any, Optional
from langchain.tools import BaseTool
from langchain.schema import BaseMessage

from .base_agent import BaseAgent
from models import CarListing, UserPreferences, FilteredListing, AgentTask
from config import settings

class CarFilteringTool(BaseTool):
    """Tool for filtering car listings based on user preferences"""
    
    name = "filter_car_listings"
    description = "Filter and score car listings based on user preferences"
    
    def _run(self, listings_json: str, preferences_json: str) -> str:
        """Filter car listings based on user preferences"""
        try:
            listings_data = json.loads(listings_json)
            preferences_data = json.loads(preferences_json)
            
            listings = [CarListing(**data) for data in listings_data]
            preferences = UserPreferences(**preferences_data)
            
            filtered_listings = []
            
            for listing in listings:
                filtered_listing = self._filter_single_listing(listing, preferences)
                if filtered_listing.confidence >= settings.filter_confidence_threshold:
                    filtered_listings.append(filtered_listing)
            
            # Sort by match score (highest first)
            filtered_listings.sort(key=lambda x: x.match_score, reverse=True)
            
            return json.dumps([listing.dict() for listing in filtered_listings])
            
        except Exception as e:
            return json.dumps({"error": str(e)})
    
    def _filter_single_listing(self, listing: CarListing, preferences: UserPreferences) -> FilteredListing:
        """Filter a single listing against preferences"""
        matched_preferences = []
        unmatched_preferences = []
        total_score = 0.0
        max_score = 0.0
        
        # Price filtering
        if preferences.max_price is not None:
            max_score += 1.0
            if listing.price <= preferences.max_price:
                matched_preferences.append("price_within_budget")
                total_score += 1.0
            else:
                unmatched_preferences.append("price_over_budget")
        
        if preferences.min_price is not None:
            max_score += 1.0
            if listing.price >= preferences.min_price:
                matched_preferences.append("price_above_minimum")
                total_score += 1.0
            else:
                unmatched_preferences.append("price_below_minimum")
        
        # Year filtering
        if preferences.min_year is not None and listing.year is not None:
            max_score += 1.0
            if listing.year >= preferences.min_year:
                matched_preferences.append("year_acceptable")
                total_score += 1.0
            else:
                unmatched_preferences.append("year_too_old")
        
        if preferences.max_year is not None and listing.year is not None:
            max_score += 1.0
            if listing.year <= preferences.max_year:
                matched_preferences.append("year_within_range")
                total_score += 1.0
            else:
                unmatched_preferences.append("year_too_new")
        
        # Mileage filtering
        if preferences.max_mileage is not None and listing.mileage is not None:
            max_score += 1.0
            if listing.mileage <= preferences.max_mileage:
                matched_preferences.append("mileage_acceptable")
                total_score += 1.0
            else:
                unmatched_preferences.append("mileage_too_high")
        
        # Make filtering
        if preferences.makes is not None and listing.make is not None:
            max_score += 1.0
            if listing.make.lower() in [make.lower() for make in preferences.makes]:
                matched_preferences.append("make_preferred")
                total_score += 1.0
            else:
                unmatched_preferences.append("make_not_preferred")
        
        # Model filtering
        if preferences.models is not None and listing.model is not None:
            max_score += 1.0
            if listing.model.lower() in [model.lower() for model in preferences.models]:
                matched_preferences.append("model_preferred")
                total_score += 1.0
            else:
                unmatched_preferences.append("model_not_preferred")
        
        # Fuel type filtering
        if preferences.fuel_types is not None and listing.fuel_type is not None:
            max_score += 1.0
            if listing.fuel_type in preferences.fuel_types:
                matched_preferences.append("fuel_type_preferred")
                total_score += 1.0
            else:
                unmatched_preferences.append("fuel_type_not_preferred")
        
        # Transmission filtering
        if preferences.transmission_types is not None and listing.transmission is not None:
            max_score += 1.0
            if listing.transmission in preferences.transmission_types:
                matched_preferences.append("transmission_preferred")
                total_score += 1.0
            else:
                unmatched_preferences.append("transmission_not_preferred")
        
        # Condition filtering
        if preferences.conditions is not None and listing.condition is not None:
            max_score += 1.0
            if listing.condition in preferences.conditions:
                matched_preferences.append("condition_acceptable")
                total_score += 1.0
            else:
                unmatched_preferences.append("condition_not_acceptable")
        
        # Feature filtering
        if preferences.must_have_features is not None and listing.features is not None:
            max_score += 1.0
            has_all_features = all(
                any(feature.lower() in listing_feature.lower() 
                    for listing_feature in listing.features)
                for feature in preferences.must_have_features
            )
            if has_all_features:
                matched_preferences.append("has_required_features")
                total_score += 1.0
            else:
                unmatched_preferences.append("missing_required_features")
        
        # Avoid features filtering
        if preferences.avoid_features is not None and listing.features is not None:
            max_score += 1.0
            has_avoided_features = any(
                any(feature.lower() in listing_feature.lower() 
                    for listing_feature in listing.features)
                for feature in preferences.avoid_features
            )
            if not has_avoided_features:
                matched_preferences.append("no_avoided_features")
                total_score += 1.0
            else:
                unmatched_preferences.append("has_avoided_features")
        
        # Calculate match score and confidence
        match_score = total_score / max_score if max_score > 0 else 0.0
        
        # Calculate confidence based on how many preferences were applicable
        applicable_preferences = max_score
        confidence = applicable_preferences / 10.0 if applicable_preferences > 0 else 0.0  # Normalize to 0-1
        
        # Generate reasoning
        reasoning = self._generate_reasoning(matched_preferences, unmatched_preferences, match_score)
        
        return FilteredListing(
            listing=listing,
            match_score=match_score,
            matched_preferences=matched_preferences,
            unmatched_preferences=unmatched_preferences,
            confidence=confidence,
            reasoning=reasoning
        )
    
    def _generate_reasoning(self, matched: List[str], unmatched: List[str], score: float) -> str:
        """Generate human-readable reasoning for the filtering decision"""
        if score >= 0.8:
            return f"Excellent match! This car meets {len(matched)} out of {len(matched) + len(unmatched)} preferences."
        elif score >= 0.6:
            return f"Good match. This car meets {len(matched)} out of {len(matched) + len(unmatched)} preferences."
        elif score >= 0.4:
            return f"Fair match. This car meets {len(matched)} out of {len(matched) + len(unmatched)} preferences."
        else:
            return f"Poor match. This car only meets {len(matched)} out of {len(matched) + len(unmatched)} preferences."

class AdvancedFilteringTool(BaseTool):
    """Advanced filtering tool with ML-like scoring"""
    
    name = "advanced_car_filtering"
    description = "Advanced filtering with weighted scoring and similarity matching"
    
    def _run(self, listings_json: str, preferences_json: str) -> str:
        """Advanced filtering with weighted preferences"""
        try:
            listings_data = json.loads(listings_json)
            preferences_data = json.loads(preferences_json)
            
            listings = [CarListing(**data) for data in listings_data]
            preferences = UserPreferences(**preferences_data)
            
            filtered_listings = []
            
            for listing in listings:
                score = self._calculate_advanced_score(listing, preferences)
                if score >= settings.filter_confidence_threshold:
                    filtered_listing = FilteredListing(
                        listing=listing,
                        match_score=score,
                        matched_preferences=[],
                        unmatched_preferences=[],
                        confidence=score,
                        reasoning=f"Advanced score: {score:.2f}"
                    )
                    filtered_listings.append(filtered_listing)
            
            # Sort by score
            filtered_listings.sort(key=lambda x: x.match_score, reverse=True)
            
            return json.dumps([listing.dict() for listing in filtered_listings])
            
        except Exception as e:
            return json.dumps({"error": str(e)})
    
    def _calculate_advanced_score(self, listing: CarListing, preferences: UserPreferences) -> float:
        """Calculate advanced weighted score"""
        score = 0.0
        total_weight = 0.0
        
        # Price scoring (weight: 0.3)
        if preferences.max_price is not None:
            total_weight += 0.3
            if listing.price <= preferences.max_price:
                # Linear scoring based on how close to max price
                price_ratio = listing.price / preferences.max_price
                score += 0.3 * (1.0 - price_ratio * 0.5)  # Bonus for being well under budget
            else:
                # Penalty for being over budget
                overage_ratio = (listing.price - preferences.max_price) / preferences.max_price
                score += 0.3 * max(0, 1.0 - overage_ratio)
        
        # Year scoring (weight: 0.2)
        if preferences.min_year is not None and listing.year is not None:
            total_weight += 0.2
            if listing.year >= preferences.min_year:
                # Bonus for newer cars
                year_bonus = min(0.1, (listing.year - preferences.min_year) * 0.01)
                score += 0.2 + year_bonus
            else:
                score += 0.2 * max(0, (listing.year - preferences.min_year + 5) / 5)
        
        # Mileage scoring (weight: 0.2)
        if preferences.max_mileage is not None and listing.mileage is not None:
            total_weight += 0.2
            if listing.mileage <= preferences.max_mileage:
                # Linear scoring based on mileage
                mileage_ratio = listing.mileage / preferences.max_mileage
                score += 0.2 * (1.0 - mileage_ratio * 0.3)
            else:
                # Penalty for high mileage
                overage_ratio = (listing.mileage - preferences.max_mileage) / preferences.max_mileage
                score += 0.2 * max(0, 1.0 - overage_ratio)
        
        # Make/Model scoring (weight: 0.15)
        if preferences.makes is not None and listing.make is not None:
            total_weight += 0.15
            if listing.make.lower() in [make.lower() for make in preferences.makes]:
                score += 0.15
                # Bonus for preferred model
                if preferences.models is not None and listing.model is not None:
                    if listing.model.lower() in [model.lower() for model in preferences.models]:
                        score += 0.05
        
        # Features scoring (weight: 0.15)
        if preferences.must_have_features is not None and listing.features is not None:
            total_weight += 0.15
            feature_matches = sum(
                1 for feature in preferences.must_have_features
                if any(feature.lower() in listing_feature.lower() 
                      for listing_feature in listing.features)
            )
            feature_score = feature_matches / len(preferences.must_have_features)
            score += 0.15 * feature_score
        
        # Normalize score
        return score / total_weight if total_weight > 0 else 0.0

class FilteringAgent(BaseAgent):
    """Agent responsible for filtering car listings based on user preferences"""
    
    def __init__(self, openai_api_key: str):
        super().__init__(
            name="FilteringAgent",
            description="Filters and scores car listings based on user preferences",
            openai_api_key=openai_api_key
        )
    
    def _initialize_tools(self) -> List[BaseTool]:
        """Initialize filtering-specific tools"""
        return [CarFilteringTool(), AdvancedFilteringTool()]
    
    def _get_system_prompt(self) -> str:
        """Get system prompt for filtering agent"""
        return """You are a specialized car listing filtering agent. Your job is to:

1. Analyze car listings against user preferences
2. Score each listing based on how well it matches preferences
3. Filter out listings that don't meet minimum requirements
4. Rank remaining listings by match quality
5. Provide detailed reasoning for filtering decisions

When filtering:
- Consider both hard requirements (must-haves) and soft preferences (nice-to-haves)
- Use weighted scoring for different preference categories
- Provide clear reasoning for why listings were included or excluded
- Focus on finding the best matches for the user's needs

Always return filtered results with scores and explanations that help users understand why each car was recommended."""

    async def _process_task(self, task: AgentTask) -> Dict[str, Any]:
        """Process filtering task"""
        listings_data = task.payload.get("listings", [])
        preferences_data = task.payload.get("preferences", {})
        
        # Use the filtering tool
        result = await self.agent_executor.ainvoke({
            "input": f"Filter these car listings based on user preferences. "
                    f"Listings: {json.dumps(listings_data)}. "
                    f"Preferences: {json.dumps(preferences_data)}. "
                    f"Use advanced filtering for better scoring."
        })
        
        # Parse the results
        filtered_data = json.loads(result["output"])
        filtered_listings = [FilteredListing(**data) for data in filtered_data]
        
        return {
            "filtered_listings": [listing.dict() for listing in filtered_listings],
            "total_matches": len(filtered_listings),
            "filtering_summary": {
                "high_confidence_matches": len([l for l in filtered_listings if l.confidence >= 0.8]),
                "medium_confidence_matches": len([l for l in filtered_listings if 0.6 <= l.confidence < 0.8]),
                "low_confidence_matches": len([l for l in filtered_listings if l.confidence < 0.6])
            }
        }
