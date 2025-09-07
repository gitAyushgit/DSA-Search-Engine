import asyncio
import json
import re
import time
from typing import List, Dict, Optional
from playwright.async_api import async_playwright
from bs4 import BeautifulSoup
from app.models import Problem
from config import Config

class LeetCodeScraper:
    """LeetCode problem scraper using Playwright and BeautifulSoup"""
    
    def __init__(self):
        self.base_url = Config.LEETCODE_BASE_URL
        self.delay = Config.SCRAPING_DELAY
        self.max_retries = Config.MAX_RETRIES
    
    async def scrape_problems(self, max_problems: int = 2500) -> List[Problem]:
        """Scrape LeetCode problems"""
        problems = []
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            
            try:
                # Navigate to problems page
                await page.goto(f"{self.base_url}/problems/")
                await page.wait_for_load_state('networkidle')
                
                # Wait for problems to load
                await page.wait_for_selector('[data-cy="question-title"]', timeout=10000)
                
                # Scroll to load more problems
                await self._scroll_to_load_problems(page, max_problems)
                
                # Get problem links
                problem_links = await self._get_problem_links(page, max_problems)
                
                print(f"Found {len(problem_links)} problems to scrape")
                
                # Scrape each problem
                for i, link in enumerate(problem_links):
                    try:
                        problem = await self._scrape_problem(page, link)
                        if problem:
                            problems.append(problem)
                            print(f"Scraped problem {i+1}/{len(problem_links)}: {problem.title}")
                        
                        # Delay between requests
                        await asyncio.sleep(self.delay)
                        
                    except Exception as e:
                        print(f"Error scraping problem {link}: {e}")
                        continue
                
            finally:
                await browser.close()
        
        return problems
    
    async def _scroll_to_load_problems(self, page, max_problems: int):
        """Scroll to load more problems"""
        last_height = await page.evaluate('document.body.scrollHeight')
        
        while len(await page.query_selector_all('[data-cy="question-title"]')) < max_problems:
            # Scroll down
            await page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
            await page.wait_for_timeout(2000)
            
            # Check if new content loaded
            new_height = await page.evaluate('document.body.scrollHeight')
            if new_height == last_height:
                break
            last_height = new_height
    
    async def _get_problem_links(self, page, max_problems: int) -> List[str]:
        """Get problem links from the problems page"""
        links = await page.evaluate('''
            () => {
                const links = Array.from(document.querySelectorAll('a[href*="/problems/"]'));
                return links.slice(0, ''' + str(max_problems) + ''').map(link => link.href);
            }
        ''')
        
        # Remove duplicates and filter valid problem links
        unique_links = list(set(links))
        problem_links = [link for link in unique_links if '/problems/' in link and not link.endswith('/problems/')]
        
        return problem_links[:max_problems]
    
    async def _scrape_problem(self, page, url: str) -> Optional[Problem]:
        """Scrape individual problem page"""
        try:
            await page.goto(url, wait_until='networkidle')
            
            # Wait for content to load
            await page.wait_for_selector('h1', timeout=5000)
            
            # Get page content
            content = await page.content()
            soup = BeautifulSoup(content, 'html.parser')
            
            # Extract problem information
            problem_id = self._extract_problem_id(url)
            title = self._extract_title(soup)
            difficulty = self._extract_difficulty(soup)
            category = self._extract_category(soup)
            description = self._extract_description(soup)
            tags = self._extract_tags(soup)
            acceptance_rate = self._extract_acceptance_rate(soup)
            
            if not title or not problem_id:
                return None
            
            return Problem(
                id=problem_id,
                title=title,
                difficulty=difficulty or 'Unknown',
                category=category or 'Algorithms',
                description=description or '',
                tags=tags or [],
                url=url,
                acceptance_rate=acceptance_rate or 0.0
            )
            
        except Exception as e:
            print(f"Error scraping {url}: {e}")
            return None
    
    def _extract_problem_id(self, url: str) -> Optional[int]:
        """Extract problem ID from URL"""
        match = re.search(r'/problems/([^/]+)/?$', url)
        if match:
            # Try to extract numeric ID from slug
            slug = match.group(1)
            # For now, use hash of slug as ID
            return hash(slug) % 1000000
        return None
    
    def _extract_title(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract problem title"""
        title_elem = soup.find('h1')
        if title_elem:
            return title_elem.get_text().strip()
        
        # Alternative selectors
        title_elem = soup.find('span', {'data-cy': 'question-title'})
        if title_elem:
            return title_elem.get_text().strip()
        
        return None
    
    def _extract_difficulty(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract problem difficulty"""
        difficulty_elem = soup.find('span', {'class': re.compile(r'difficulty', re.I)})
        if difficulty_elem:
            text = difficulty_elem.get_text().strip()
            if 'easy' in text.lower():
                return 'Easy'
            elif 'medium' in text.lower():
                return 'Medium'
            elif 'hard' in text.lower():
                return 'Hard'
        
        return None
    
    def _extract_category(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract problem category"""
        # Look for category in breadcrumbs or tags
        category_elem = soup.find('a', {'href': re.compile(r'/tag/')})
        if category_elem:
            return category_elem.get_text().strip()
        
        return 'Algorithms'
    
    def _extract_description(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract problem description"""
        # Look for description in various possible locations
        desc_selectors = [
            '[data-cy="question-content"]',
            '.question-content',
            '.description',
            '[class*="content"]'
        ]
        
        for selector in desc_selectors:
            desc_elem = soup.select_one(selector)
            if desc_elem:
                # Clean up the description
                text = desc_elem.get_text()
                text = re.sub(r'\s+', ' ', text).strip()
                if len(text) > 50:  # Ensure it's substantial
                    return text
        
        return None
    
    def _extract_tags(self, soup: BeautifulSoup) -> List[str]:
        """Extract problem tags"""
        tags = []
        
        # Look for tag elements
        tag_elements = soup.find_all('a', {'href': re.compile(r'/tag/')})
        for tag_elem in tag_elements:
            tag_text = tag_elem.get_text().strip()
            if tag_text and len(tag_text) < 50:  # Reasonable tag length
                tags.append(tag_text)
        
        # Also look for difficulty as a tag
        difficulty = self._extract_difficulty(soup)
        if difficulty:
            tags.append(difficulty)
        
        return list(set(tags))  # Remove duplicates
    
    def _extract_acceptance_rate(self, soup: BeautifulSoup) -> Optional[float]:
        """Extract acceptance rate"""
        # Look for acceptance rate in various formats
        rate_patterns = [
            r'(\d+(?:\.\d+)?)%',
            r'(\d+(?:\.\d+)?)\s*%'
        ]
        
        text = soup.get_text()
        for pattern in rate_patterns:
            match = re.search(pattern, text)
            if match:
                try:
                    return float(match.group(1))
                except ValueError:
                    continue
        
        return None

# Sample data for testing when scraping is not available
SAMPLE_PROBLEMS = [
    {
        "id": 1,
        "title": "Two Sum",
        "difficulty": "Easy",
        "category": "Array",
        "description": "Given an array of integers nums and an integer target, return indices of the two numbers such that they add up to target.",
        "tags": ["Array", "Hash Table", "Easy"],
        "url": "https://leetcode.com/problems/two-sum/",
        "acceptance_rate": 45.5
    },
    {
        "id": 2,
        "title": "Add Two Numbers",
        "difficulty": "Medium",
        "category": "Linked List",
        "description": "You are given two non-empty linked lists representing two non-negative integers. The digits are stored in reverse order, and each of their nodes contains a single digit.",
        "tags": ["Linked List", "Math", "Medium"],
        "url": "https://leetcode.com/problems/add-two-numbers/",
        "acceptance_rate": 35.2
    },
    {
        "id": 3,
        "title": "Longest Substring Without Repeating Characters",
        "difficulty": "Medium",
        "category": "String",
        "description": "Given a string s, find the length of the longest substring without repeating characters.",
        "tags": ["String", "Sliding Window", "Medium"],
        "url": "https://leetcode.com/problems/longest-substring-without-repeating-characters/",
        "acceptance_rate": 32.1
    }
]

def create_sample_problems() -> List[Problem]:
    """Create sample problems for testing"""
    return [Problem.from_dict(problem_data) for problem_data in SAMPLE_PROBLEMS]
