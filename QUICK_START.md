# 🚀 Quick Start Guide - Car Finder Agent Network

Get your Car Finder system up and running in just a few minutes!

## 📋 Prerequisites

- **Python 3.8+** installed
- **OpenAI API key** (get from [OpenAI Platform](https://platform.openai.com/api-keys))
- **Chrome browser** (for web scraping)

## ⚡ Quick Setup (3 Steps)

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Set Up Environment Variables

**Option A: Interactive Setup (Recommended)**
```bash
# Run the interactive setup script
python setup_env.py
```

**Option B: Manual Setup**
Create a `.env` file in your project directory:
```env
OPENAI_API_KEY=sk-your-actual-api-key-here
EMAIL_USERNAME=your_email@gmail.com
EMAIL_PASSWORD=your_app_password_here
```

**Option C: Command Line (Temporary)**
```bash
# Windows
set OPENAI_API_KEY=sk-your-actual-api-key-here

# Linux/Mac
export OPENAI_API_KEY="sk-your-actual-api-key-here"
```

### Step 3: Verify Setup
```bash
python verify_env.py
```

## 🎯 Running the Application

### Option 1: API Server
```bash
python main.py
```
- Runs on `http://localhost:8000`
- Provides REST API endpoints
- Includes interactive API documentation

### Option 2: Web Interface
```bash
python web_interface.py
```
- Runs on `http://localhost:8001`
- User-friendly web interface
- Search form and results display

### Option 3: Example Usage
```bash
python example_usage.py
```
- Demonstrates the system capabilities
- Shows search and negotiation workflows

## 🔧 Environment Variables Reference

| Variable | Required | Description | Default |
|----------|----------|-------------|---------|
| `OPENAI_API_KEY` | ✅ Yes | OpenAI API key for AI agents | - |
| `EMAIL_USERNAME` | ❌ No | Email for sending negotiations | - |
| `EMAIL_PASSWORD` | ❌ No | Email app password | - |
| `SCRAPING_DELAY` | ❌ No | Delay between requests (seconds) | 1 |
| `MAX_CONCURRENT_REQUESTS` | ❌ No | Max concurrent scraping requests | 5 |
| `MAX_LISTINGS_PER_SEARCH` | ❌ No | Max listings per search | 50 |
| `FILTER_CONFIDENCE_THRESHOLD` | ❌ No | Min confidence for filtering (0.0-1.0) | 0.7 |

## 🚨 Troubleshooting

### Common Issues

**"OpenAI API key not found"**
- Make sure you've set the `OPENAI_API_KEY` environment variable
- Check that the key starts with `sk-` and is ~50+ characters long

**"Module not found" errors**
- Run `pip install -r requirements.txt` to install dependencies
- Make sure you're using Python 3.8+

**"Chrome driver not found"**
- Install Chrome browser
- The system will automatically download the ChromeDriver

**"Email sending failed"**
- Use an app password, not your regular email password
- For Gmail: Generate at [Google Account Security](https://myaccount.google.com/apppasswords)

### Getting Help

1. **Check the logs** for specific error messages
2. **Run verification**: `python verify_env.py`
3. **Test API connection** with a simple call
4. **Check the documentation** in `README.md`

## 📚 Next Steps

Once you have the basic setup working:

1. **Explore the API** at `http://localhost:8000/docs`
2. **Try the web interface** at `http://localhost:8001`
3. **Run example searches** with `python example_usage.py`
4. **Customize settings** in your `.env` file
5. **Read the full documentation** in `README.md`

## 🎉 Success!

If everything is working, you should see:
- ✅ Environment variables loaded
- ✅ API connection successful
- ✅ All agents initialized
- ✅ System ready to use

Happy car hunting! 🚗
