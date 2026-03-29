from fastapi import APIRouter, HTTPException, status, Depends, Header
from typing import List, Optional
from datetime import date, datetime
from app.schemas import EventCreate, EventUpdate, EventResponse
from app.database import supabase
from app.auth import get_current_user, verify_token

router = APIRouter(prefix="/api/events", tags=["events"])

# ============================================
# 🔓 PUBLIC ENDPOINTS (No Authentication)
# ============================================

@router.get("/", response_model=List[EventResponse])
def get_all_events(skip: int = 0, limit: int = 100):
    """
    Sabhi active events return karo (public ke liye)
    
    Query: GET /api/events?skip=0&limit=100
    
    Response:
    [
      {
        "id": 1,
        "title": "Annual Sports Day",
        "event_date": "2024-04-15",
        ...
      }
    ]
    """
    try:
        response = supabase.table("events") \
            .select("*") \
            .eq("is_active", True) \
            .order("event_date", desc=False) \
            .range(skip, skip + limit - 1) \
            .execute()
        
        return response.data
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch events: {str(e)}"
        )


@router.get("/upcoming", response_model=List[EventResponse])
def get_upcoming_events(limit: int = 4):
    """
    Next 4 upcoming events return karo (homepage ke liye)
    
    Query: GET /api/events/upcoming?limit=4
    
    Response: 4 upcoming events
    """
    try:
        today = date.today().isoformat()
        
        response = supabase.table("events") \
            .select("*") \
            .eq("is_active", True) \
            .gte("event_date", today) \
            .order("event_date", desc=False) \
            .limit(limit) \
            .execute()
        
        return response.data
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch upcoming events: {str(e)}"
        )


@router.get("/{event_id}", response_model=EventResponse)
def get_event(event_id: int):
    """
    Specific event details return karo
    
    Query: GET /api/events/1
    
    Response:
    {
      "id": 1,
      "title": "Annual Sports Day",
      "description": "All school activities",
      "event_date": "2024-04-15",
      ...
    }
    """
    try:
        response = supabase.table("events") \
            .select("*") \
            .eq("id", event_id) \
            .eq("is_active", True) \
            .execute()
        
        if not response.data or len(response.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found"
            )
        
        return response.data[0]
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch event: {str(e)}"
        )


# ============================================
# 🔒 ADMIN ENDPOINTS (Requires JWT Token)
# ============================================

def get_token_from_header(authorization: Optional[str] = Header(None)) -> str:
    """
    Authorization header se token extract karo
    Format: "Bearer <token>"
    """
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authorization header missing"
        )
    
    try:
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            raise ValueError()
        return token
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header format"
        )


@router.get("/admin/all", response_model=List[EventResponse])
def get_all_events_admin(authorization: Optional[str] = Header(None)):
    """
    Sab events (active + inactive) - Admin ke liye
    
    Required: JWT Token in Authorization header
    
    Headers: { Authorization: "Bearer <token>" }
    
    Query: GET /api/events/admin/all
    
    Response: All events (including inactive)
    """
    # Token verify karo
    token = get_token_from_header(authorization)
    user = verify_token(token)
    
    # Role check karo (teachers aur heads)
    if user["role"] not in ["teacher", "head", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="❌ You don't have permission to view this"
        )
    
    try:
        response = supabase.table("events") \
            .select("*") \
            .order("event_date", desc=False) \
            .execute()
        
        return response.data
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch events: {str(e)}"
        )


@router.post("/admin/create", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
def create_event(event: EventCreate, authorization: Optional[str] = Header(None)):
    """
    Naya event create karo
    
    Required: JWT Token + role (teacher/head/admin)
    
    Request:
    {
      "title": "Annual Sports Day",
      "description": "All school sports activities",
      "event_date": "2024-04-15",
      "event_end_date": "2024-04-16",
      "image_url": "https://..."
    }
    
    Response:
    {
      "id": 5,
      "title": "Annual Sports Day",
      "created_by": "ali_khan",
      ...
    }
    """
    # Token verify karo
    token = get_token_from_header(authorization)
    user = verify_token(token)
    
    # Role check
    if user["role"] not in ["teacher", "head", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="❌ You don't have permission to create events"
        )
    
    try:
        # Event data prepare karo
        event_data = {
            "title": event.title,
            "description": event.description,
            "event_date": event.event_date.isoformat(),
            "event_end_date": event.event_end_date.isoformat() if event.event_end_date else None,
            "image_url": event.image_url,
            "is_active": True,
            "created_by": user["username"],
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        }
        
        # Supabase mein insert karo
        response = supabase.table("events") \
            .insert(event_data) \
            .execute()
        
        if not response.data or len(response.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to create event"
            )
        
        return response.data[0]
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create event: {str(e)}"
        )


@router.put("/admin/{event_id}", response_model=EventResponse)
def update_event(event_id: int, event: EventUpdate, authorization: Optional[str] = Header(None)):
    """
    Existing event update karo
    
    Required: JWT Token + role (teacher/head/admin)
    
    Request:
    {
      "title": "Updated Title",
      "event_date": "2024-04-20"
    }
    
    Response: Updated event
    """
    # Token verify karo
    token = get_token_from_header(authorization)
    user = verify_token(token)
    
    # Role check
    if user["role"] not in ["teacher", "head", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="❌ You don't have permission to update events"
        )
    
    try:
        # Check: Event exist karta hai?
        check_response = supabase.table("events") \
            .select("*") \
            .eq("id", event_id) \
            .execute()
        
        if not check_response.data or len(check_response.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found"
            )
        
        # Update data prepare karo (sirf jo fields fill hain)
        update_data = {}
        
        if event.title is not None:
            update_data["title"] = event.title
        if event.description is not None:
            update_data["description"] = event.description
        if event.event_date is not None:
            update_data["event_date"] = event.event_date.isoformat()
        if event.event_end_date is not None:
            update_data["event_end_date"] = event.event_end_date.isoformat()
        if event.image_url is not None:
            update_data["image_url"] = event.image_url
        
        update_data["updated_at"] = datetime.utcnow().isoformat()
        
        # Supabase mein update karo
        response = supabase.table("events") \
            .update(update_data) \
            .eq("id", event_id) \
            .execute()
        
        if not response.data or len(response.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to update event"
            )
        
        return response.data[0]
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update event: {str(e)}"
        )


@router.delete("/admin/{event_id}", status_code=status.HTTP_200_OK)
def delete_event(event_id: int, authorization: Optional[str] = Header(None)):
    """
    Event delete karo (soft delete - is_active = false)
    
    Required: JWT Token + role (head/admin only)
    
    Headers: { Authorization: "Bearer <token>" }
    
    Query: DELETE /api/events/admin/1
    
    Response:
    {
      "message": "Event deleted successfully",
      "event_id": 1
    }
    """
    # Token verify karo
    token = get_token_from_header(authorization)
    user = verify_token(token)
    
    # Role check (sirf heads/admins delete kar sakte hain)
    if user["role"] not in ["head", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="❌ Only heads/admins can delete events"
        )
    
    try:
        # Check: Event exist karta hai?
        check_response = supabase.table("events") \
            .select("*") \
            .eq("id", event_id) \
            .execute()
        
        if not check_response.data or len(check_response.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found"
            )
        
        # Soft delete (is_active = false)
        response = supabase.table("events") \
            .update({"is_active": False, "updated_at": datetime.utcnow().isoformat()}) \
            .eq("id", event_id) \
            .execute()
        
        return {
            "message": "✅ Event deleted successfully",
            "event_id": event_id
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete event: {str(e)}"
        )