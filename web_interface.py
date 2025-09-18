"""
Simple web interface for the Car Finder Agent Network
"""
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import uvicorn
from typing import Optional, List
import json

# Create a separate FastAPI app for the web interface
app = FastAPI(title="Car Finder Web Interface")

# Templates
templates = Jinja2Templates(directory="templates")

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Home page with search form"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/search", response_class=HTMLResponse)
async def search_cars(
    request: Request,
    max_price: Optional[float] = Form(None),
    min_price: Optional[float] = Form(None),
    max_mileage: Optional[int] = Form(None),
    min_year: Optional[int] = Form(None),
    max_year: Optional[int] = Form(None),
    makes: Optional[str] = Form(None),
    zip_code: Optional[str] = Form(None),
    must_have_features: Optional[str] = Form(None)
):
    """Process search form and display results"""
    # Parse makes and features
    makes_list = [make.strip() for make in makes.split(",")] if makes else None
    features_list = [feature.strip() for feature in must_have_features.split(",")] if must_have_features else None
    
    # Create search request
    search_data = {
        "max_price": max_price,
        "min_price": min_price,
        "max_mileage": max_mileage,
        "min_year": min_year,
        "max_year": max_year,
        "makes": makes_list,
        "zip_code": zip_code,
        "must_have_features": features_list,
        "max_results": 20
    }
    
    # Here you would call the API to perform the search
    # For now, we'll show a placeholder
    results = {
        "status": "demo",
        "message": "This is a demo interface. Connect to the API to get real results.",
        "search_data": search_data
    }
    
    return templates.TemplateResponse("results.html", {
        "request": request,
        "results": results,
        "search_data": search_data
    })

if __name__ == "__main__":
    uvicorn.run("web_interface:app", host="0.0.0.0", port=8001, reload=True)
