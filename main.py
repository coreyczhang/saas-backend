from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from pydantic import BaseModel
from typing import Optional, Dict, Any
import os
import httpx

# Load environment variables
load_dotenv()

# Get credentials from environment variables
GPT_API_KEY = os.getenv("GPT_API_KEY")
BASE_URL = os.getenv("BASE_URL", "https://app.gpt-trainer.com/api/v1")
CHATBOT_UUID = os.getenv("CHATBOT_UUID")

# Validate required environment variables
if not GPT_API_KEY:
    raise ValueError("GPT_API_KEY environment variable is required")
if not CHATBOT_UUID:
    raise ValueError("CHATBOT_UUID environment variable is required")

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models for request validation
class SessionCreateRequest(BaseModel):
    initial_variables: Optional[Dict[str, Any]] = None

class MessageRequest(BaseModel):
    session_uuid: str
    message: str

class ChatRequest(BaseModel):
    message: str
    initial_variables: Optional[Dict[str, Any]] = None

# Basic endpoints
@app.get("/")
def read_root():
    return {"message": "GPT-trainer API Integration", "status": "active"}

@app.get("/api/greet/{name}")
def greet_user(name: str):
    return {"message": f"Hello, {name}! Welcome to the API."}

@app.post("/api/submit")
def submit_form(data: dict):
    name = data.get("name", "Guest")
    email = data.get("email", "")
    return {
        "success": True,
        "message": f"Thanks {name}! We received your submission.",
        "data": {"name": name, "email": email}
    }

# GPT-trainer Integration Functions
async def create_gpt_session(initial_variables: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Create a new chat session with the GPT-trainer chatbot.
    """
    url = f"{BASE_URL}/chatbot/{CHATBOT_UUID}/session/create"

    headers = {
        "Authorization": f"Bearer {GPT_API_KEY}",
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

    payload = {}
    if initial_variables:
        payload["initial_variables"] = initial_variables

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(url, headers=headers, json=payload)

        if response.status_code >= 200 and response.status_code < 300:
            return {
                "success": True,
                "data": response.json()
            }

        return {
            "success": False,
            "status": response.status_code,
            "error": response.text
        }

    except httpx.TimeoutException:
        return {
            "success": False,
            "error": "Request timed out"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


async def send_message(session_uuid: str, message: str) -> Dict[str, Any]:
    """
    Send a message to an existing chat session.
    """
    url = f"{BASE_URL}/session/{session_uuid}/message/stream"

    headers = {
        "Authorization": f"Bearer {GPT_API_KEY}",
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

    payload = {
        "query": message
    }

    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(url, headers=headers, json=payload)

        if response.status_code >= 200 and response.status_code < 300:
            # Handle streaming response - collect all chunks
            response_text = response.text.strip()
            
            # The stream returns chunks separated by newlines
            # Get the last non-empty line which should be the final response
            lines = [line for line in response_text.split('\n') if line.strip()]
            
            if lines:
                try:
                    # Try to parse the last line as JSON
                    import json
                    final_response = json.loads(lines[-1])
                    return {
                        "success": True,
                        "data": final_response
                    }
                except json.JSONDecodeError:
                    # If not JSON, return the raw text
                    return {
                        "success": True,
                        "data": {
                            "message": response_text,
                            "raw_response": True
                        }
                    }
            
            return {
                "success": True,
                "data": {
                    "message": response_text
                }
            }

        return {
            "success": False,
            "status": response.status_code,
            "error": response.text
        }

    except httpx.TimeoutException:
        return {
            "success": False,
            "error": "Request timed out"
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

# API Endpoints
@app.post("/api/session/create")
async def api_create_session(request: SessionCreateRequest):
    """
    Create a new chat session.
    """
    result = await create_gpt_session(request.initial_variables)
    
    if not result.get("success"):
        raise HTTPException(
            status_code=result.get("status", 500),
            detail=result.get("error", "Failed to create session")
        )
    
    return result


@app.post("/api/message/send")
async def api_send_message(request: MessageRequest):
    """
    Send a message to an existing chat session.
    """
    result = await send_message(request.session_uuid, request.message)
    
    if not result.get("success"):
        raise HTTPException(
            status_code=result.get("status", 500),
            detail=result.get("error", "Failed to send message")
        )
    
    return result


@app.post("/api/chat")
async def api_chat(request: ChatRequest):
    """
    Convenience endpoint that creates a session and sends a message in one call.
    """
    # Create session
    session_result = await create_gpt_session(request.initial_variables)
    
    if not session_result.get("success"):
        raise HTTPException(
            status_code=session_result.get("status", 500),
            detail=session_result.get("error", "Failed to create session")
        )
    
    session_uuid = session_result["data"]["uuid"]
    
    # Send message
    message_result = await send_message(session_uuid, request.message)
    
    if not message_result.get("success"):
        raise HTTPException(
            status_code=message_result.get("status", 500),
            detail=message_result.get("error", "Failed to send message")
        )
    
    return {
        "success": True,
        "session_uuid": session_uuid,
        "response": message_result["data"]
    }


@app.get("/api/health")
async def health_check():
    """Check if the service is healthy and properly configured."""
    return {
        "status": "healthy",
        "base_url": BASE_URL,
        "chatbot_uuid_configured": bool(CHATBOT_UUID),
        "api_key_configured": bool(GPT_API_KEY)
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)