#!/usr/bin/env python3
"""
Example usage of the Post Fetcher Bot
This script demonstrates various ways to use the bot
"""

from post_bot import PostBot
import json

def example_basic_search():
    """Example 1: Basic keyword search"""
    print("🔍 Example 1: Basic Search")
    print("-" * 40)
    
    bot = PostBot()
    
    # Search for posts about "python programming"
    keyword = "python"
    results = bot.search_posts(keyword, sources=["demo"], limit=3)
    
    print(f"Searching for: '{keyword}'")
    bot.print_results(results, max_per_source=3)
    
    return results

def example_multiple_sources():
    """Example 2: Search across multiple sources"""
    print("\n🌐 Example 2: Multiple Sources")
    print("-" * 40)
    
    bot = PostBot()
    
    keyword = "technology"
    sources = ["reddit", "hackernews", "demo"]
    
    print(f"Searching '{keyword}' across: {sources}")
    results = bot.search_posts(keyword, sources=sources, limit=2)
    
    # Print summary
    for source, posts in results.items():
        print(f"{source}: {len(posts)} posts found")
    
    return results

def example_filter_posts():
    """Example 3: Filter posts by criteria"""
    print("\n⭐ Example 3: Filter High-Quality Posts")
    print("-" * 40)
    
    bot = PostBot()
    
    keyword = "programming"
    results = bot.search_posts(keyword, sources=["reddit", "hackernews"], limit=5)
    
    print("High-scoring posts:")
    for source, posts in results.items():
        high_quality_posts = [post for post in posts if post.score and post.score > 50]
        
        if high_quality_posts:
            print(f"\n{source.upper()}:")
            for post in high_quality_posts:
                print(f"  ⭐ {post.title} (Score: {post.score})")
        else:
            print(f"\n{source.upper()}: No high-scoring posts found")

def example_save_results():
    """Example 4: Save results to file"""
    print("\n💾 Example 4: Save Results")
    print("-" * 40)
    
    bot = PostBot()
    
    keyword = "artificial intelligence"
    results = bot.search_posts(keyword, sources=["demo"], limit=3)
    
    # Save to file
    filename = bot.save_results(results, "ai_posts.json")
    print(f"Results saved to: {filename}")
    
    # Read back and display
    with open(filename, 'r') as f:
        saved_data = json.load(f)
    
    print(f"File contains {sum(len(posts) for posts in saved_data.values())} posts")

def example_custom_analysis():
    """Example 5: Custom post analysis"""
    print("\n📊 Example 5: Custom Analysis")
    print("-" * 40)
    
    bot = PostBot()
    
    keyword = "machine learning"
    results = bot.search_posts(keyword, sources=["demo"], limit=5)
    
    # Analyze results
    total_posts = 0
    total_chars = 0
    authors = set()
    
    for source, posts in results.items():
        for post in posts:
            total_posts += 1
            total_chars += len(post.content) if post.content else 0
            authors.add(post.author)
    
    print(f"Analysis for '{keyword}':")
    print(f"  Total posts: {total_posts}")
    print(f"  Unique authors: {len(authors)}")
    print(f"  Average content length: {total_chars/total_posts if total_posts > 0 else 0:.1f} characters")

def interactive_search():
    """Interactive search function"""
    print("\n🤖 Interactive Search")
    print("-" * 40)
    
    bot = PostBot()
    
    keyword = input("Enter a keyword to search: ").strip()
    if not keyword:
        print("No keyword provided, using 'python' as default")
        keyword = "python"
    
    print(f"Searching for: '{keyword}'")
    results = bot.search_posts(keyword, sources=["demo"], limit=3)
    
    bot.print_results(results)

def main():
    """Run all examples"""
    print("🚀 Post Fetcher Bot Examples")
    print("=" * 50)
    
    try:
        # Run examples
        example_basic_search()
        example_multiple_sources()
        example_filter_posts()
        example_save_results()
        example_custom_analysis()
        
        # Interactive search
        print("\n" + "="*50)
        choice = input("Would you like to try an interactive search? (y/n): ").strip().lower()
        if choice in ['y', 'yes']:
            interactive_search()
        
        print("\n✅ All examples completed successfully!")
        print("Check the generated files and try modifying the examples.")
        
    except KeyboardInterrupt:
        print("\n\n⏹️ Examples interrupted by user")
    except Exception as e:
        print(f"\n❌ Error running examples: {e}")
        print("Make sure you have installed the requirements: pip install -r requirements.txt")

if __name__ == "__main__":
    main()