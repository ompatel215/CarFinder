"""
Scraping Agent for collecting car listings from various sources
"""
import asyncio
import aiohttp
import re
from typing import List, Dict, Any, Optional
from bs4 import BeautifulSoup
from langchain.tools import BaseTool
from langchain.schema import BaseMessage
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from urllib.parse import urljoin, urlparse
import json
import logging

from .base_agent import BaseAgent
from models import CarListing, SearchRequest, AgentTask
from config import settings

logger = logging.getLogger(__name__)

class WebScrapingTool(BaseTool):
    """Tool for scraping car listings from websites"""
    
    name = "scrape_car_listings"
    description = "Scrape car listings from various car listing websites"
    
    def __init__(self):
        super().__init__()
        self.session = None
    
    async def _arun(self, search_urls: str, max_results: int = 50) -> str:
        """Async run method for scraping"""
        urls = json.loads(search_urls)
        results = []
        
        async with aiohttp.ClientSession() as session:
            tasks = []
            for url in urls:
                task = self._scrape_single_site(session, url, max_results // len(urls))
                tasks.append(task)
            
            site_results = await asyncio.gather(*tasks, return_exceptions=True)
            
            for site_result in site_results:
                if isinstance(site_result, list):
                    results.extend(site_result)
                elif isinstance(site_result, Exception):
                    logger.error(f"Scraping error: {site_result}")
        
        return json.dumps([listing.dict() for listing in results[:max_results]])
    
    def _run(self, search_urls: str, max_results: int = 50) -> str:
        """Synchronous run method"""
        return asyncio.run(self._arun(search_urls, max_results))
    
    async def _scrape_single_site(self, session: aiohttp.ClientSession, url: str, max_results: int) -> List[CarListing]:
        """Scrape a single car listing site"""
        try:
            # Determine site type and use appropriate scraper
            domain = urlparse(url).netloc.lower()
            
            if 'craigslist' in domain:
                return await self._scrape_craigslist(session, url, max_results)
            elif 'autotrader' in domain:
                return await self._scrape_autotrader(session, url, max_results)
            elif 'cars.com' in domain:
                return await self._scrape_cars_com(session, url, max_results)
            else:
                return await self._scrape_generic(session, url, max_results)
                
        except Exception as e:
            logger.error(f"Error scraping {url}: {e}")
            return []
    
    async def _scrape_craigslist(self, session: aiohttp.ClientSession, url: str, max_results: int) -> List[CarListing]:
        """Scrape Craigslist car listings"""
        listings = []
        
        try:
            async with session.get(url) as response:
                if response.status == 200:
                    html = await response.text()
                    soup = BeautifulSoup(html, 'html.parser')
                    
                    # Find listing links
                    listing_links = soup.find_all('a', class_='result-title')
                    
                    for link in listing_links[:max_results]:
                        listing_url = urljoin(url, link['href'])
                        listing_data = await self._scrape_craigslist_listing(session, listing_url)
                        if listing_data:
                            listings.append(listing_data)
                            
        except Exception as e:
            logger.error(f"Error scraping Craigslist: {e}")
        
        return listings
    
    async def _scrape_craigslist_listing(self, session: aiohttp.ClientSession, listing_url: str) -> Optional[CarListing]:
        """Scrape individual Craigslist listing"""
        try:
            async with session.get(listing_url) as response:
                if response.status == 200:
                    html = await response.text()
                    soup = BeautifulSoup(html, 'html.parser')
                    
                    # Extract listing data
                    title_elem = soup.find('span', {'id': 'titletextonly'})
                    price_elem = soup.find('span', {'class': 'price'})
                    description_elem = soup.find('section', {'id': 'postingbody'})
                    
                    if not title_elem:
                        return None
                    
                    title = title_elem.get_text().strip()
                    price_text = price_elem.get_text().strip() if price_elem else "0"
                    price = float(re.sub(r'[^\d.]', '', price_text)) if price_text != "0" else 0
                    description = description_elem.get_text().strip() if description_elem else ""
                    
                    # Extract basic info from title
                    make_model = self._extract_make_model(title)
                    year = self._extract_year(title)
                    
                    return CarListing(
                        id=f"cl_{hash(listing_url)}",
                        title=title,
                        price=price,
                        year=year,
                        make=make_model.get('make'),
                        model=make_model.get('model'),
                        description=description,
                        listing_url=listing_url,
                        source="craigslist"
                    )
                    
        except Exception as e:
            logger.error(f"Error scraping Craigslist listing {listing_url}: {e}")
        
        return None
    
    async def _scrape_autotrader(self, session: aiohttp.ClientSession, url: str, max_results: int) -> List[CarListing]:
        """Scrape AutoTrader listings using Selenium for dynamic content"""
        listings = []
        
        try:
            # Setup Chrome driver
            chrome_options = Options()
            chrome_options.add_argument("--headless")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            
            driver = webdriver.Chrome(options=chrome_options)
            driver.get(url)
            
            # Wait for listings to load
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CLASS_NAME, "inventory-listing"))
            )
            
            # Find listing elements
            listing_elements = driver.find_elements(By.CLASS_NAME, "inventory-listing")[:max_results]
            
            for element in listing_elements:
                try:
                    # Extract data from each listing
                    title_elem = element.find_element(By.CLASS_NAME, "inventory-listing-title")
                    price_elem = element.find_element(By.CLASS_NAME, "first-price")
                    link_elem = element.find_element(By.TAG_NAME, "a")
                    
                    title = title_elem.text
                    price_text = price_elem.text
                    listing_url = link_elem.get_attribute("href")
                    
                    price = float(re.sub(r'[^\d.]', '', price_text))
                    
                    # Extract make, model, year from title
                    make_model = self._extract_make_model(title)
                    year = self._extract_year(title)
                    
                    listing = CarListing(
                        id=f"at_{hash(listing_url)}",
                        title=title,
                        price=price,
                        year=year,
                        make=make_model.get('make'),
                        model=make_model.get('model'),
                        listing_url=listing_url,
                        source="autotrader"
                    )
                    
                    listings.append(listing)
                    
                except Exception as e:
                    logger.error(f"Error parsing AutoTrader listing: {e}")
                    continue
            
            driver.quit()
            
        except Exception as e:
            logger.error(f"Error scraping AutoTrader: {e}")
        
        return listings
    
    async def _scrape_cars_com(self, session: aiohttp.ClientSession, url: str, max_results: int) -> List[CarListing]:
        """Scrape Cars.com listings"""
        # Similar implementation to AutoTrader but for Cars.com
        # This would use Selenium for dynamic content
        return []
    
    async def _scrape_generic(self, session: aiohttp.ClientSession, url: str, max_results: int) -> List[CarListing]:
        """Generic scraper for unknown sites"""
        # Basic implementation that looks for common car listing patterns
        return []
    
    def _extract_make_model(self, title: str) -> Dict[str, Optional[str]]:
        """Extract make and model from title"""
        # Common car makes
        makes = ['Toyota', 'Honda', 'Ford', 'Chevrolet', 'BMW', 'Mercedes', 'Audi', 
                'Nissan', 'Hyundai', 'Kia', 'Mazda', 'Subaru', 'Volkswagen', 'Lexus',
                'Acura', 'Infiniti', 'Cadillac', 'Lincoln', 'Buick', 'GMC', 'Ram',
                'Jeep', 'Dodge', 'Chrysler', 'Porsche', 'Jaguar', 'Land Rover', 'Volvo']
        
        title_upper = title.upper()
        for make in makes:
            if make.upper() in title_upper:
                # Try to extract model (next word after make)
                make_index = title_upper.find(make.upper())
                remaining = title[make_index + len(make):].strip()
                model = remaining.split()[0] if remaining.split() else None
                return {'make': make, 'model': model}
        
        return {'make': None, 'model': None}
    
    def _extract_year(self, title: str) -> Optional[int]:
        """Extract year from title"""
        year_match = re.search(r'\b(19|20)\d{2}\b', title)
        if year_match:
            return int(year_match.group())
        return None

