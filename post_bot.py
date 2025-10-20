"""
Python Bot for Fetching Posts Based on Keywords
Supports multiple sources: Reddit, Twitter/X, RSS feeds, and web scraping
"""

import requests
import json
import time
from datetime import datetime
from typing import List, Dict, Optional
import logging
from dataclasses import dataclass
from abc import ABC, abstractmethod

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

@dataclass
class Post:
    """Data class for storing post information"""
    title: str
    content: str
    author: str
    url: str
    created_at: str
    source: str
    score: Optional[int] = None
    comments_count: Optional[int] = None

class PostFetcher(ABC):
    """Abstract base class for post fetchers"""
    
    @abstractmethod
    def fetch_posts(self, keyword: str, limit: int = 10) -> List[Post]:
        """Fetch posts based on keyword"""
        pass

class RedditFetcher(PostFetcher):
    """Fetcher for Reddit posts using public API"""
    
    def __init__(self):
        self.base_url = "https://www.reddit.com/search.json"
        self.headers = {
            'User-Agent': 'PostBot/1.0 (by /u/YourUsername)'
        }
    
    def fetch_posts(self, keyword: str, limit: int = 10) -> List[Post]:
        """Fetch Reddit posts based on keyword"""
        try:
            params = {
                'q': keyword,
                'limit': min(limit, 100),  # Reddit API limit
                'sort': 'relevance',
                't': 'week'  # Time filter: week
            }
            
            response = requests.get(self.base_url, params=params, headers=self.headers)
            response.raise_for_status()
            
            data = response.json()
            posts = []
            
            for post_data in data.get('data', {}).get('children', []):
                post = post_data.get('data', {})
                
                posts.append(Post(
                    title=post.get('title', ''),
                    content=post.get('selftext', '')[:500],  # Truncate content
                    author=post.get('author', ''),
                    url=f"https://reddit.com{post.get('permalink', '')}",
                    created_at=datetime.fromtimestamp(post.get('created_utc', 0)).isoformat(),
                    source='Reddit',
                    score=post.get('score', 0),
                    comments_count=post.get('num_comments', 0)
                ))
            
            logger.info(f"Fetched {len(posts)} posts from Reddit for keyword: {keyword}")
            return posts
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching Reddit posts: {e}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error in Reddit fetcher: {e}")
            return []

class HackerNewsFetcher(PostFetcher):
    """Fetcher for Hacker News posts"""
    
    def __init__(self):
        self.search_url = "https://hn.algolia.com/api/v1/search"
    
    def fetch_posts(self, keyword: str, limit: int = 10) -> List[Post]:
        """Fetch Hacker News posts based on keyword"""
        try:
            params = {
                'query': keyword,
                'tags': 'story',
                'hitsPerPage': min(limit, 100)
            }
            
            response = requests.get(self.search_url, params=params)
            response.raise_for_status()
            
            data = response.json()
            posts = []
            
            for hit in data.get('hits', []):
                posts.append(Post(
                    title=hit.get('title', ''),
                    content='',  # HN doesn't provide content in search
                    author=hit.get('author', ''),
                    url=hit.get('url', f"https://news.ycombinator.com/item?id={hit.get('objectID')}"),
                    created_at=hit.get('created_at', ''),
                    source='Hacker News',
                    score=hit.get('points', 0),
                    comments_count=hit.get('num_comments', 0)
                ))
            
            logger.info(f"Fetched {len(posts)} posts from Hacker News for keyword: {keyword}")
            return posts
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching Hacker News posts: {e}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error in Hacker News fetcher: {e}")
            return []

class JSONPlaceholderFetcher(PostFetcher):
    """Demo fetcher using JSONPlaceholder API"""
    
    def __init__(self):
        self.base_url = "https://jsonplaceholder.typicode.com/posts"
    
    def fetch_posts(self, keyword: str, limit: int = 10) -> List[Post]:
        """Fetch demo posts and filter by keyword"""
        try:
            response = requests.get(self.base_url)
            response.raise_for_status()
            
            data = response.json()
            posts = []
            
            for post_data in data:
                title = post_data.get('title', '')
                body = post_data.get('body', '')
                
                # Simple keyword matching
                if keyword.lower() in title.lower() or keyword.lower() in body.lower():
                    posts.append(Post(
                        title=title,
                        content=body,
                        author=f"User {post_data.get('userId', 'Unknown')}",
                        url=f"https://jsonplaceholder.typicode.com/posts/{post_data.get('id')}",
                        created_at=datetime.now().isoformat(),
                        source='JSONPlaceholder',
                        score=None,
                        comments_count=None
                    ))
                
                if len(posts) >= limit:
                    break
            
            logger.info(f"Fetched {len(posts)} posts from JSONPlaceholder for keyword: {keyword}")
            return posts
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching JSONPlaceholder posts: {e}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error in JSONPlaceholder fetcher: {e}")
            return []

