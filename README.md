# GPT-trainer FastAPI Integration

A FastAPI application that integrates with the GPT-trainer API to create chat sessions and send messages to your custom AI chatbot.

## 🔧 Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Copy `.env.example` to `.env` and fill in your credentials:

```bash
cp .env.example .env
```

Edit `.env` with your values:
```
GPT_API_KEY=your_actual_api_key
CHATBOT_UUID=your_actual_chatbot_uuid
```

**Where to find these:**
- **API Key**: Go to https://app.gpt-trainer.com/settings/api-keys
- **Chatbot UUID**: Found in your chatbot settings in GPT-trainer dashboard

### 3. Run the Application

```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

## 📡 API Endpoints

### Health Check
```
GET /api/health
```
Check if the service is properly configured.

### Create Session
```
POST /api/session/create
Content-Type: application/json

{
  "initial_variables": {  // Optional
    "user_name": "John",
    "user_id": "123"
  }
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "uuid": "session-uuid-here",
    "created_at": "2024-01-01T00:00:00Z"
  }
}
```

### Send Message
```
POST /api/message/send
Content-Type: application/json

{
  "session_uuid": "your-session-uuid",
  "message": "Hello, how can you help me?"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "message": "Bot's response here",
    "uuid": "message-uuid"
  }
}
```

### Chat (All-in-One)
```
POST /api/chat
Content-Type: application/json

{
  "message": "Hello, I need help!",
  "initial_variables": {  // Optional
    "user_name": "John"
  }
}
```

This endpoint creates a session AND sends a message in one call.

**Response:**
```json
{
  "success": true,
  "session_uuid": "session-uuid-here",
  "response": {
    "message": "Bot's response",
    "uuid": "message-uuid"
  }
}
```

## 🐛 What Was Fixed

1. **Environment Variable Bug**: Changed `BASE_URL = os.getenv("https://app.gpt-trainer.com/api/v1")` to properly use a default value
2. **Added Missing Dependencies**: `httpx` and `python-dotenv` added to requirements.txt
3. **Better Error Handling**: Added proper exception handling and HTTP status codes
4. **Request Validation**: Added Pydantic models for type safety
5. **Message Endpoint**: Added `/api/message/send` to actually chat with the bot
6. **All-in-One Chat**: Added `/api/chat` convenience endpoint
7. **Increased Timeouts**: Set appropriate timeouts for API calls (30s for session, 60s for messages)
8. **Environment Validation**: Added startup validation for required environment variables

## 📝 Example Usage with cURL

### Create a session and chat:
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What services do you offer?",
    "initial_variables": {
      "user_name": "Alice"
    }
  }'
```

### Create session only:
```bash
curl -X POST http://localhost:8000/api/session/create \
  -H "Content-Type: application/json" \
  -d '{
    "initial_variables": {
      "user_id": "12345"
    }
  }'
```

### Send message to existing session:
```bash
curl -X POST http://localhost:8000/api/message/send \
  -H "Content-Type: application/json" \
  -d '{
    "session_uuid": "your-session-uuid-here",
    "message": "Tell me more"
  }'
```

## 🔐 Security Notes

- Never commit your `.env` file to version control
- The `.env.example` file is safe to commit (no actual credentials)
- Keep your API keys secure
- Consider adding rate limiting for production use

## 📚 Additional Resources

- [GPT-trainer API Documentation](https://guide.gpt-trainer.com)
- [FastAPI Documentation](https://fastapi.tiangolo.com)
- [Get your API Key](https://app.gpt-trainer.com/settings/api-keys)
