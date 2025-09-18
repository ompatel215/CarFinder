"""
Negotiator Agent for drafting emails to car sellers
"""
import json
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Dict, Any, Optional
from langchain.tools import BaseTool
from langchain.schema import BaseMessage
from datetime import datetime

from .base_agent import BaseAgent
from models import CarListing, NegotiationEmail, FilteredListing, AgentTask
from config import settings

class EmailDraftingTool(BaseTool):
    """Tool for drafting negotiation emails to car sellers"""
    
    name = "draft_negotiation_email"
    description = "Draft professional negotiation emails to car sellers"
    
    def _run(self, listing_json: str, user_info_json: str, negotiation_params_json: str) -> str:
        """Draft a negotiation email"""
        try:
            listing_data = json.loads(listing_json)
            user_info = json.loads(user_info_json)
            negotiation_params = json.loads(negotiation_params_json)
            
            listing = CarListing(**listing_data)
            
            email = self._create_negotiation_email(listing, user_info, negotiation_params)
            
            return json.dumps(email.dict())
            
        except Exception as e:
            return json.dumps({"error": str(e)})
    
    def _create_negotiation_email(self, listing: CarListing, user_info: Dict[str, Any], 
                                 negotiation_params: Dict[str, Any]) -> NegotiationEmail:
        """Create a negotiation email for a car listing"""
        
        # Extract negotiation parameters
        proposed_price = negotiation_params.get("proposed_price")
        tone = negotiation_params.get("tone", "professional")
        strategy = negotiation_params.get("strategy", "friendly_inquiry")
        user_name = user_info.get("name", "Potential Buyer")
        user_phone = user_info.get("phone")
        user_email = user_info.get("email")
        
        # Generate subject line
        subject = self._generate_subject(listing, proposed_price, strategy)
        
        # Generate email body
        body = self._generate_email_body(listing, user_info, negotiation_params)
        
        return NegotiationEmail(
            to_email=listing.seller_contact or "seller@example.com",
            subject=subject,
            body=body,
            listing=listing,
            user_name=user_name,
            user_phone=user_phone,
            user_email=user_email,
            proposed_price=proposed_price,
            negotiation_strategy=strategy,
            tone=tone
        )
    
    def _generate_subject(self, listing: CarListing, proposed_price: Optional[float], 
                         strategy: str) -> str:
        """Generate email subject line"""
        if proposed_price and proposed_price < listing.price:
            return f"Interest in {listing.year} {listing.make} {listing.model} - ${proposed_price:,.0f} offer"
        else:
            return f"Interest in {listing.year} {listing.make} {listing.model} - Questions"
    
    def _generate_email_body(self, listing: CarListing, user_info: Dict[str, Any], 
                           negotiation_params: Dict[str, Any]) -> str:
        """Generate email body based on strategy and tone"""
        strategy = negotiation_params.get("strategy", "friendly_inquiry")
        tone = negotiation_params.get("tone", "professional")
        proposed_price = negotiation_params.get("proposed_price")
        user_name = user_info.get("name", "Potential Buyer")
        
        if strategy == "friendly_inquiry":
            return self._friendly_inquiry_email(listing, user_name, proposed_price, tone)
        elif strategy == "serious_buyer":
            return self._serious_buyer_email(listing, user_name, proposed_price, tone)
        elif strategy == "price_focused":
            return self._price_focused_email(listing, user_name, proposed_price, tone)
        elif strategy == "quick_close":
            return self._quick_close_email(listing, user_name, proposed_price, tone)
        else:
            return self._default_email(listing, user_name, proposed_price, tone)
    
    def _friendly_inquiry_email(self, listing: CarListing, user_name: str, 
                               proposed_price: Optional[float], tone: str) -> str:
        """Generate friendly inquiry email"""
        greeting = "Hi there!" if tone == "friendly" else "Hello,"
        
        email_body = f"""{greeting}

I hope this email finds you well. I came across your listing for the {listing.year} {listing.make} {listing.model} and I'm very interested in learning more about it.

I'm {user_name}, and I'm currently in the market for a reliable vehicle. Your car caught my attention because it seems to fit what I'm looking for perfectly.

I have a few questions about the vehicle:
- Could you tell me more about its maintenance history?
- Are there any known issues or recent repairs?
- Would it be possible to schedule a time to see the car in person?
- Is the price negotiable?"""

        if proposed_price and proposed_price < listing.price:
            email_body += f"\n\nI'm prepared to make a serious offer of ${proposed_price:,.0f} if the car is in the condition described. I understand this is below your asking price, but I'm hoping we can work something out that works for both of us."

        email_body += f"""

I'm a serious buyer and can move quickly if we can agree on terms. I'm also happy to provide references and proof of funds.

Thank you for your time, and I look forward to hearing from you soon.

Best regards,
{user_name}"""

        if proposed_price:
            email_body += f"\n\nP.S. I'm also available to discuss this offer by phone if you prefer."

        return email_body
    
    def _serious_buyer_email(self, listing: CarListing, user_name: str, 
                            proposed_price: Optional[float], tone: str) -> str:
        """Generate serious buyer email"""
        email_body = f"""Hello,

I am writing to express my serious interest in your {listing.year} {listing.make} {listing.model} listed at ${listing.price:,.0f}.

I am {user_name}, a qualified buyer with financing already approved. I have been actively searching for a vehicle that meets my specific requirements, and your listing appears to be an excellent match.

Key points about my offer:
- I am ready to proceed immediately upon agreement
- I have financing pre-approved and can close quickly
- I am prepared to provide proof of funds and references
- I am willing to work with your preferred timeline"""

        if proposed_price and proposed_price < listing.price:
            email_body += f"\n\nI would like to make a formal offer of ${proposed_price:,.0f} for this vehicle. This offer is based on my research of comparable vehicles in the area and takes into account the current market conditions."

        email_body += f"""

I would appreciate the opportunity to:
1. Schedule an inspection of the vehicle
2. Review all maintenance records
3. Discuss the terms of sale
4. Arrange for payment and transfer of ownership

I am available to meet at your convenience and can be flexible with timing. Please let me know your availability and preferred method of contact.

Thank you for your consideration.

Sincerely,
{user_name}"""

        return email_body
    
    def _price_focused_email(self, listing: CarListing, user_name: str, 
                            proposed_price: Optional[float], tone: str) -> str:
        """Generate price-focused negotiation email"""
        if not proposed_price:
            proposed_price = listing.price * 0.9  # Default 10% below asking
        
        email_body = f"""Hello,

I am interested in your {listing.year} {listing.make} {listing.model} and would like to discuss the price.

After researching similar vehicles in the area, I believe a fair market value for this car would be around ${proposed_price:,.0f}. This is based on:
- Comparable listings in the area
- Current market conditions
- The vehicle's age, mileage, and condition
- Recent sales data for similar vehicles

I am prepared to make a cash offer of ${proposed_price:,.0f} and can close the deal quickly. I have the funds available and can complete the transaction within 24-48 hours of agreement.

This offer is valid for 48 hours. If you're interested, please let me know and we can arrange for me to inspect the vehicle and finalize the sale.

Thank you for your time.

Best regards,
{user_name}"""

        return email_body
    
    def _quick_close_email(self, listing: CarListing, user_name: str, 
                          proposed_price: Optional[float], tone: str) -> str:
        """Generate quick close email"""
        email_body = f"""Hi,

I'm interested in your {listing.year} {listing.make} {listing.model} and I'm ready to buy today.

I'm {user_name} and I'm looking to purchase a vehicle immediately. I have cash in hand and can close the deal today if we can agree on terms.

Quick questions:
- Is the car available for immediate sale?
- Can I see it today?
- What's your best price for a quick cash sale?"""

        if proposed_price:
            email_body += f"\n\nI'm prepared to offer ${proposed_price:,.0f} cash today if the car is as described."

        email_body += f"""

I'm serious about buying and can move fast. Let me know if you're interested in a quick sale.

Thanks,
{user_name}"""

        return email_body
    
    def _default_email(self, listing: CarListing, user_name: str, 
                      proposed_price: Optional[float], tone: str) -> str:
        """Generate default professional email"""
        email_body = f"""Hello,

I am writing to express my interest in your {listing.year} {listing.make} {listing.model} listed for ${listing.price:,.0f}.

I am {user_name}, a serious buyer looking for a reliable vehicle. Your listing caught my attention and I would like to learn more about this car.

Could you please provide additional information about:
- The vehicle's condition and any known issues
- Maintenance history and service records
- Availability for inspection
- Negotiability of the asking price"""

        if proposed_price:
            email_body += f"\n\nI am prepared to make an offer of ${proposed_price:,.0f} if the vehicle meets my expectations."

        email_body += f"""

I am ready to move forward quickly if we can reach an agreement. Please let me know your availability and preferred method of contact.

Thank you for your time and consideration.

Best regards,
{user_name}"""

        return email_body

