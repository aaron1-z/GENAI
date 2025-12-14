from pydantic import BaseModel, HttpUrl
from typing import Optional, List
from datetime import datetime
from app.schemas.post import PostResponse


class PageBase(BaseModel):
    page_id: str
    name: str
    url: str


class PageCreate(PageBase):
    linkedin_id: Optional[str] = None
    profile_picture_url: Optional[str] = None
    description: Optional[str] = None
    website: Optional[str] = None
    industry: Optional[str] = None
    total_followers: Optional[int] = 0
    head_count: Optional[int] = None
    specialities: Optional[str] = None


class PageResponse(PageBase):
    id: int
    linkedin_id: Optional[str]
    profile_picture_url: Optional[str]
    description: Optional[str]
    website: Optional[str]
    industry: Optional[str]
    total_followers: int
    head_count: Optional[int]
    specialities: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class PageListResponse(BaseModel):
    items: List[PageResponse]
    total: int
    page: int
    page_size: int
    total_pages: int

