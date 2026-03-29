from fastapi import APIRouter, HTTPException, status
from app.schemas import UserLoginRequest, UserLoginResponse
from app.auth import hash_password, verify_password, create_access_token
from app.database import supabase

# Router banao (ye main.py mein include karenges)
router = APIRouter(prefix="/api/auth", tags=["authentication"])


# ============================================
# 1️⃣  LOGIN ENDPOINT
# ============================================

@router.post("/login", response_model=UserLoginResponse)
def login(request: UserLoginRequest):
    """
    Teacher/Head login kare aur JWT token le
    
    Request:
    {
        "username": "ali_khan",
        "password": "MyPassword123"
    }
    
    Response (success):
    {
        "access_token": "eyJhbGc...",
        "token_type": "bearer",
        "username": "ali_khan",
        "role": "teacher"
    }
    
    Response (failure):
    {
        "detail": "Invalid credentials"
    }
    """
    
    # Step 1: Username se user Supabase mein dhundo
    try:
        response = supabase.table("users").select("*").eq("username", request.username).execute()
        users = response.data
        
        if not users or len(users) == 0:
            # Username nahi mila
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="❌ Invalid username or password"
            )
        
        user = users[0]  # First user (unique hona chahiye)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database error: {str(e)}"
        )
    
    # Step 2: Check karo ke user active hai
    if not user.get("is_active", True):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="❌ User account is inactive"
        )
    
    # Step 3: Password verify karo
    if not verify_password(request.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="❌ Invalid username or password"
        )
    
    # Step 4: JWT token 
    token_data = {
        "username": user["username"],
        "role": user["role"]
    }
    access_token = create_access_token(data=token_data)
    
    # Step 5: Return Response
    return UserLoginResponse(
        access_token=access_token,
        token_type="bearer",
        username=user["username"],
        role=user["role"]
    )


# ============================================
# 2️⃣  TEST ENDPOINT for just debugging auth routes
# ============================================

@router.get("/test")
def test_auth():
    return {"message": "✅ Auth routes working!"}