class EmailSendingTool(BaseTool):
    """Tool for sending emails"""
    
    name = "send_email"
    description = "Send negotiation emails to car sellers"
    
    def _run(self, email_json: str) -> str:
        """Send an email"""
        try:
            email_data = json.loads(email_json)
            email = NegotiationEmail(**email_data)
            
            # Create message
            msg = MIMEMultipart()
            msg['From'] = settings.email_username
            msg['To'] = email.to_email
            msg['Subject'] = email.subject
            
            # Add body
            msg.attach(MIMEText(email.body, 'plain'))
            
            # Send email
            server = smtplib.SMTP(settings.smtp_server, settings.smtp_port)
            server.starttls()
            server.login(settings.email_username, settings.email_password)
            text = msg.as_string()
            server.sendmail(settings.email_username, email.to_email, text)
            server.quit()
            
            return json.dumps({"status": "sent", "message": "Email sent successfully"})
            
        except Exception as e:
            return json.dumps({"status": "failed", "error": str(e)})

class NegotiationStrategyTool(BaseTool):
    """Tool for determining negotiation strategy"""
    
    name = "determine_negotiation_strategy"
    description = "Determine the best negotiation strategy based on listing and market conditions"
    
    def _run(self, listing_json: str, market_data_json: str) -> str:
        """Determine negotiation strategy"""
        try:
            listing_data = json.loads(listing_json)
            market_data = json.loads(market_data_json)
            
            listing = CarListing(**listing_data)
            
            strategy = self._analyze_listing_and_market(listing, market_data)
            
            return json.dumps(strategy)
            
        except Exception as e:
            return json.dumps({"error": str(e)})
    
    def _analyze_listing_and_market(self, listing: CarListing, market_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze listing and market to determine strategy"""
        strategy = {
            "recommended_strategy": "friendly_inquiry",
            "suggested_price": listing.price * 0.95,
            "confidence": 0.7,
            "reasoning": "Standard negotiation approach"
        }
        
        # Analyze listing age
        days_listed = market_data.get("days_listed", 0)
        if days_listed > 30:
            strategy["recommended_strategy"] = "price_focused"
            strategy["suggested_price"] = listing.price * 0.85
            strategy["reasoning"] = "Listing has been active for a while, seller may be motivated"
        
        # Analyze price vs market
        market_avg = market_data.get("market_average_price", listing.price)
        if listing.price > market_avg * 1.1:
            strategy["recommended_strategy"] = "price_focused"
            strategy["suggested_price"] = market_avg * 0.95
            strategy["reasoning"] = "Listing is priced above market average"
        
        # Analyze urgency indicators
        if market_data.get("seller_urgency", False):
            strategy["recommended_strategy"] = "quick_close"
            strategy["suggested_price"] = listing.price * 0.9
            strategy["reasoning"] = "Seller appears motivated for quick sale"
        
        return strategy

class NegotiatorAgent(BaseAgent):
    """Agent responsible for drafting and sending negotiation emails"""
    
    def __init__(self, openai_api_key: str):
        super().__init__(
            name="NegotiatorAgent",
            description="Drafts and sends negotiation emails to car sellers",
            openai_api_key=openai_api_key
        )
    
    def _initialize_tools(self) -> List[BaseTool]:
        """Initialize negotiation-specific tools"""
        return [EmailDraftingTool(), EmailSendingTool(), NegotiationStrategyTool()]
    
    def _get_system_prompt(self) -> str:
        """Get system prompt for negotiator agent"""
        return """You are a specialized car negotiation agent. Your job is to:

1. Analyze car listings and market conditions to determine negotiation strategy
2. Draft professional, persuasive emails to car sellers
3. Tailor communication style and approach based on the situation
4. Suggest appropriate pricing strategies
5. Send emails when requested

When negotiating:
- Be professional and respectful in all communications
- Research market conditions and comparable listings
- Adapt your strategy based on listing age, price, and seller behavior
- Provide clear, compelling reasons for your offers
- Maintain a positive relationship with sellers

Always draft emails that are likely to get a positive response while protecting the buyer's interests."""

    async def _process_task(self, task: AgentTask) -> Dict[str, Any]:
        """Process negotiation task"""
        task_type = task.payload.get("task_type", "draft_email")
        
        if task_type == "draft_email":
            return await self._draft_negotiation_email(task)
        elif task_type == "send_email":
            return await self._send_negotiation_email(task)
        elif task_type == "analyze_strategy":
            return await self._analyze_negotiation_strategy(task)
        else:
            raise ValueError(f"Unknown task type: {task_type}")
    
    async def _draft_negotiation_email(self, task: AgentTask) -> Dict[str, Any]:
        """Draft a negotiation email"""
        listing_data = task.payload.get("listing")
        user_info = task.payload.get("user_info", {})
        negotiation_params = task.payload.get("negotiation_params", {})
        
        result = await self.agent_executor.ainvoke({
            "input": f"Draft a negotiation email for this car listing: {json.dumps(listing_data)}. "
                    f"User info: {json.dumps(user_info)}. "
                    f"Negotiation parameters: {json.dumps(negotiation_params)}"
        })
        
        email_data = json.loads(result["output"])
        
        return {
            "email_draft": email_data,
            "status": "drafted"
        }
    
    async def _send_negotiation_email(self, task: AgentTask) -> Dict[str, Any]:
        """Send a negotiation email"""
        email_data = task.payload.get("email")
        
        result = await self.agent_executor.ainvoke({
            "input": f"Send this email: {json.dumps(email_data)}"
        })
        
        send_result = json.loads(result["output"])
        
        return {
            "send_result": send_result,
            "status": "sent" if send_result.get("status") == "sent" else "failed"
        }
    
    async def _analyze_negotiation_strategy(self, task: AgentTask) -> Dict[str, Any]:
        """Analyze negotiation strategy"""
        listing_data = task.payload.get("listing")
        market_data = task.payload.get("market_data", {})
        
        result = await self.agent_executor.ainvoke({
            "input": f"Analyze negotiation strategy for this listing: {json.dumps(listing_data)}. "
                    f"Market data: {json.dumps(market_data)}"
        })
        
        strategy = json.loads(result["output"])
        
        return {
            "strategy": strategy,
            "status": "analyzed"
        }