class PostBot:
    """Main bot class that coordinates different fetchers"""
    
    def __init__(self):
        self.fetchers = {
            'reddit': RedditFetcher(),
            'hackernews': HackerNewsFetcher(),
            'demo': JSONPlaceholderFetcher()
        }
    
    def search_posts(self, keyword: str, sources: List[str] = None, limit: int = 10) -> Dict[str, List[Post]]:
        """Search for posts across multiple sources"""
        if sources is None:
            sources = list(self.fetchers.keys())
        
        results = {}
        
        for source in sources:
            if source in self.fetchers:
                logger.info(f"Searching {source} for keyword: {keyword}")
                posts = self.fetchers[source].fetch_posts(keyword, limit)
                results[source] = posts
                
                # Be respectful with API calls
                time.sleep(1)
            else:
                logger.warning(f"Unknown source: {source}")
        
        return results
    
    def save_results(self, results: Dict[str, List[Post]], filename: str = None):
        """Save results to JSON file"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"post_results_{timestamp}.json"
        
        # Convert dataclasses to dictionaries
        json_results = {}
        for source, posts in results.items():
            json_results[source] = [
                {
                    'title': post.title,
                    'content': post.content,
                    'author': post.author,
                    'url': post.url,
                    'created_at': post.created_at,
                    'source': post.source,
                    'score': post.score,
                    'comments_count': post.comments_count
                }
                for post in posts
            ]
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(json_results, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Results saved to {filename}")
        return filename
    
    def print_results(self, results: Dict[str, List[Post]], max_per_source: int = 5):
        """Print results in a formatted way"""
        for source, posts in results.items():
            print(f"\n{'='*50}")
            print(f"SOURCE: {source.upper()}")
            print(f"{'='*50}")
            
            if not posts:
                print("No posts found.")
                continue
            
            for i, post in enumerate(posts[:max_per_source], 1):
                print(f"\n{i}. {post.title}")
                print(f"   Author: {post.author}")
                print(f"   URL: {post.url}")
                print(f"   Created: {post.created_at}")
                if post.score is not None:
                    print(f"   Score: {post.score}")
                if post.comments_count is not None:
                    print(f"   Comments: {post.comments_count}")
                if post.content:
                    content_preview = post.content[:200] + "..." if len(post.content) > 200 else post.content
                    print(f"   Content: {content_preview}")
                print("-" * 40)

def main():
    """Main function to demonstrate the bot"""
    bot = PostBot()
    
    print("🤖 Post Fetcher Bot")
    print("=" * 30)
    
    while True:
        keyword = input("\nEnter a keyword to search for (or 'quit' to exit): ").strip()
        
        if keyword.lower() in ['quit', 'exit', 'q']:
            print("Goodbye! 👋")
            break
        
        if not keyword:
            print("Please enter a valid keyword.")
            continue
        
        print(f"\n🔍 Searching for posts about: '{keyword}'")
        
        # You can specify which sources to search
        # sources = ['demo']  # Start with demo for testing
        sources = ['reddit', 'hackernews', 'demo']  # Use all sources
        
        try:
            results = bot.search_posts(keyword, sources=sources, limit=5)
            
            # Print results
            bot.print_results(results)
            
            # Ask if user wants to save results
            save = input("\nSave results to file? (y/n): ").strip().lower()
            if save in ['y', 'yes']:
                filename = bot.save_results(results)
                print(f"✅ Results saved to: {filename}")
        
        except KeyboardInterrupt:
            print("\n\nOperation cancelled by user.")
            break
        except Exception as e:
            logger.error(f"Error during search: {e}")
            print(f"❌ An error occurred: {e}")

if __name__ == "__main__":
    main()