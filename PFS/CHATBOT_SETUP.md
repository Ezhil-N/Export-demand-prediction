# 🤖 Expo.AI Chatbot Setup Guide

This guide will help you set up the AI-powered chatbot for your export prediction system.

## 🚀 Quick Setup

### Option 1: Automatic Setup (Recommended)
```bash
python setup_chatbot.py
```

### Option 2: Manual Setup

1. **Get an API Key** (choose one):

   **OpenAI (Recommended)**
   - Visit: https://platform.openai.com/api-keys
   - Create account and get API key
   - Cost: ~$0.002 per 1K tokens
   - Best quality responses

   **Google Gemini (Free tier)**
   - Visit: https://makersuite.google.com/app/apikey
   - Free tier: 60 requests per minute
   - Good quality responses

   **HuggingFace (Free)**
   - Visit: https://huggingface.co/settings/tokens
   - Free tier available
   - Basic responses

2. **Configure Environment Variables**

   Edit your `.env` file and add your API key:
   ```
   # Choose one or more
   OPENAI_API_KEY=sk-your-actual-openai-key-here
   GEMINI_API_KEY=your-actual-gemini-key-here
   HUGGINGFACE_API_KEY=hf_your-actual-huggingface-key-here
   ```

3. **Install Dependencies**
   ```bash
   pip install requests python-dotenv
   ```

## 🧪 Testing

1. **Start the Flask app:**
   ```bash
   python app.py
   ```

2. **Test the chatbot:**
   ```bash
   python test_chatbot.py
   ```

3. **Use the web interface:**
   - Open browser: http://localhost:5000/expo-ai
   - Start chatting!

## 🔧 How It Works

The chatbot uses a **fallback system**:

1. **Primary**: Tries your configured API (OpenAI/Gemini/HuggingFace)
2. **Fallback**: Uses built-in intelligent responses
3. **Always works**: Even without API keys!

## 💡 Features

- **Multi-API Support**: OpenAI, Gemini, HuggingFace
- **Smart Fallbacks**: Works even without API keys
- **Export Expertise**: Specialized in international trade
- **Real-time Chat**: Instant responses
- **Professional UI**: Clean, modern interface

## 🛠️ Troubleshooting

### Chatbot not responding?
1. Check if Flask app is running: `python app.py`
2. Verify API keys in `.env` file
3. Test with: `python test_chatbot.py`

### API errors?
1. Verify API key is correct
2. Check API quota/limits
3. Try different API provider

### No API keys?
- Chatbot still works with built-in responses!
- Covers: markets, shipping, documentation, regulations

## 📊 API Comparison

| Provider | Cost | Quality | Setup |
|----------|------|---------|-------|
| OpenAI | Paid | Excellent | Easy |
| Gemini | Free tier | Good | Easy |
| HuggingFace | Free | Basic | Easy |
| Built-in | Free | Good | None |

## 🎯 Example Queries

Try asking the chatbot:
- "What are the best export markets for electronics?"
- "How do I calculate shipping costs?"
- "What documents do I need for export?"
- "Tell me about trade regulations"
- "How to manage export risks?"

## 🔐 Security Notes

- Keep API keys secure
- Don't commit `.env` file to version control
- Use environment variables in production
- Monitor API usage and costs

## 📞 Support

If you need help:
1. Check this guide first
2. Run the test script: `python test_chatbot.py`
3. Check Flask app logs for errors
4. Verify API key configuration

---

**Ready to chat? Start with:** `python app.py` then visit http://localhost:5000/expo-ai