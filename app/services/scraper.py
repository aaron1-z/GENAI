import time
import re
from typing import Optional, List, Dict
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from bs4 import BeautifulSoup
import logging

logger = logging.getLogger(__name__)


class LinkedInScraper:
    def __init__(self):
        self.base_url = "https://www.linkedin.com"
        self.driver = None
        
    def _get_driver(self):
        """Initialize and return a Chrome WebDriver instance"""
        if self.driver is None:
            chrome_options = Options()
            chrome_options.add_argument("--headless")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
            self.driver = webdriver.Chrome(options=chrome_options)
        return self.driver
    
    def _close_driver(self):
        """Close the WebDriver instance"""
        if self.driver:
            self.driver.quit()
            self.driver = None
    
    def _parse_number(self, text: str) -> int:
        """Parse numbers with K, M suffixes"""
        if not text:
            return 0
        text = text.strip().replace(",", "").upper()
        if "K" in text:
            return int(float(text.replace("K", "")) * 1000)
        elif "M" in text:
            return int(float(text.replace("M", "")) * 1000000)
        else:
            try:
                return int(text)
            except:
                return 0
    
    def scrape_page(self, page_id: str) -> Dict:
        """
        Scrape LinkedIn page details
        Returns a dictionary with page information
        """
        try:
            driver = self._get_driver()
            url = f"{self.base_url}/company/{page_id}/"
            logger.info(f"Scraping page: {url}")
            
            driver.get(url)
            time.sleep(5)  # Wait for page to load
            
            # Get page source and parse with BeautifulSoup
            soup = BeautifulSoup(driver.page_source, 'html.parser')
            
            page_data = {
                "page_id": page_id,
                "url": url,
                "name": "",
                "linkedin_id": "",
                "profile_picture_url": "",
                "description": "",
                "website": "",
                "industry": "",
                "total_followers": 0,
                "head_count": None,
                "specialities": "",
            }
            
            # Extract page name
            try:
                name_elem = driver.find_element(By.CSS_SELECTOR, "h1.org-top-card-summary__title")
                page_data["name"] = name_elem.text.strip()
            except:
                try:
                    name_elem = soup.find("h1", class_="org-top-card-summary__title")
                    if name_elem:
                        page_data["name"] = name_elem.get_text(strip=True)
                except:
                    pass
            
            # Extract description
            try:
                desc_elem = driver.find_element(By.CSS_SELECTOR, "p.org-top-card-summary__tagline")
                page_data["description"] = desc_elem.text.strip()
            except:
                try:
                    desc_elem = soup.find("p", class_="org-top-card-summary__tagline")
                    if desc_elem:
                        page_data["description"] = desc_elem.get_text(strip=True)
                except:
                    pass
            
            # Extract followers
            try:
                followers_elem = driver.find_element(By.CSS_SELECTOR, "div.org-top-card-summary-info-list__info-item")
                followers_text = followers_elem.text.strip()
                if "followers" in followers_text.lower():
                    page_data["total_followers"] = self._parse_number(followers_text.split()[0])
            except:
                pass
            
            # Extract website
            try:
                website_elem = driver.find_element(By.CSS_SELECTOR, "a.org-top-card-summary-info-list__info-item-link")
                page_data["website"] = website_elem.get_attribute("href")
            except:
                pass
            
            # Extract industry
            try:
                industry_elems = driver.find_elements(By.CSS_SELECTOR, "div.org-top-card-summary-info-list__info-item")
                for elem in industry_elems:
                    text = elem.text.strip()
                    if "followers" not in text.lower() and "employees" not in text.lower():
                        page_data["industry"] = text
                        break
            except:
                pass
            
            # Extract profile picture
            try:
                img_elem = driver.find_element(By.CSS_SELECTOR, "img.org-top-card-primary-content__logo")
                page_data["profile_picture_url"] = img_elem.get_attribute("src")
            except:
                pass
            
            # Extract head count
            try:
                employees_text = driver.find_element(By.XPATH, "//div[contains(text(), 'employees')]").text
                page_data["head_count"] = self._parse_number(employees_text.split()[0])
            except:
                pass
            
            # Try to get LinkedIn ID from page source
            try:
                page_source = driver.page_source
                match = re.search(r'"entityUrn":"urn:li:fs_company:(\d+)"', page_source)
                if match:
                    page_data["linkedin_id"] = match.group(1)
            except:
                pass
            
            return page_data
            
        except Exception as e:
            logger.error(f"Error scraping page {page_id}: {str(e)}")
            raise
        finally:
            self._close_driver()
    
    def scrape_posts(self, page_id: str, limit: int = 20) -> List[Dict]:
        """
        Scrape posts from a LinkedIn page
        Returns a list of post dictionaries
        """
        try:
            driver = self._get_driver()
            url = f"{self.base_url}/company/{page_id}/posts/"
            logger.info(f"Scraping posts from: {url}")
            
            driver.get(url)
            time.sleep(5)
            
            posts = []
            scroll_pause = 2
            max_scrolls = 5
            
            # Scroll to load more posts
            for _ in range(max_scrolls):
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(scroll_pause)
                if len(posts) >= limit:
                    break
            
            soup = BeautifulSoup(driver.page_source, 'html.parser')
            
            # Find post elements (LinkedIn structure may vary)
            post_elements = soup.find_all("div", class_=re.compile("feed-shared-update-v2"))
            
            for post_elem in post_elements[:limit]:
                post_data = {
                    "linkedin_post_id": "",
                    "content": "",
                    "post_url": "",
                    "image_url": "",
                    "like_count": 0,
                    "comment_count": 0,
                    "share_count": 0,
                    "posted_at": None,
                }
                
                # Extract content
                content_elem = post_elem.find("span", class_=re.compile("feed-shared-text"))
                if content_elem:
                    post_data["content"] = content_elem.get_text(strip=True)
                
                # Extract engagement counts
                engagement_elem = post_elem.find("span", class_=re.compile("social-actions-button"))
                if engagement_elem:
                    engagement_text = engagement_elem.get_text(strip=True)
                    # Try to parse likes, comments, shares
                    pass
                
                posts.append(post_data)
            
            return posts
            
        except Exception as e:
            logger.error(f"Error scraping posts for {page_id}: {str(e)}")
            return []
        finally:
            self._close_driver()
    
    def scrape_comments(self, post_url: str, limit: int = 50) -> List[Dict]:
        """Scrape comments from a post"""
        try:
            driver = self._get_driver()
            driver.get(post_url)
            time.sleep(3)
            
            comments = []
            soup = BeautifulSoup(driver.page_source, 'html.parser')
            
            # Find comment elements
            comment_elements = soup.find_all("div", class_=re.compile("comments-comment-item"))
            
            for comment_elem in comment_elements[:limit]:
                comment_data = {
                    "linkedin_comment_id": "",
                    "content": "",
                    "author_name": "",
                    "like_count": 0,
                }
                
                content_elem = comment_elem.find("span", class_=re.compile("comments-comment-item__main-content"))
                if content_elem:
                    comment_data["content"] = content_elem.get_text(strip=True)
                
                author_elem = comment_elem.find("span", class_=re.compile("comments-post-meta__actor"))
                if author_elem:
                    comment_data["author_name"] = author_elem.get_text(strip=True)
                
                comments.append(comment_data)
            
            return comments
            
        except Exception as e:
            logger.error(f"Error scraping comments: {str(e)}")
            return []
        finally:
            self._close_driver()
    
    def scrape_employees(self, page_id: str, limit: int = 50) -> List[Dict]:
        """Scrape employees/people working at the company"""
        try:
            driver = self._get_driver()
            url = f"{self.base_url}/company/{page_id}/people/"
            logger.info(f"Scraping employees from: {url}")
            
            driver.get(url)
            time.sleep(5)
            
            employees = []
            soup = BeautifulSoup(driver.page_source, 'html.parser')
            
            # Find employee elements
            employee_elements = soup.find_all("li", class_=re.compile("org-people-profile-card"))
            
            for emp_elem in employee_elements[:limit]:
                employee_data = {
                    "linkedin_id": "",
                    "name": "",
                    "profile_url": "",
                    "profile_picture_url": "",
                    "headline": "",
                    "location": "",
                    "connection_type": "employee",
                }
                
                name_elem = emp_elem.find("span", class_=re.compile("org-people-profile-card__profile-title"))
                if name_elem:
                    employee_data["name"] = name_elem.get_text(strip=True)
                
                headline_elem = emp_elem.find("div", class_=re.compile("org-people-profile-card__profile-info"))
                if headline_elem:
                    employee_data["headline"] = headline_elem.get_text(strip=True)
                
                employees.append(employee_data)
            
            return employees
            
        except Exception as e:
            logger.error(f"Error scraping employees for {page_id}: {str(e)}")
            return []
        finally:
            self._close_driver()


