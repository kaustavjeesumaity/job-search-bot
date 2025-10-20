# Post Fetcher Bot

A Python bot that fetches posts from various sources based on keywords you provide.

## Features

- **Multiple Sources**: Supports Reddit, Hacker News, and demo data
- **Keyword Search**: Find posts containing your specified keywords
- **Web Interface**: Easy-to-use web UI for searching and viewing results
- **Command Line Interface**: Script-based usage for automation
- **Configurable**: Customize sources, limits, and other settings
- **Export Results**: Save search results to JSON files

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Basic Usage (Interactive Mode)

```bash
python post_bot.py
```

This will start an interactive session where you can enter keywords and see results.

### 3. Web Interface

```bash
python enhanced_bot.py --web
```

Then visit http://localhost:5000 in your browser.

### 4. Command Line Usage

```bash
# Search for a specific keyword
python enhanced_bot.py --keyword "python programming" --sources reddit hackernews

# Search demo data only
python enhanced_bot.py --keyword "technology" --sources demo --limit 5
```

## Supported Sources

### Reddit
- Uses Reddit's public API
- Searches across all subreddits
- Returns title, content, author, score, and comment count
- No authentication required

### Hacker News
- Uses Algolia HN Search API
- Searches story titles and content
- Returns title, author, points, and comment count
- No authentication required

### Demo (JSONPlaceholder)
- Uses JSONPlaceholder API for testing
- Filters posts by keyword
- Good for testing the bot functionality

## Configuration

Edit `config.json` to customize:

```json
{
  "default_sources": ["reddit", "hackernews", "demo"],
  "default_limit": 10,
  "api_settings": {
    "reddit": {
      "user_agent": "PostBot/1.0 (by /u/YourUsername)",
      "time_filter": "week",
      "sort": "relevance"
    }
  }
}
```

## Examples

### Example 1: Search for Python Posts
```python
from post_bot import PostBot

bot = PostBot()
results = bot.search_posts("python", sources=["reddit", "hackernews"], limit=5)
bot.print_results(results)
```

### Example 2: Save Results to File
```python
from post_bot import PostBot

bot = PostBot()
results = bot.search_posts("artificial intelligence")
filename = bot.save_results(results)
print(f"Results saved to {filename}")
```

### Example 3: Custom Post Processing
```python
from post_bot import PostBot

bot = PostBot()
results = bot.search_posts("machine learning")

for source, posts in results.items():
    print(f"\n--- {source.upper()} ---")
    for post in posts:
        if post.score and post.score > 100:  # High-scoring posts only
            print(f"⭐ {post.title} (Score: {post.score})")
```

## API Endpoints (Web Mode)

### POST /api/search
Search for posts based on keyword.

**Request:**
```json
{
  "keyword": "python",
  "sources": ["reddit", "hackernews"],
  "limit": 10
}
```

**Response:**
```json
{
  "success": true,
  "keyword": "python",
  "results": {
    "reddit": [...],
    "hackernews": [...]
  }
}
```

## Adding New Sources

To add a new source, create a class that inherits from `PostFetcher`:

```python
from post_bot import PostFetcher, Post

class MyCustomFetcher(PostFetcher):
    def fetch_posts(self, keyword: str, limit: int = 10) -> List[Post]:
        # Your implementation here
        posts = []
        # ... fetch and process posts ...
        return posts

# Add to bot
bot = PostBot()
bot.fetchers['mycustom'] = MyCustomFetcher()
```

## Rate Limiting and Best Practices

- The bot includes 1-second delays between API calls
- Uses appropriate User-Agent headers
- Respects API rate limits
- Handles errors gracefully

## Troubleshooting

### Common Issues

1. **No posts found**: Try different keywords or check if the source is working
2. **API errors**: Check your internet connection and API availability
3. **Import errors**: Make sure all dependencies are installed

### Debug Mode

Set logging level to DEBUG for more information:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Future Enhancements

- [ ] Add Twitter/X API support
- [ ] Implement RSS feed parsing
- [ ] Add sentiment analysis
- [ ] Create post filtering and ranking
- [ ] Add user authentication for private APIs
- [ ] Implement caching for better performance

## License

This project is open source and available under the MIT License.