class ScrapingAgent(BaseAgent):
    """Agent responsible for scraping car listings from various sources"""
    
    def __init__(self, openai_api_key: str):
        super().__init__(
            name="ScrapingAgent",
            description="Scrapes car listings from various websites and marketplaces",
            openai_api_key=openai_api_key
        )
    
    def _initialize_tools(self) -> List[BaseTool]:
        """Initialize scraping-specific tools"""
        return [WebScrapingTool()]
    
    def _get_system_prompt(self) -> str:
        """Get system prompt for scraping agent"""
        return """You are a specialized car listing scraping agent. Your job is to:

1. Scrape car listings from various websites (Craigslist, AutoTrader, Cars.com, etc.)
2. Extract relevant information: price, make, model, year, mileage, condition, location
3. Clean and normalize the data
4. Return structured car listing data

When scraping:
- Be respectful of website terms of service
- Use appropriate delays between requests
- Handle errors gracefully
- Extract as much relevant information as possible
- Focus on accuracy over speed

Always return the scraped data in a structured format that can be easily processed by other agents."""

    async def _process_task(self, task: AgentTask) -> Dict[str, Any]:
        """Process scraping task"""
        search_request = SearchRequest(**task.payload)
        
        # Generate search URLs based on preferences
        search_urls = self._generate_search_urls(search_request)
        
        # Use the scraping tool
        result = await self.agent_executor.ainvoke({
            "input": f"Scrape car listings from these URLs: {json.dumps(search_urls)}. "
                    f"Maximum results: {search_request.max_results}. "
                    f"Focus on cars matching these preferences: {search_request.preferences.dict()}"
        })
        
        # Parse the results
        listings_data = json.loads(result["output"])
        listings = [CarListing(**data) for data in listings_data]
        
        return {
            "listings": [listing.dict() for listing in listings],
            "total_found": len(listings),
            "sources_searched": list(set(urlparse(url).netloc for url in search_urls))
        }
    
    def _generate_search_urls(self, search_request: SearchRequest) -> List[str]:
        """Generate search URLs based on user preferences"""
        urls = []
        prefs = search_request.preferences
        
        # Craigslist URL generation
        if prefs.zip_code:
            cl_url = f"https://{prefs.zip_code[:2]}.craigslist.org/search/cta"
            params = []
            if prefs.max_price:
                params.append(f"max_price={int(prefs.max_price)}")
            if prefs.min_price:
                params.append(f"min_price={int(prefs.min_price)}")
            if prefs.min_year:
                params.append(f"min_auto_year={prefs.min_year}")
            if prefs.max_mileage:
                params.append(f"max_auto_miles={prefs.max_mileage}")
            if prefs.makes:
                for make in prefs.makes:
                    params.append(f"auto_make_model={make}")
            
            if params:
                cl_url += "?" + "&".join(params)
            urls.append(cl_url)
        
        # AutoTrader URL generation
        at_url = "https://www.autotrader.com/cars-for-sale/all-cars"
        params = []
        if prefs.zip_code:
            params.append(f"zip={prefs.zip_code}")
        if prefs.max_price:
            params.append(f"maxPrice={int(prefs.max_price)}")
        if prefs.min_price:
            params.append(f"minPrice={int(prefs.min_price)}")
        if prefs.makes:
            params.append(f"makeCodeList={','.join(prefs.makes)}")
        if prefs.min_year:
            params.append(f"startYear={prefs.min_year}")
        if prefs.max_year:
            params.append(f"endYear={prefs.max_year}")
        
        if params:
            at_url += "?" + "&".join(params)
        urls.append(at_url)
        
        return urls
