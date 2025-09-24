# 🔧 Environment Variables Setup Guide

This guide will help you set up the required environment variables for the Car Finder Agent Network.

## 📋 Required Environment Variables

### 1. **OPENAI_API_KEY** (Required)
- **Purpose**: Powers all AI agents in the system
- **How to get**: Visit [OpenAI Platform](https://platform.openai.com/api-keys)
- **Format**: `sk-...` (starts with "sk-" and is ~50+ characters)

### 2. **EMAIL_USERNAME** (Optional - for sending emails)
- **Purpose**: Your email address for sending negotiation emails
- **Format**: `your_email@gmail.com`

### 3. **EMAIL_PASSWORD** (Optional - for sending emails)
- **Purpose**: App password for your email account
- **Note**: Use app password, not your regular password
- **Gmail**: Generate at [Google Account Security](https://myaccount.google.com/apppasswords)

## 🛠️ Setup Methods

### Method 1: Using .env File (Recommended)

1. **Create a `.env` file** in your project root:
```bash
# Create the file
touch .env
```

2. **Add your environment variables** to the `.env` file:
```env
# Required
OPENAI_API_KEY=sk-your-actual-api-key-here

# Optional (for email functionality)
EMAIL_USERNAME=your_email@gmail.com
EMAIL_PASSWORD=your_app_password_here

# Optional (customize as needed)
SCRAPING_DELAY=1
MAX_CONCURRENT_REQUESTS=5
MAX_LISTINGS_PER_SEARCH=50
FILTER_CONFIDENCE_THRESHOLD=0.7
```

### Method 2: Using Command Line (Windows)

```cmd
# Set environment variables (temporary for current session)
set OPENAI_API_KEY=sk-your-actual-api-key-here
set EMAIL_USERNAME=your_email@gmail.com
set EMAIL_PASSWORD=your_app_password_here

# Run the application
python main.py
```

### Method 3: Using Command Line (Linux/Mac)

```bash
# Set environment variables (temporary for current session)
export OPENAI_API_KEY="sk-your-actual-api-key-here"
export EMAIL_USERNAME="your_email@gmail.com"
export EMAIL_PASSWORD="your_app_password_here"

# Run the application
python main.py
```

### Method 4: Using PowerShell (Windows)

```powershell
# Set environment variables (temporary for current session)
$env:OPENAI_API_KEY="sk-your-actual-api-key-here"
$env:EMAIL_USERNAME="your_email@gmail.com"
$env:EMAIL_PASSWORD="your_app_password_here"

# Run the application
python main.py
```

## 🔐 Getting Your API Keys

### OpenAI API Key
1. Go to [OpenAI Platform](https://platform.openai.com/api-keys)
2. Sign in or create an account
3. Click "Create new secret key"
4. Copy the key (starts with `sk-`)
5. **Important**: Save it securely - you won't see it again!

### Gmail App Password (for email functionality)
1. Go to [Google Account Security](https://myaccount.google.com/apppasswords)
2. Sign in to your Google account
3. Click "App passwords" (you may need to enable 2FA first)
4. Select "Mail" and "Other (custom name)"
5. Enter "Car Finder" as the name
6. Copy the 16-character password

## ✅ Verification

### Test Your Setup
Run this command to verify your environment variables:

```python
# Create a test script
python -c "
import os
from config import settings

print('🔍 Environment Variables Check:')
print(f'OpenAI API Key: {\"✅ Set\" if settings.openai_api_key else \"❌ Missing\"}')
print(f'Email Username: {\"✅ Set\" if settings.email_username else \"❌ Not set (optional)\"}')
print(f'Email Password: {\"✅ Set\" if settings.email_password else \"❌ Not set (optional)\"}')

if settings.openai_api_key:
    print(f'API Key Length: {len(settings.openai_api_key)} characters')
    print(f'API Key Format: {\"✅ Valid\" if settings.openai_api_key.startswith(\"sk-\") else \"❌ Invalid\"}')
"
```

### Run the Example
```bash
# Test the system with example usage
python example_usage.py
```

## 🚨 Security Notes

1. **Never commit your `.env` file** to version control
2. **Keep your API keys secure** - don't share them
3. **Use app passwords** for email, not your regular password
4. **Rotate your keys** periodically for security

## 🐛 Troubleshooting

### Common Issues

**"OpenAI API key not found"**
- Make sure you've set the `OPENAI_API_KEY` environment variable
- Check that the key starts with `sk-` and is ~50+ characters long

**"Email password appears to be too short"**
- Use an app password, not your regular email password
- Gmail app passwords are 16 characters long

**"Invalid API key"**
- Verify the key is correct and hasn't expired
- Check for extra spaces or characters

### Getting Help

If you're still having issues:
1. Check the logs for specific error messages
2. Verify your API key is active at [OpenAI Platform](https://platform.openai.com/api-keys)
3. Test with a simple API call to verify connectivity

## 📝 Example .env File

Here's a complete example of what your `.env` file should look like:

```env
# Required - Get from https://platform.openai.com/api-keys
OPENAI_API_KEY=sk-proj-abc123def456ghi789jkl012mno345pqr678stu901vwx234yz567

# Optional - For sending negotiation emails
EMAIL_USERNAME=john.doe@gmail.com
EMAIL_PASSWORD=abcd efgh ijkl mnop

# Optional - Customize scraping behavior
SCRAPING_DELAY=1
MAX_CONCURRENT_REQUESTS=5
MAX_LISTINGS_PER_SEARCH=50
FILTER_CONFIDENCE_THRESHOLD=0.7

# Optional - Database (SQLite by default)
DATABASE_URL=sqlite:///./carfinder.db
```

Remember to replace the example values with your actual credentials!
