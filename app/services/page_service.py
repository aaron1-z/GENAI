from sqlalchemy.orm import Session
from typing import Optional, List
from app.models.page import Page
from app.models.post import Post
from app.models.social_media_user import SocialMediaUser
from app.models.comment import Comment
from app.services.scraper import LinkedInScraper
import logging

logger = logging.getLogger(__name__)


class PageService:
    def __init__(self, db: Session):
        self.db = db
        self.scraper = LinkedInScraper()
    
    def get_or_scrape_page(self, page_id: str, force_refresh: bool = False) -> Page:
        """Get page from DB or scrape if not found"""
        # Check database first
        page = self.db.query(Page).filter(Page.page_id == page_id).first()
        
        if not page or force_refresh:
            # Scrape the page
            logger.info(f"Scraping page: {page_id}")
            scraped_data = self.scraper.scrape_page(page_id)
            
            if page:
                # Update existing page
                for key, value in scraped_data.items():
                    if hasattr(page, key):
                        setattr(page, key, value)
            else:
                # Create new page
                page = Page(**scraped_data)
                self.db.add(page)
            
            self.db.commit()
            self.db.refresh(page)
            
            # Scrape additional data (posts, comments, employees)
            self._scrape_additional_data(page)
        
        return page
    
    def _scrape_additional_data(self, page: Page):
        """Scrape posts, comments, and employees for a page"""
        try:
            # Scrape posts
            posts_data = self.scraper.scrape_posts(page.page_id, limit=20)
            for post_data in posts_data:
                existing_post = self.db.query(Post).filter(
                    Post.page_id == page.id,
                    Post.linkedin_post_id == post_data.get("linkedin_post_id")
                ).first()
                
                if not existing_post:
                    post_data["page_id"] = page.id
                    post = Post(**post_data)
                    self.db.add(post)
                    self.db.flush()
                    
                    # Scrape comments for this post
                    if post_data.get("post_url"):
                        comments_data = self.scraper.scrape_comments(post_data["post_url"], limit=10)
                        for comment_data in comments_data:
                            # Find or create author
                            author = None
                            if comment_data.get("author_name"):
                                author = self.db.query(SocialMediaUser).filter(
                                    SocialMediaUser.name == comment_data["author_name"],
                                    SocialMediaUser.page_id == page.id
                                ).first()
                                
                                if not author:
                                    author = SocialMediaUser(
                                        page_id=page.id,
                                        name=comment_data["author_name"],
                                        connection_type="follower"
                                    )
                                    self.db.add(author)
                                    self.db.flush()
                            
                            comment = Comment(
                                post_id=post.id,
                                author_id=author.id if author else None,
                                content=comment_data.get("content", ""),
                                like_count=comment_data.get("like_count", 0),
                                linkedin_comment_id=comment_data.get("linkedin_comment_id")
                            )
                            self.db.add(comment)
            
            # Scrape employees
            employees_data = self.scraper.scrape_employees(page.page_id, limit=50)
            for emp_data in employees_data:
                existing_emp = self.db.query(SocialMediaUser).filter(
                    SocialMediaUser.page_id == page.id,
                    SocialMediaUser.name == emp_data.get("name")
                ).first()
                
                if not existing_emp:
                    emp_data["page_id"] = page.id
                    employee = SocialMediaUser(**emp_data)
                    self.db.add(employee)
            
            self.db.commit()
            
        except Exception as e:
            logger.error(f"Error scraping additional data: {str(e)}")
            self.db.rollback()
    
    def get_page_by_id(self, page_id: str) -> Optional[Page]:
        """Get page by page_id from database"""
        return self.db.query(Page).filter(Page.page_id == page_id).first()
    
    def search_pages(
        self,
        name: Optional[str] = None,
        industry: Optional[str] = None,
        min_followers: Optional[int] = None,
        max_followers: Optional[int] = None,
        page: int = 1,
        page_size: int = 10
    ) -> tuple[List[Page], int]:
        """Search pages with filters"""
        query = self.db.query(Page)
        
        if name:
            query = query.filter(Page.name.ilike(f"%{name}%"))
        
        if industry:
            query = query.filter(Page.industry.ilike(f"%{industry}%"))
        
        if min_followers is not None:
            query = query.filter(Page.total_followers >= min_followers)
        
        if max_followers is not None:
            query = query.filter(Page.total_followers <= max_followers)
        
        total = query.count()
        
        # Pagination
        offset = (page - 1) * page_size
        pages = query.offset(offset).limit(page_size).all()
        
        return pages, total
    
    def get_page_followers(
        self,
        page_id: str,
        page: int = 1,
        page_size: int = 10
    ) -> tuple[List[SocialMediaUser], int]:
        """Get followers of a page"""
        db_page = self.get_page_by_id(page_id)
        if not db_page:
            return [], 0
        
        query = self.db.query(SocialMediaUser).filter(
            SocialMediaUser.page_id == db_page.id,
            SocialMediaUser.connection_type.in_(["follower", "following"])
        )
        
        total = query.count()
        offset = (page - 1) * page_size
        followers = query.offset(offset).limit(page_size).all()
        
        return followers, total
    
    def get_recent_posts(
        self,
        page_id: str,
        limit: int = 15
    ) -> List[Post]:
        """Get recent posts of a page"""
        db_page = self.get_page_by_id(page_id)
        if not db_page:
            return []
        
        from sqlalchemy import desc, nullslast
        posts = self.db.query(Post).filter(
            Post.page_id == db_page.id
        ).order_by(nullslast(desc(Post.posted_at)), desc(Post.created_at)).limit(limit).all()
        
        return posts
