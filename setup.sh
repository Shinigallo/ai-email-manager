#!/bin/bash

echo "🚀 AI Email Manager - Quick Setup"

# Create necessary directories
mkdir -p config logs

# Copy example configuration
if [ ! -f config/email_accounts.json ]; then
    cp email_accounts.example.json config/email_accounts.json
    echo "✅ Created config/email_accounts.json (please edit with your accounts)"
else
    echo "⚠️  config/email_accounts.json already exists"
fi

# Check if Ollama is running
if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "✅ Ollama is running"
    
    # Check if model exists
    if curl -s http://localhost:11434/api/tags | grep -q "qwen2.5-coder:7b"; then
        echo "✅ qwen2.5-coder:7b model is available"
    else
        echo "⚠️  Downloading qwen2.5-coder:7b model..."
        ollama pull qwen2.5-coder:7b
    fi
else
    echo "❌ Ollama is not running. Please start Ollama first:"
    echo "   systemctl start ollama"
    exit 1
fi

# Build Docker image
echo "🔨 Building Docker image..."
docker build -t ai-email-manager .

echo ""
echo "✅ Setup complete!"
echo ""
echo "📋 Next steps:"
echo "1. Edit config/email_accounts.json with your email accounts"
echo "2. Generate app passwords for Gmail/Outlook accounts"
echo "3. Run: docker-compose up -d"
echo "4. Monitor: docker logs -f ai-email-manager"
echo ""
echo "📖 For detailed setup instructions, see README.md"