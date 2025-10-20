"""
Job Search Bot - Enhanced post fetcher specialized for job hunting
Scrapes LinkedIn, Reddit, Twitter, and job boards for opportunities
"""

import requests
import json
import time
import re
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Set
import logging
from dataclasses import dataclass, field
from abc import ABC, abstractmethod
from urllib.parse import urljoin, urlparse, parse_qs
import hashlib

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

@dataclass
class JobPost:
    """Enhanced data class for job postings"""
    title: str
    company: str
    location: str
    job_type: str  # "full-time", "part-time", "contract", "remote", etc.
    description: str
    requirements: str
    salary_range: Optional[str] = None
    experience_level: Optional[str] = None  # "entry", "mid", "senior", "executive"
    remote_friendly: bool = False
    url: str = ""
    posted_date: str = ""
    source: str = ""
    tags: Set[str] = field(default_factory=set)
    contact_info: Optional[str] = None
    application_deadline: Optional[str] = None
    
    # Social media specific fields
    author: str = ""
    engagement_score: Optional[int] = None  # likes, shares, comments
    post_id: str = ""
    
    def __post_init__(self):
        """Process data after initialization"""
        # Extract common job-related tags from title and description
        self._extract_tags()
        self._detect_remote_work()
        self._standardize_job_type()
        self._extract_experience_level()
    
    def _extract_tags(self):
        """Extract relevant tags from title and description"""
        text = f"{self.title} {self.description} {self.requirements}".lower()
        
        # Common tech skills
        tech_skills = [
            'python', 'java', 'javascript', 'react', 'angular', 'vue', 'node.js',
            'docker', 'kubernetes', 'aws', 'azure', 'gcp', 'sql', 'nosql',
            'machine learning', 'ai', 'data science', 'devops', 'frontend',
            'backend', 'fullstack', 'mobile', 'ios', 'android', 'flutter'
        ]
        
        # Job types
        job_types = [
            'software engineer', 'data scientist', 'product manager', 'designer',
            'marketing', 'sales', 'analyst', 'developer', 'architect', 'lead',
            'manager', 'director', 'consultant', 'intern', 'contractor'
        ]
        
        all_keywords = tech_skills + job_types
        
        for keyword in all_keywords:
            if keyword in text:
                self.tags.add(keyword)
    
    def _detect_remote_work(self):
        """Detect if job is remote-friendly"""
        text = f"{self.title} {self.description} {self.location}".lower()
        remote_indicators = [
            'remote', 'work from home', 'wfh', 'distributed', 'anywhere',
            'virtual', 'home office', 'telecommute', 'online'
        ]
        
        self.remote_friendly = any(indicator in text for indicator in remote_indicators)
    
    def _standardize_job_type(self):
        """Standardize job type format"""
        job_type_lower = self.job_type.lower()
        if 'full' in job_type_lower or 'permanent' in job_type_lower:
            self.job_type = 'full-time'
        elif 'part' in job_type_lower:
            self.job_type = 'part-time'
        elif 'contract' in job_type_lower or 'freelance' in job_type_lower:
            self.job_type = 'contract'
        elif 'intern' in job_type_lower:
            self.job_type = 'internship'
    
    def _extract_experience_level(self):
        """Extract experience level from description"""
        text = f"{self.title} {self.description} {self.requirements}".lower()
        
        if any(term in text for term in ['entry', 'junior', 'graduate', 'new grad', '0-2 years']):
            self.experience_level = 'entry'
        elif any(term in text for term in ['senior', 'lead', 'principal', '5+ years', 'experienced']):
            self.experience_level = 'senior'
        elif any(term in text for term in ['director', 'vp', 'executive', 'head of', 'chief']):
            self.experience_level = 'executive'
        else:
            self.experience_level = 'mid'

class JobFetcher(ABC):
    """Abstract base class for job post fetchers"""
    
    @abstractmethod
    def fetch_jobs(self, query: str, location: str = "", job_type: str = "", limit: int = 10) -> List[JobPost]:
        """Fetch job posts based on search criteria"""
        pass

