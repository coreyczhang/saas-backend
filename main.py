from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Add CORS middleware to allow frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "Hello World"}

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