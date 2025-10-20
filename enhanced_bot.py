"""
Enhanced Post Bot with Configuration Support and Web Interface
"""

import json
import os
from post_bot import PostBot, Post
from typing import Dict, List
import argparse
from flask import Flask, render_template, request, jsonify

class EnhancedPostBot(PostBot):
    """Enhanced version of PostBot with configuration support"""
    
    def __init__(self, config_file: str = "config.json"):
        super().__init__()
        self.config = self.load_config(config_file)
    
    def load_config(self, config_file: str) -> dict:
        """Load configuration from file"""
        try:
            if os.path.exists(config_file):
                with open(config_file, 'r') as f:
                    return json.load(f)
            else:
                return {}
        except Exception as e:
            print(f"Error loading config: {e}")
            return {}
    
    def search_posts_with_config(self, keyword: str, **kwargs) -> Dict[str, List[Post]]:
        """Search posts using configuration defaults"""
        sources = kwargs.get('sources', self.config.get('default_sources', ['demo']))
        limit = kwargs.get('limit', self.config.get('default_limit', 10))
        
        return self.search_posts(keyword, sources, limit)

# Flask Web Interface
app = Flask(__name__)
bot = EnhancedPostBot()

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/api/search', methods=['POST'])
def api_search():
    """API endpoint for searching posts"""
    data = request.get_json()
    keyword = data.get('keyword', '')
    sources = data.get('sources', ['demo'])
    limit = data.get('limit', 10)
    
    if not keyword:
        return jsonify({'error': 'Keyword is required'}), 400
    
    try:
        results = bot.search_posts(keyword, sources, limit)
        
        # Convert to JSON-serializable format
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
        
        return jsonify({
            'success': True,
            'keyword': keyword,
            'results': json_results
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def create_templates():
    """Create HTML template for web interface"""
    os.makedirs('templates', exist_ok=True)
    
    html_template = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Post Fetcher Bot</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        h1 {
            color: #333;
            text-align: center;
            margin-bottom: 30px;
        }
        .search-form {
            display: flex;
            gap: 10px;
            margin-bottom: 30px;
        }
        input[type="text"] {
            flex: 1;
            padding: 12px;
            border: 2px solid #ddd;
            border-radius: 5px;
            font-size: 16px;
        }
        button {
            padding: 12px 24px;
            background-color: #007bff;
            color: white;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
        }
        button:hover {
            background-color: #0056b3;
        }
        .sources {
            margin-bottom: 20px;
        }
        .source-checkbox {
            margin-right: 15px;
        }
        .results {
            margin-top: 30px;
        }
        .source-section {
            margin-bottom: 30px;
            border: 1px solid #ddd;
            border-radius: 5px;
            padding: 20px;
        }
        .source-title {
            font-size: 18px;
            font-weight: bold;
            color: #007bff;
            margin-bottom: 15px;
            text-transform: uppercase;
        }
        .post {
            border-bottom: 1px solid #eee;
            padding: 15px 0;
        }
        .post:last-child {
            border-bottom: none;
        }
        .post-title {
            font-weight: bold;
            color: #333;
            margin-bottom: 5px;
        }
        .post-meta {
            color: #666;
            font-size: 14px;
            margin-bottom: 10px;
        }
        .post-content {
            color: #555;
            line-height: 1.5;
        }
        .loading {
            text-align: center;
            color: #666;
            font-style: italic;
        }
        .error {
            color: #dc3545;
            background-color: #f8d7da;
            padding: 10px;
            border-radius: 5px;
            margin-top: 20px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🤖 Post Fetcher Bot</h1>
        
        <div class="search-form">
            <input type="text" id="keyword" placeholder="Enter keyword to search for posts..." />
            <button onclick="searchPosts()">Search</button>
        </div>
        
        <div class="sources">
            <label>Sources:</label>
            <label class="source-checkbox">
                <input type="checkbox" value="reddit" checked> Reddit
            </label>
            <label class="source-checkbox">
                <input type="checkbox" value="hackernews" checked> Hacker News
            </label>
            <label class="source-checkbox">
                <input type="checkbox" value="demo" checked> Demo (JSONPlaceholder)
            </label>
        </div>
        
        <div id="results" class="results"></div>
    </div>

    <script>
        async function searchPosts() {
            const keyword = document.getElementById('keyword').value.trim();
            if (!keyword) {
                alert('Please enter a keyword');
                return;
            }
            
            const checkedSources = Array.from(document.querySelectorAll('.source-checkbox input:checked'))
                .map(cb => cb.value);
            
            if (checkedSources.length === 0) {
                alert('Please select at least one source');
                return;
            }
            
            const resultsDiv = document.getElementById('results');
            resultsDiv.innerHTML = '<div class="loading">🔍 Searching for posts...</div>';
            
            try {
                const response = await fetch('/api/search', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        keyword: keyword,
                        sources: checkedSources,
                        limit: 10
                    })
                });
                
                const data = await response.json();
                
                if (data.success) {
                    displayResults(data.results);
                } else {
                    resultsDiv.innerHTML = `<div class="error">Error: ${data.error}</div>`;
                }
            } catch (error) {
                resultsDiv.innerHTML = `<div class="error">Network error: ${error.message}</div>`;
            }
        }
        
        function displayResults(results) {
            const resultsDiv = document.getElementById('results');
            let html = '';
            
            for (const [source, posts] of Object.entries(results)) {
                html += `<div class="source-section">`;
                html += `<div class="source-title">${source}</div>`;
                
                if (posts.length === 0) {
                    html += '<div>No posts found.</div>';
                } else {
                    posts.forEach(post => {
                        html += `<div class="post">`;
                        html += `<div class="post-title">${escapeHtml(post.title)}</div>`;
                        html += `<div class="post-meta">`;
                        html += `Author: ${escapeHtml(post.author)} | `;
                        html += `Created: ${post.created_at}`;
                        if (post.score !== null) {
                            html += ` | Score: ${post.score}`;
                        }
                        if (post.comments_count !== null) {
                            html += ` | Comments: ${post.comments_count}`;
                        }
                        html += `</div>`;
                        if (post.content) {
                            const content = post.content.length > 200 ? 
                                post.content.substring(0, 200) + '...' : post.content;
                            html += `<div class="post-content">${escapeHtml(content)}</div>`;
                        }
                        html += `<div class="post-meta"><a href="${post.url}" target="_blank">View Post</a></div>`;
                        html += `</div>`;
                    });
                }
                
                html += `</div>`;
            }
            
            resultsDiv.innerHTML = html;
        }
        
        function escapeHtml(text) {
            const div = document.createElement('div');
            div.textContent = text;
            return div.innerHTML;
        }
        
        // Allow Enter key to trigger search
        document.getElementById('keyword').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                searchPosts();
            }
        });
    </script>