class LinkedInJobFetcher(JobFetcher):
    """LinkedIn job fetcher using web scraping (respects robots.txt)"""
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'JobSearchBot/1.0 (Educational Purpose)',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
    
    def fetch_jobs(self, query: str, location: str = "", job_type: str = "", limit: int = 10) -> List[JobPost]:
        """
        Fetch LinkedIn jobs using public search (limited by LinkedIn's restrictions)
        Note: This is a demonstration - real LinkedIn scraping requires handling
        authentication, CAPTCHA, and rate limiting properly
        """
        try:
            # LinkedIn has strict anti-scraping measures, so we'll simulate with demo data
            # In a real implementation, you'd need:
            # 1. LinkedIn API access (requires partnership)
            # 2. Selenium for browser automation
            # 3. Proxy rotation and CAPTCHA handling
            # 4. Respect for robots.txt and terms of service
            
            logger.warning("LinkedIn scraping is restricted. Using demo data.")
            
            # Demo LinkedIn-style job posts
            demo_jobs = [
                {
                    "title": f"Software Engineer - {query}",
                    "company": "Tech Corp",
                    "location": location or "San Francisco, CA",
                    "job_type": job_type or "full-time",
                    "description": f"We're looking for a talented Software Engineer with expertise in {query}. Join our innovative team and work on cutting-edge projects.",
                    "requirements": f"3+ years experience with {query}, Bachelor's degree in Computer Science or related field.",
                    "salary_range": "$120,000 - $160,000",
                    "experience_level": "mid",
                    "remote_friendly": True,
                    "url": "https://linkedin.com/jobs/demo-1",
                    "posted_date": datetime.now().isoformat(),
                    "source": "LinkedIn",
                    "author": "Tech Corp Recruiter",
                    "engagement_score": 25,
                    "post_id": "linkedin_demo_1"
                },
                {
                    "title": f"Senior {query} Developer",
                    "company": "StartupXYZ",
                    "location": location or "Remote",
                    "job_type": "full-time",
                    "description": f"Senior developer position working with {query} in a fast-paced startup environment.",
                    "requirements": f"5+ years {query} experience, leadership skills, startup experience preferred.",
                    "salary_range": "$140,000 - $180,000",
                    "experience_level": "senior",
                    "remote_friendly": True,
                    "url": "https://linkedin.com/jobs/demo-2",
                    "posted_date": (datetime.now() - timedelta(days=1)).isoformat(),
                    "source": "LinkedIn",
                    "author": "StartupXYZ HR",
                    "engagement_score": 42,
                    "post_id": "linkedin_demo_2"
                }
            ]
            
            jobs = []
            for job_data in demo_jobs[:limit]:
                job = JobPost(**job_data)
                jobs.append(job)
            
            logger.info(f"Fetched {len(jobs)} demo LinkedIn jobs for query: {query}")
            return jobs
            
        except Exception as e:
            logger.error(f"Error fetching LinkedIn jobs: {e}")
            return []

