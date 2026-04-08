# AI Email Manager

🤖 **Intelligent email spam filtering and important email detection powered by local Ollama AI models**

## Features

- **AI-Powered Classification**: Uses local Ollama models (qwen2.5-coder:7b) to intelligently classify emails
- **Multi-Account Support**: Gmail, Outlook, and any IMAP-compatible email providers
- **Smart Actions**: Auto-delete spam, notify for important emails, preserve normal emails
- **Privacy-First**: All processing done locally, no data sent to external services
- **Containerized**: Easy Docker deployment with persistent configuration
- **Scheduled Scanning**: Automated email processing every 6 hours
- **Detailed Logging**: Comprehensive logs with AI decision explanations

## Quick Start

### Docker (Recommended)

```bash
# Clone repository
git clone https://github.com/yourusername/ai-email-manager.git
cd ai-email-manager

# Build container
docker build -t ai-email-manager .

# Create config directory
mkdir -p config

# Edit configuration
cp email_accounts.example.json config/email_accounts.json
nano config/email_accounts.json

# Run container
docker run -d \
  --name ai-email-manager \
  -v $(pwd)/config:/app/config \
  -v $(pwd)/logs:/app/logs \
  --network host \
  ai-email-manager
```

### Manual Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Configure accounts
cp email_accounts.example.json email_accounts.json
nano email_accounts.json

# Run manually
python ai-email-manager.py

# Install cron job
./setup-cron.sh
```

## Configuration

### Email Accounts Setup

1. **Generate App Passwords**:
   - **Gmail**: Google Account → Security → 2-Step Verification → App passwords
   - **Outlook**: Microsoft Account → Security → Advanced security options → App passwords

2. **Configure accounts** in `config/email_accounts.json`:

```json
{
  "accounts": [
    {
      "name": "Gmail Account",
      "email": "your-email@gmail.com", 
      "password": "your-16-char-app-password",
      "imap_server": "imap.gmail.com",
      "imap_port": 993
    }
  ],
  "ai_settings": {
    "model": "qwen2.5-coder:7b",
    "ollama_url": "http://localhost:11434"
  }
}
```

### Ollama Setup

```bash
# Install Ollama (if not already installed)
curl -fsSL https://ollama.ai/install.sh | sh

# Pull required model
ollama pull qwen2.5-coder:7b

# Verify model is available
ollama list
```

## How It Works

1. **Email Scanning**: Connects to IMAP servers every 6 hours
2. **AI Analysis**: Each email analyzed by local Ollama model
3. **Classification**: 
   - `SPAM`: Auto-deleted with logging
   - `IMPORTANT`: Notification sent (fatture, contratti, urgent items)
   - `NORMAL`: Left in inbox unchanged
4. **Reporting**: Daily logs with statistics and AI decisions

## AI Classification Logic

The AI model analyzes:
- Email subject line
- Sender information  
- Email body content (first 500 chars)
- Context and patterns

**Example classifications**:
- `SPAM`: Phishing, unsolicited ads, casino promotions
- `IMPORTANT`: Invoices, contracts, payment confirmations, urgent business
- `NORMAL`: Newsletters, social notifications, regular communications

## Notifications

Important emails trigger immediate notifications via:
- OpenClaw integration (Telegram/Discord routing)
- Local logs with detailed reasoning
- Daily summary reports

## Security & Privacy

- **App Passwords Only**: Never stores main account passwords
- **Local Processing**: All AI analysis done on your hardware
- **Read-Only IMAP**: No email sending capabilities
- **Encrypted Storage**: Sensitive config encrypted at rest
- **Network Isolation**: Container runs with minimal network access

## Logs & Monitoring

```bash
# View today's activity
docker logs ai-email-manager

# Check detailed AI decisions
cat logs/email-log-2026-04-08.md

# Monitor real-time
docker logs -f ai-email-manager
```

## Supported Email Providers

- ✅ Gmail (imap.gmail.com:993)
- ✅ Outlook/Hotmail (outlook.office365.com:993)  
- ✅ Yahoo (imap.mail.yahoo.com:993)
- ✅ ProtonMail Bridge (127.0.0.1:1143)
- ✅ Any IMAP-compatible provider

## Troubleshooting

### Common Issues

**"Authentication failed"**:
- Verify app password is correct (16 characters, no spaces)
- Enable IMAP access in email provider settings
- Check if 2FA is enabled (app passwords required)

**"AI model not found"**:
- Ensure Ollama is running: `systemctl status ollama`
- Pull model: `ollama pull qwen2.5-coder:7b`
- Check model availability: `ollama list`

**"No emails processed"**:
- Verify IMAP server/port settings
- Check network connectivity to email provider
- Review logs for detailed error messages

## Development

```bash
# Clone for development
git clone https://github.com/yourusername/ai-email-manager.git
cd ai-email-manager

# Install dev dependencies
pip install -r requirements-dev.txt

# Run tests
python -m pytest tests/

# Format code
black ai-email-manager.py
```

## Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## License

MIT License - see [LICENSE](LICENSE) file for details.

## Support

- 🐛 **Issues**: [GitHub Issues](https://github.com/yourusername/ai-email-manager/issues)
- 💬 **Discussions**: [GitHub Discussions](https://github.com/yourusername/ai-email-manager/discussions)
- 📧 **Email**: support@yourdomain.com

## Roadmap

- [ ] Web UI for configuration and monitoring
- [ ] Multi-language AI model support
- [ ] Advanced spam learning algorithms
- [ ] Email response automation
- [ ] Integration with calendar/task systems
- [ ] Mobile app notifications

---

**⚡ Powered by Local AI - No Cloud Dependencies**