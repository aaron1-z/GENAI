from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class SocialMediaUser(Base):
    __tablename__ = "social_media_users"
    
    id = Column(Integer, primary_key=True, index=True)
    page_id = Column(Integer, ForeignKey("pages.id"), nullable=False)
    linkedin_id = Column(String(255), index=True)
    name = Column(String(500), nullable=False)
    profile_url = Column(String(1000))
    profile_picture_url = Column(String(1000))
    headline = Column(String(1000))
    location = Column(String(255))
    connection_type = Column(String(50))  # 'follower', 'employee', 'following'
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    page = relationship("Page", back_populates="employees")
    comments = relationship("Comment", back_populates="author", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<SocialMediaUser(id={self.id}, name='{self.name}')>"