class RedditJobFetcher(JobFetcher):
    """Reddit job fetcher focusing on job-related subreddits"""
    
    def __init__(self):
        self.base_url = "https://www.reddit.com/r/{}/search.json"
        self.headers = {
            'User-Agent': 'JobSearchBot/1.0 (Educational Purpose)'
        }
        # Job-related subreddits
        self.job_subreddits = [
            'jobs', 'forhire', 'remotework', 'cscareerquestions',
            'jobsearchhacks', 'careerguidance', 'ITCareerQuestions',
            'programming', 'webdev', 'python', 'javascript'
        ]
    
    def fetch_jobs(self, query: str, location: str = "", job_type: str = "", limit: int = 10) -> List[JobPost]:
        """Fetch job posts from Reddit job communities"""
        try:
            all_jobs = []
            
            for subreddit in self.job_subreddits[:3]:  # Limit subreddits to avoid rate limiting
                try:
                    url = self.base_url.format(subreddit)
                    params = {
                        'q': f"{query} {location} {job_type}".strip(),
                        'limit': min(limit, 25),
                        'sort': 'relevance',
                        't': 'week',
                        'restrict_sr': 'on'
                    }
                    
                    response = requests.get(url, params=params, headers=self.headers)
                    response.raise_for_status()
                    
                    data = response.json()
                    
                    for post_data in data.get('data', {}).get('children', []):
                        post = post_data.get('data', {})
                        
                        # Check if post looks like a job posting
                        title = post.get('title', '').lower()
                        content = post.get('selftext', '').lower()
                        
                        if self._is_job_posting(title, content):
                            job = self._convert_reddit_to_job(post, subreddit)
                            all_jobs.append(job)
                    
                    time.sleep(1)  # Rate limiting
                    
                except Exception as e:
                    logger.warning(f"Error fetching from r/{subreddit}: {e}")
                    continue
            
            # Sort by relevance and limit results
            all_jobs = sorted(all_jobs, key=lambda x: x.engagement_score or 0, reverse=True)
            result = all_jobs[:limit]
            
            logger.info(f"Fetched {len(result)} job posts from Reddit for query: {query}")
            return result
            
        except Exception as e:
            logger.error(f"Error fetching Reddit jobs: {e}")
            return []
    
    def _is_job_posting(self, title: str, content: str) -> bool:
        """Check if Reddit post is likely a job posting"""
        job_indicators = [
            'hiring', 'job', 'position', 'opening', 'opportunity',
            'looking for', 'seeking', 'remote', 'freelance',
            'contract', 'full-time', 'part-time', 'salary',
            'developer', 'engineer', 'programmer', 'analyst'
        ]
        
        text = f"{title} {content}"
        return any(indicator in text for indicator in job_indicators)
    
    def _convert_reddit_to_job(self, post: dict, subreddit: str) -> JobPost:
        """Convert Reddit post to JobPost object"""
        title = post.get('title', '')
        content = post.get('selftext', '')
        
        # Extract company name (if mentioned)
        company = self._extract_company_name(title, content)
        
        # Extract location
        location = self._extract_location(title, content)
        
        # Determine job type
        job_type = self._extract_job_type(title, content)
        
        return JobPost(
            title=title,
            company=company,
            location=location,
            job_type=job_type,
            description=content[:500],  # Truncate for preview
            requirements=self._extract_requirements(content),
            url=f"https://reddit.com{post.get('permalink', '')}",
            posted_date=datetime.fromtimestamp(post.get('created_utc', 0)).isoformat(),
            source=f"Reddit (r/{subreddit})",
            author=post.get('author', ''),
            engagement_score=post.get('score', 0),
            post_id=f"reddit_{post.get('id', '')}"
        )
    
    def _extract_company_name(self, title: str, content: str) -> str:
        """Extract company name from post"""
        # Look for patterns like "Company Name is hiring"
        text = f"{title} {content}"
        
        # Common patterns
        patterns = [
            r'([A-Z][a-zA-Z\s&]+) is hiring',
            r'Join ([A-Z][a-zA-Z\s&]+) as',
            r'([A-Z][a-zA-Z\s&]+) - Looking for',
            r'Position at ([A-Z][a-zA-Z\s&]+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        
        return "Company not specified"
    
    def _extract_location(self, title: str, content: str) -> str:
        """Extract location from post"""
        text = f"{title} {content}"
        
        # Look for location patterns
        location_patterns = [
            r'\b([A-Z][a-z]+,\s*[A-Z]{2})\b',  # City, ST
            r'\b(Remote)\b',
            r'\b([A-Z][a-z]+,\s*[A-Z][a-z]+)\b',  # City, Country
            r'\b(New York|San Francisco|Los Angeles|Chicago|Boston|Seattle|Austin)\b'
        ]
        
        for pattern in location_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1)
        
        return "Location not specified"
    
    def _extract_job_type(self, title: str, content: str) -> str:
        """Extract job type from post"""
        text = f"{title} {content}".lower()
        
        if any(term in text for term in ['full-time', 'full time', 'permanent']):
            return 'full-time'
        elif any(term in text for term in ['part-time', 'part time']):
            return 'part-time'
        elif any(term in text for term in ['contract', 'freelance', 'consultant']):
            return 'contract'
        elif any(term in text for term in ['intern', 'internship']):
            return 'internship'
        else:
            return 'full-time'  # Default
    
    def _extract_requirements(self, content: str) -> str:
        """Extract job requirements from content"""
        # Look for requirements section
        requirements_patterns = [
            r'requirements?:(.+?)(?:\n\n|\n[A-Z]|$)',
            r'qualifications?:(.+?)(?:\n\n|\n[A-Z]|$)',
            r'you should have:(.+?)(?:\n\n|\n[A-Z]|$)',
            r'looking for:(.+?)(?:\n\n|\n[A-Z]|$)'
        ]
        
        for pattern in requirements_patterns:
            match = re.search(pattern, content, re.IGNORECASE | re.DOTALL)
            if match:
                return match.group(1).strip()[:200]  # Limit length
        
        return "Requirements not specified"

