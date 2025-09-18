# Security Guidelines for Car Finder Agent Network

## 🔐 API Key Security

### Environment Variables
- **NEVER** commit API keys to version control
- Use environment variables for all sensitive configuration
- Create a `.env` file locally (not committed to git)

### Required Environment Variables
```bash
# OpenAI API Key (required)
export OPENAI_API_KEY="sk-your-actual-api-key-here"

# Email Configuration (optional, for negotiator agent)
export EMAIL_USERNAME="your-email@gmail.com"
export EMAIL_PASSWORD="your-app-specific-password"
```

### Security Best Practices

1. **Use App-Specific Passwords**
   - For Gmail, use App Passwords instead of your main password
   - Generate app passwords in your Google Account settings

2. **API Key Validation**
   - The system validates API key format on startup
   - Invalid or missing keys will generate warnings

3. **Environment File Security**
   - `.env` files are gitignored and never committed
   - Use `.env.example` as a template (without real values)

4. **Logging Security**
   - Sensitive values are not logged in plain text
   - Only validation warnings are shown, not actual values

## 🛡️ Web Scraping Security

### Rate Limiting
- Built-in delays between requests
- Configurable concurrent request limits
- Respects website terms of service

### Error Handling
- Graceful handling of blocked requests
- No sensitive data in error messages
- Comprehensive logging for debugging

## 📧 Email Security

### SMTP Configuration
- Uses TLS encryption for email sending
- Validates email credentials before sending
- Supports app-specific passwords

### Email Content
- No sensitive user data in email logs
- Professional, respectful communication
- Clear opt-in for email sending

## 🔍 Data Privacy

### No Persistent Storage
- User preferences are not permanently stored
- Search results are not cached long-term
- All data processing is temporary

### Logging
- No API keys or passwords in logs
- Only workflow status and errors are logged
- User data is anonymized in logs

## 🚨 Security Checklist

Before deploying:

- [ ] All API keys are in environment variables
- [ ] `.env` file is in `.gitignore`
- [ ] No hardcoded credentials in code
- [ ] Email passwords are app-specific
- [ ] Rate limiting is configured appropriately
- [ ] Error messages don't expose sensitive data
- [ ] Logging is configured securely

## 🆘 Security Issues

If you discover a security vulnerability:

1. **DO NOT** create a public issue
2. Contact the development team privately
3. Include steps to reproduce the issue
4. Wait for confirmation before public disclosure

## 📞 Support

For security-related questions or concerns, please contact the development team through secure channels.
