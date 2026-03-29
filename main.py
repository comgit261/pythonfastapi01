# main.py - Single file app
from fastapi import FastAPI, Header, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import Optional

app = FastAPI(title="Simple Auth API")

# Bearer token security
security = HTTPBearer()

class UserProfile(BaseModel):
    id: int
    name: str
    email: str
    profile: dict
    permissions: list
    nested_data: dict

# Dependency: Validate App-Id + Bearer token
async def verify_auth(
    x_app_id: str = Header(..., alias="App-Id"),
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """Validate App-Id header + Bearer token"""
    
    # Validate App-Id (hardcoded for demo)
    valid_app_ids = ["my-app-123", "test-client-456", "prod-app-789"]
    if x_app_id not in valid_app_ids:
        raise HTTPException(
            status_code=403, 
            detail=f"Invalid App-Id: {x_app_id}"
        )
    
    # Validate Bearer token (hardcoded for demo)
    token = credentials.credentials
    valid_tokens = [
        "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",  # Mock JWT
        "mock-bearer-token-abc123",
        "super-secret-token-xyz789"
    ]
    
    if token not in valid_tokens:
        raise HTTPException(
            status_code=401,
            detail="Invalid or missing Bearer token"
        )
    
    return {"app_id": x_app_id, "token": token}

# Protected endpoint with nested user profile
@app.get("/profile", response_model=UserProfile)
async def get_user_profile(auth: dict = Depends(verify_auth)):
    """
    Get user profile - REQUIRES:
    - Header: App-Id: my-app-123  
    - Header: Authorization: Bearer mock-bearer-token-abc123
    """
    return UserProfile(
        id=123,
        name="Siddhant Mani",
        email="sid.mani@siddhant-mani.com",
        profile={
            "first_name": "Siddhant",
            "last_name": "Mani", 
            "avatar": "https://siddhant-mani.com/sid_avatar.jpg",
            "preferences": {
                "theme": "dark",
                "language": "en",
                "notifications": True
            }
        },
        permissions=[
            "user:read:profile",
            "user:manage:settings"
        ],
        nested_data={
            "address": {
                "street": "123 Main St",
                "city": "Mumbai", 
                "country": "India",
                "coordinates": {
                    "lat": 19.0760,
                    "lng": 72.8777
                }
            },
            "social": {
                "twitter": "@johndoe",
                "linkedin": "in/johndoe"
            }
        }
    )

@app.get("/")
async def root():
    return {
        "message": "Auth API running!",
        "usage": {
            "endpoint": "/profile",
            "headers": {
                "App-Id": "my-app-123",
                "Authorization": "Bearer mock-bearer-token-abc123"
            }
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
