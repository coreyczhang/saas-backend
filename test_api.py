"""
Test script for GPT-trainer API integration
Run this after starting your FastAPI server to test the endpoints
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    """Test the health check endpoint"""
    print("\n1. Testing Health Check...")
    response = requests.get(f"{BASE_URL}/api/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.json()

def test_create_session():
    """Test creating a session"""
    print("\n2. Testing Session Creation...")
    response = requests.post(
        f"{BASE_URL}/api/session/create",
        json={
            "initial_variables": {
                "user_name": "Test User",
                "test_mode": "true"
            }
        }
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    if response.status_code == 200:
        return response.json()["data"]["uuid"]
    return None

def test_send_message(session_uuid):
    """Test sending a message to an existing session"""
    print("\n3. Testing Send Message...")
    response = requests.post(
        f"{BASE_URL}/api/message/send",
        json={
            "session_uuid": session_uuid,
            "message": "Hello! Can you help me?"
        }
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.json()

def test_chat():
    """Test the all-in-one chat endpoint"""
    print("\n4. Testing Chat (All-in-One)...")
    response = requests.post(
        f"{BASE_URL}/api/chat",
        json={
            "message": "What can you help me with?",
            "initial_variables": {
                "user_name": "Test User"
            }
        }
    )
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.json()

def main():
    print("=" * 60)
    print("GPT-trainer API Integration Test")
    print("=" * 60)
    print("\nMake sure your FastAPI server is running on http://localhost:8000")
    print("Press Enter to continue or Ctrl+C to cancel...")
    input()
    
    try:
        # Test 1: Health check
        health = test_health()
        if not health.get("chatbot_uuid_configured") or not health.get("api_key_configured"):
            print("\n❌ ERROR: API Key or Chatbot UUID not configured!")
            print("Please set up your .env file with GPT_API_KEY and CHATBOT_UUID")
            return
        
        # Test 2: Create session
        session_uuid = test_create_session()
        if not session_uuid:
            print("\n❌ ERROR: Failed to create session")
            return
        
        # Test 3: Send message
        test_send_message(session_uuid)
        
        # Test 4: All-in-one chat
        test_chat()
        
        print("\n" + "=" * 60)
        print("✅ All tests completed!")
        print("=" * 60)
        
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Could not connect to the server.")
        print("Make sure your FastAPI server is running:")
        print("  uvicorn main:app --reload")
    except KeyboardInterrupt:
        print("\n\nTest cancelled by user")
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")

if __name__ == "__main__":
    main()
