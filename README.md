# 🚗 Car Finder Agent Network

An AI-powered car finding system that uses specialized agents to scrape listings, filter by preferences, and draft negotiation emails.

## 🤖 Agent Architecture

This system consists of three specialized AI agents working together:

### 1. **Scraping Agent**
- Searches multiple car listing websites (Craigslist, AutoTrader, Cars.com)
- Extracts detailed information from listings
- Handles different website structures and formats
- Uses both HTTP requests and Selenium for dynamic content

### 2. **Filtering Agent** 
- Matches car listings against user preferences
- Uses weighted scoring algorithms for ranking
- Provides detailed reasoning for filtering decisions
- Supports both basic and advanced filtering strategies

### 3. **Negotiator Agent**
- Drafts professional emails to car sellers
- Adapts communication style based on strategy
- Analyzes market conditions for pricing
- Supports multiple negotiation approaches (friendly, aggressive, quick-close)

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- OpenAI API key
- Chrome browser (for Selenium scraping)

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd CarFinder-1
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Set up environment variables**
```bash
export OPENAI_API_KEY="your_openai_api_key_here"
export EMAIL_USERNAME="your_email@gmail.com"
export EMAIL_PASSWORD="your_app_password"
```

4. **Run the API server**
```bash
python main.py
```

5. **Run the web interface** (optional)
```bash
python web_interface.py
```

## 📡 API Usage

### Search for Cars
```bash
curl -X POST "http://localhost:8000/search" \
  -H "Content-Type: application/json" \
  -d '{
    "max_price": 25000,
    "min_year": 2018,
    "max_mileage": 50000,
    "makes": ["Toyota", "Honda"],
    "zip_code": "90210"
  }'
```

### Draft Negotiation Email
```bash
curl -X POST "http://localhost:8000/negotiate" \
  -H "Content-Type: application/json" \
  -d '{
    "listing": {
      "id": "example_123",
      "title": "2019 Toyota Camry",
      "price": 22000,
      "year": 2019,
      "make": "Toyota",
      "model": "Camry",
      "listing_url": "https://example.com/listing",
      "source": "autotrader"
    },
    "user_info": {
      "name": "John Smith",
      "email": "john@example.com",
      "phone": "555-1234"
    },
    "negotiation_params": {
      "strategy": "friendly_inquiry",
      "proposed_price": 20000,
      "send_email": false
    }
  }'
```

## 🎯 Features

### Advanced Search Capabilities
- **Price Range**: Set minimum and maximum price limits
- **Year Range**: Filter by model years
- **Mileage**: Set maximum mileage thresholds
- **Make/Model**: Specify preferred manufacturers and models
- **Features**: Include/exclude specific features
- **Location**: Search by ZIP code with distance radius

### Intelligent Filtering
- **Weighted Scoring**: Different preferences have different importance weights
- **Confidence Levels**: Each match includes a confidence score
- **Detailed Reasoning**: Understand why each car was recommended
- **Market Analysis**: Considers local market conditions

### Professional Negotiation
- **Multiple Strategies**: Friendly inquiry, serious buyer, price-focused, quick close
- **Adaptive Tone**: Professional, friendly, or assertive communication
- **Market Research**: Analyzes comparable listings for pricing
- **Email Templates**: Professional, personalized email drafts

## 🏗️ System Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  Scraping Agent │    │ Filtering Agent │    │ Negotiator Agent│
│                 │    │                 │    │                 │
│ • Web Scraping  │───▶│ • Preference    │───▶│ • Email Drafting│
│ • Data Extraction│    │   Matching      │    │ • Strategy      │
│ • Multi-source  │    │ • Scoring       │    │   Analysis      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌─────────────────┐
                    │ Agent Coordinator│
                    │                 │
                    │ • Workflow Mgmt │
                    │ • Task Routing  │
                    │ • Result Aggregation│
                    └─────────────────┘
```

## 🔧 Configuration

The system can be configured through environment variables or the `config.py` file:

- **OpenAI API**: Set your OpenAI API key for LLM agents
- **Email Settings**: Configure SMTP for sending negotiation emails
- **Scraping Settings**: Adjust delays and concurrent request limits
- **Filtering Thresholds**: Set confidence levels for matching

## 📊 Monitoring

The system provides comprehensive monitoring:

- **Agent Status**: Check the health and capabilities of each agent
- **Active Tasks**: Monitor currently running tasks
- **Workflow History**: Review past search and negotiation workflows
- **System Health**: Overall system status and performance metrics

## 🛡️ Best Practices

### Web Scraping
- Respects website terms of service
- Uses appropriate delays between requests
- Handles errors gracefully
- Focuses on accuracy over speed

### Email Negotiation
- Professional and respectful communication
- Clear, compelling reasons for offers
- Maintains positive seller relationships
- Protects buyer interests

### Data Privacy
- No personal data is stored permanently
- All communications are logged for transparency
- User preferences are processed securely

## 🚧 Development

### Adding New Agents
1. Extend the `BaseAgent` class
2. Implement required abstract methods
3. Register the agent in the coordinator
4. Add appropriate tools and prompts

### Adding New Scraping Sources
1. Implement site-specific scraping logic
2. Add to the `WebScrapingTool`
3. Handle different data formats
4. Test with various listing types

### Customizing Filtering Logic
1. Modify scoring algorithms in `FilteringAgent`
2. Add new preference categories
3. Implement custom matching logic
4. Update confidence calculations

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📞 Support

For support, please open an issue in the GitHub repository or contact the development team.