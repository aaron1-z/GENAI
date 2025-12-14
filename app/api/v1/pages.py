from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.core.database import get_db
from app.services.page_service import PageService
from app.schemas.page import PageResponse, PageListResponse
from app.schemas.user import UserListResponse, SocialMediaUserResponse
from app.schemas.post import PostListResponse, PostResponse
import math

router = APIRouter()


@router.get("/{page_id}", response_model=PageResponse)
def get_page(
    page_id: str,
    force_refresh: bool = Query(False, description="Force refresh by scraping again"),
    db: Session = Depends(get_db)
):
    """
    Get page details by page_id.
    If page is not in DB, it will be scraped automatically.
    """
    try:
        service = PageService(db)
        page = service.get_or_scrape_page(page_id, force_refresh=force_refresh)
        
        if not page:
            raise HTTPException(status_code=404, detail="Page not found")
        
        response = PageResponse.model_validate(page)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching page: {str(e)}")


@router.get("/", response_model=PageListResponse)
def search_pages(
    name: Optional[str] = Query(None, description="Search by page name"),
    industry: Optional[str] = Query(None, description="Filter by industry"),
    min_followers: Optional[int] = Query(None, description="Minimum follower count"),
    max_followers: Optional[int] = Query(None, description="Maximum follower count"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db)
):
    """
    Search pages with filters:
    - Search by name (similar search)
    - Filter by industry
    - Filter by follower count range
    """
    try:
        service = PageService(db)
        pages, total = service.search_pages(
            name=name,
            industry=industry,
            min_followers=min_followers,
            max_followers=max_followers,
            page=page,
            page_size=page_size
        )
        
        total_pages = math.ceil(total / page_size) if total > 0 else 0
        
        return PageListResponse(
            items=[PageResponse.model_validate(p) for p in pages],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error searching pages: {str(e)}")


@router.get("/{page_id}/followers", response_model=UserListResponse)
def get_page_followers(
    page_id: str,
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db)
):
    """
    Get list of followers/following of a given page
    """
    try:
        service = PageService(db)
        followers, total = service.get_page_followers(page_id, page=page, page_size=page_size)
        
        total_pages = math.ceil(total / page_size) if total > 0 else 0
        
        return UserListResponse(
            items=[SocialMediaUserResponse.model_validate(f) for f in followers],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching followers: {str(e)}")