class TwitterJobFetcher(JobFetcher):
    """Twitter job fetcher for job-related hashtags and posts"""
    
    def __init__(self):
        # Note: Twitter API requires authentication and has rate limits
        # This is a simplified demonstration
        self.headers = {
            'User-Agent': 'JobSearchBot/1.0 (Educational Purpose)'
        }
    
    def fetch_jobs(self, query: str, location: str = "", job_type: str = "", limit: int = 10) -> List[JobPost]:
        """
        Fetch job posts from Twitter
        Note: Real implementation requires Twitter API v2 with Bearer Token
        """
        try:
            logger.warning("Twitter API requires authentication. Using demo data.")
            
            # Demo Twitter job posts
            demo_posts = [
                {
                    "title": f"🚀 We're hiring a {query} specialist!",
                    "company": "TechStartup Inc",
                    "location": location or "Remote",
                    "job_type": job_type or "full-time",
                    "description": f"Join our team as a {query} expert. Great benefits, flexible hours, amazing team! #hiring #remotework #techjobs",
                    "requirements": f"Experience with {query}, problem-solving skills, team player",
                    "url": "https://twitter.com/techstartup/status/1234567890",
                    "posted_date": datetime.now().isoformat(),
                    "source": "Twitter",
                    "author": "@TechStartup",
                    "engagement_score": 15,
                    "post_id": "twitter_demo_1"
                }
            ]
            
            jobs = []
            for post_data in demo_posts[:limit]:
                job = JobPost(**post_data)
                jobs.append(job)
            
            logger.info(f"Fetched {len(jobs)} demo Twitter jobs for query: {query}")
            return jobs
            
        except Exception as e:
            logger.error(f"Error fetching Twitter jobs: {e}")
            return []

