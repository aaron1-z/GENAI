# LinkedIn Insights Microservice

A FastAPI-based microservice for scraping and managing LinkedIn company page insights, including page details, posts, comments, and employee information.

## Features

### Mandatory Requirements
- ✅ LinkedIn page scraper for page details, posts, comments, and employees
- ✅ MySQL database with proper relationships between entities
- ✅ RESTful API endpoints with filtering and pagination
- ✅ Real-time scraping when page not in database
- ✅ Postman collection for API testing

### Bonus Features
- ✅ Asynchronous operations for better performance
- ✅ Clean code structure following SOLID principles

## Project Structure

```
.
├── app/
│   ├── api/v1/          # API endpoints
│   ├── core/            # Configuration and database
│   ├── models/          # SQLAlchemy database models
│   ├── schemas/          # Pydantic request/response schemas
│   ├── services/        # Business logic (scraper, page service)
│   └── main.py          # FastAPI application
├── scripts/
│   └── init_db.py       # Database initialization
├── tests/               # Test files
├── requirements.txt     # Python dependencies
├── postman_collection.json  # Postman API collection
└── README.md           # This file
```

## Setup Instructions

### Prerequisites
- Python 3.11+
- MySQL 8.0+
- Chrome browser
- ChromeDriver (matching Chrome version)

### Installation

1. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Install ChromeDriver:**
   - Download from: https://chromedriver.chromium.org/downloads
   - Place `chromedriver.exe` in project folder
   - Ensure ChromeDriver version matches your Chrome version

3. **Set up MySQL database:**
   ```sql
   CREATE DATABASE linkedin_insights;
   ```

4. **Create `.env` file:**
   ```env
   DATABASE_URL=mysql+pymysql://root:yourpassword@localhost:3306/linkedin_insights
   ```
   Replace `yourpassword` with your MySQL root password.

5. **Initialize database tables:**
   ```bash
   python scripts/init_db.py
   ```

6. **Run the server:**
   ```bash
   uvicorn app.main:app --reload
   ```

## API Documentation

Once the server is running, access:
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

## API Endpoints

### Pages
- `GET /api/v1/pages/{page_id}` - Get page details by page_id (scrapes if not in DB)
  - Query params: `force_refresh` (bool) - Force re-scraping
  
- `GET /api/v1/pages/` - Search pages with filters
  - Query params:
    - `name` (str) - Search by page name (similar search)
    - `industry` (str) - Filter by industry
    - `min_followers` (int) - Minimum follower count
    - `max_followers` (int) - Maximum follower count
    - `page` (int) - Page number for pagination
    - `page_size` (int) - Items per page

- `GET /api/v1/pages/{page_id}/followers` - Get followers/following of a page
  - Query params: `page`, `page_size`

### Posts
- `GET /api/v1/posts/{page_id}/recent` - Get recent posts of a page
  - Query params: `limit` (int, 1-25) - Number of posts to return

## Database Schema

- **pages** - LinkedIn company pages
- **posts** - Posts from pages
- **comments** - Comments on posts
- **social_media_users** - Users/employees/followers

Relationships:
- Page → Posts (one-to-many)
- Page → SocialMediaUsers (one-to-many)
- Post → Comments (one-to-many)
- Comment → SocialMediaUser (many-to-one)

## Testing

Import `postman_collection.json` into Postman for testing all endpoints.

## Technologies Used

- **FastAPI** - Web framework
- **SQLAlchemy** - ORM
- **MySQL** - Database
- **Selenium** - Web scraping
- **BeautifulSoup** - HTML parsing
- **Pydantic** - Data validation

## Notes

- LinkedIn scraping works best with public company pages
- Some pages may require authentication
- ChromeDriver must be in PATH or project directory
- Database connection string supports URL encoding for special characters in passwords
