from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class SocialMediaUserResponse(BaseModel):
    id: int
    page_id: int
    linkedin_id: Optional[str]
    name: str
    profile_url: Optional[str]
    profile_picture_url: Optional[str]
    headline: Optional[str]
    location: Optional[str]
    connection_type: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True


class UserListResponse(BaseModel):
    items: List[SocialMediaUserResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