</body>
</html>'''
    
    with open('templates/index.html', 'w', encoding='utf-8') as f:
        f.write(html_template)

def main():
    """Main function with command line interface"""
    parser = argparse.ArgumentParser(description='Post Fetcher Bot')
    parser.add_argument('--web', action='store_true', help='Start web interface')
    parser.add_argument('--keyword', type=str, help='Keyword to search for')
    parser.add_argument('--sources', nargs='+', default=['demo'], help='Sources to search')
    parser.add_argument('--limit', type=int, default=10, help='Number of posts per source')
    
    args = parser.parse_args()
    
    if args.web:
        print("🌐 Starting web interface...")
        create_templates()
        print("Visit http://localhost:5000 to use the bot")
        app.run(debug=True, host='0.0.0.0', port=5000)
    elif args.keyword:
        bot = EnhancedPostBot()
        print(f"🔍 Searching for: {args.keyword}")
        results = bot.search_posts(args.keyword, args.sources, args.limit)
        bot.print_results(results)
        
        save = input("\nSave results to file? (y/n): ").strip().lower()
        if save in ['y', 'yes']:
            filename = bot.save_results(results)
            print(f"✅ Results saved to: {filename}")
    else:
        # Interactive mode
        from post_bot import main as interactive_main
        interactive_main()

if __name__ == "__main__":
    main()