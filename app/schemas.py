from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import date, datetime

# ============================================
# USER SCHEMAS (Login)
# ============================================

class UserLoginRequest(BaseModel):
    """
    Login ke liye user kya bhejega?
    
    Example:
    {
        "username": "ali_khan",
        "password": "MyPassword123"
    }
    """
    username: str
    password: str


class UserLoginResponse(BaseModel):
    """
    Login ke baad server kya return karega?
    
    Example:
    {
        "access_token": "eyJhbGc...",
        "token_type": "bearer",
        "username": "ali_khan",
        "role": "teacher"
    }
    """
    access_token: str
    token_type: str
    username: str
    role: str


# ============================================
# EVENT SCHEMAS
# ============================================

class EventBase(BaseModel):
    """
    Event ke liye common fields (create aur update dono mein)
    """
    title: str
    description: Optional[str] = None
    event_date: date
    event_end_date: Optional[date] = None
    image_url: Optional[str] = None


class EventCreate(EventBase):
    """
    Event create karte waqt ye data bhejenge
    
    Example:
    {
        "title": "Annual Sports Day",
        "description": "All school activities",
        "event_date": "2024-04-15",
        "event_end_date": "2024-04-16",
        "image_url": "https://..."
    }
    """
    pass


class EventUpdate(BaseModel):
    """
    Event update karte waqt (optional fields - sirf jo change karna ho)
    
    Example:
    {
        "title": "Updated Title"
    }
    """
    title: Optional[str] = None
    description: Optional[str] = None
    event_date: Optional[date] = None
    event_end_date: Optional[date] = None
    image_url: Optional[str] = None


class EventResponse(EventBase):
    """
    Event return karte waqt ye format hoga
    
    Example:
    {
        "id": 1,
        "title": "Annual Sports Day",
        "event_date": "2024-04-15",
        "is_active": true,
        "created_at": "2024-03-28T10:30:00",
        "created_by": "ali_khan"
    }
    """
    id: int
    is_active: bool
    created_by: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True