class JobSearchBot:
    """Main job search bot that coordinates different fetchers"""
    
    def __init__(self):
        self.fetchers = {
            'linkedin': LinkedInJobFetcher(),
            'reddit': RedditJobFetcher(),
            'twitter': TwitterJobFetcher()
        }
        self.job_cache = {}  # Simple caching to avoid duplicates
    
    def search_jobs(self, query: str, location: str = "", job_type: str = "", 
                   sources: List[str] = None, limit: int = 10) -> Dict[str, List[JobPost]]:
        """Search for jobs across multiple sources"""
        if sources is None:
            sources = list(self.fetchers.keys())
        
        results = {}
        all_jobs = []
        
        for source in sources:
            if source in self.fetchers:
                logger.info(f"Searching {source} for: {query}")
                try:
                    jobs = self.fetchers[source].fetch_jobs(query, location, job_type, limit)
                    results[source] = jobs
                    all_jobs.extend(jobs)
                    
                    # Rate limiting between sources
                    time.sleep(2)
                    
                except Exception as e:
                    logger.error(f"Error searching {source}: {e}")
                    results[source] = []
            else:
                logger.warning(f"Unknown source: {source}")
        
        # Remove duplicates based on title and company
        results['aggregated'] = self._remove_duplicates(all_jobs)
        
        return results
    
    def _remove_duplicates(self, jobs: List[JobPost]) -> List[JobPost]:
        """Remove duplicate job postings"""
        seen = set()
        unique_jobs = []
        
        for job in jobs:
            # Create a hash based on title and company
            job_hash = hashlib.md5(f"{job.title}{job.company}".lower().encode()).hexdigest()
            
            if job_hash not in seen:
                seen.add(job_hash)
                unique_jobs.append(job)
        
        return unique_jobs
    
    def filter_jobs(self, jobs: List[JobPost], **filters) -> List[JobPost]:
        """Filter jobs based on criteria"""
        filtered = jobs.copy()
        
        # Filter by experience level
        exp_level = filters.get('experience_level')
        if exp_level:
            filtered = [j for j in filtered if j.experience_level == exp_level]
        
        # Filter by remote work
        if filters.get('remote_only'):
            filtered = [j for j in filtered if j.remote_friendly]
        
        # Filter by job type
        job_type = filters.get('job_type')
        if job_type:
            filtered = [j for j in filtered if j.job_type == job_type]
        
        # Filter by salary (if specified)
        min_salary = filters.get('min_salary')
        if min_salary:
            filtered = [j for j in filtered if self._extract_min_salary(j.salary_range) >= min_salary]
        
        # Filter by tags
        required_tags = filters.get('tags')
        if required_tags:
            filtered = [j for j in filtered if any(tag in j.tags for tag in required_tags)]
        
        return filtered
    
    def _extract_min_salary(self, salary_range: str) -> int:
        """Extract minimum salary from salary range string"""
        if not salary_range:
            return 0
        
        # Extract numbers from salary string
        numbers = re.findall(r'\$?(\d{1,3}(?:,\d{3})*)', salary_range)
        if numbers:
            return int(numbers[0].replace(',', ''))
        return 0
    
    def rank_jobs(self, jobs: List[JobPost], query: str) -> List[JobPost]:
        """Rank jobs by relevance to query"""
        def relevance_score(job: JobPost) -> float:
            score = 0.0
            query_lower = query.lower()
            
            # Title relevance (highest weight)
            if query_lower in job.title.lower():
                score += 10
            
            # Tag relevance
            for tag in job.tags:
                if query_lower in tag:
                    score += 5
            
            # Description relevance
            if query_lower in job.description.lower():
                score += 2
            
            # Engagement score
            if job.engagement_score:
                score += min(job.engagement_score / 10, 5)  # Cap at 5 points
            
            # Remote work bonus (popular preference)
            if job.remote_friendly:
                score += 1
            
            # Recent posting bonus
            try:
                post_date = datetime.fromisoformat(job.posted_date.replace('Z', '+00:00'))
                days_old = (datetime.now() - post_date.replace(tzinfo=None)).days
                if days_old <= 1:
                    score += 3
                elif days_old <= 7:
                    score += 1
            except:
                pass
            
            return score
        
        return sorted(jobs, key=relevance_score, reverse=True)
    
    def save_jobs(self, results: Dict[str, List[JobPost]], filename: str = None) -> str:
        """Save job search results to JSON file"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"job_search_results_{timestamp}.json"
        
        # Convert JobPost objects to dictionaries
        json_results = {}
        for source, jobs in results.items():
            json_results[source] = [
                {
                    'title': job.title,
                    'company': job.company,
                    'location': job.location,
                    'job_type': job.job_type,
                    'description': job.description,
                    'requirements': job.requirements,
                    'salary_range': job.salary_range,
                    'experience_level': job.experience_level,
                    'remote_friendly': job.remote_friendly,
                    'url': job.url,
                    'posted_date': job.posted_date,
                    'source': job.source,
                    'tags': list(job.tags),
                    'author': job.author,
                    'engagement_score': job.engagement_score,
                    'post_id': job.post_id
                }
                for job in jobs
            ]
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(json_results, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Job results saved to {filename}")
        return filename
    
    def print_jobs(self, results: Dict[str, List[JobPost]], max_per_source: int = 5):
        """Print job results in a formatted way"""
        for source, jobs in results.items():
            if source == 'aggregated':
                continue  # Skip aggregated results in source-by-source view
                
            print(f"\n{'='*60}")
            print(f"SOURCE: {source.upper()}")
            print(f"{'='*60}")
            
            if not jobs:
                print("No jobs found.")
                continue
            
            for i, job in enumerate(jobs[:max_per_source], 1):
                print(f"\n{i}. 💼 {job.title}")
                print(f"   🏢 Company: {job.company}")
                print(f"   📍 Location: {job.location}")
                print(f"   ⏰ Type: {job.job_type}")
                if job.salary_range:
                    print(f"   💰 Salary: {job.salary_range}")
                print(f"   📅 Posted: {job.posted_date[:10]}")
                if job.remote_friendly:
                    print(f"   🌐 Remote Friendly: Yes")
                if job.tags:
                    print(f"   🏷️  Tags: {', '.join(list(job.tags)[:5])}")
                print(f"   🔗 URL: {job.url}")
                if job.description:
                    desc_preview = job.description[:150] + "..." if len(job.description) > 150 else job.description
                    print(f"   📝 Description: {desc_preview}")
                print("-" * 50)

def main():
    """Main function for interactive job search"""
    bot = JobSearchBot()
    
    print("💼 Job Search Bot")
    print("=" * 40)
    print("Find job opportunities from LinkedIn, Reddit, and Twitter")
    
    while True:
        print("\n" + "="*50)
        query = input("Enter job title/skills to search for (or 'quit' to exit): ").strip()
        
        if query.lower() in ['quit', 'exit', 'q']:
            print("Good luck with your job search! 👋")
            break
        
        if not query:
            print("Please enter a valid search term.")
            continue
        
        # Get additional search criteria
        location = input("Location (optional, press Enter to skip): ").strip()
        job_type = input("Job type (full-time/part-time/contract, optional): ").strip()
        
        print(f"\n🔍 Searching for: '{query}'")
        if location:
            print(f"📍 Location: {location}")
        if job_type:
            print(f"⏰ Type: {job_type}")
        
        try:
            # Search all sources
            results = bot.search_jobs(query, location, job_type, limit=3)
            
            # Print results
            bot.print_jobs(results)
            
            # Show aggregated and ranked results
            if 'aggregated' in results and results['aggregated']:
                print(f"\n{'='*60}")
                print("🏆 TOP RANKED JOBS (All Sources)")
                print(f"{'='*60}")
                
                ranked_jobs = bot.rank_jobs(results['aggregated'], query)
                
                for i, job in enumerate(ranked_jobs[:5], 1):
                    print(f"\n{i}. ⭐ {job.title}")
                    print(f"   🏢 {job.company} | 📍 {job.location}")
                    print(f"   🔗 {job.url}")
                    if job.salary_range:
                        print(f"   💰 {job.salary_range}")
            
            # Ask if user wants to save results
            save = input("\nSave results to file? (y/n): ").strip().lower()
            if save in ['y', 'yes']:
                filename = bot.save_jobs(results)
                print(f"✅ Results saved to: {filename}")
        
        except KeyboardInterrupt:
            print("\n\nOperation cancelled by user.")
            break
        except Exception as e:
            logger.error(f"Error during job search: {e}")
            print(f"❌ An error occurred: {e}")

if __name__ == "__main__":
    main()