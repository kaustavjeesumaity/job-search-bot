# 💼 Job Search Bot - LinkedIn & Social Media Job Scraper

A powerful Python bot specifically designed for job hunting that scrapes job postings from LinkedIn, Reddit job communities, Twitter, and other social media platforms based on your search criteria.

## 🚀 Key Features

### 🎯 **Job-Specific Search**
- **LinkedIn Jobs**: Professional job postings with company details, salaries, and requirements
- **Reddit Job Communities**: Real discussions from r/jobs, r/cscareerquestions, r/remotework, etc.
- **Twitter/X**: Job postings with hashtags like #hiring, #remotejobs, #techjobs
- **Smart Filtering**: By location, salary, experience level, remote work, and job type

### 📊 **Enhanced Job Data**
Each job posting includes:
- **Company & Title**: Full company name and detailed job title
- **Location & Remote**: Specific location or remote work options
- **Salary Range**: Extracted salary information when available
- **Experience Level**: Entry, mid, senior, or executive level
- **Job Type**: Full-time, part-time, contract, or internship
- **Skills Tags**: Automatically extracted technology and skill requirements
- **Requirements**: Detailed job requirements and qualifications
- **Engagement**: Social media engagement scores for relevance

### 🔍 **Advanced Search & Filtering**
- **Keyword Search**: Job titles, technologies, skills, company names
- **Location Filtering**: Specific cities, states, or remote work
- **Salary Range**: Minimum salary requirements
- **Experience Level**: Filter by career stage
- **Remote Work**: Find remote-friendly positions
- **Job Type**: Full-time, contract, internship options
- **Technology Tags**: Filter by required skills and technologies

### 🌐 **Multiple Interfaces**
- **Interactive CLI**: Command-line interface for quick searches
- **Web Interface**: Beautiful browser-based job search portal
- **Python API**: Integrate into your own applications
- **Export Options**: Save results to JSON files

## 📁 Files Overview

### Core Job Search Files
- **`job_search_bot.py`** - Main job search engine with all fetchers
- **`linkedin_scraper.py`** - Advanced LinkedIn scraping with BeautifulSoup
- **`job_search_web.py`** - Professional web interface for job searching

### Supporting Files
- **`post_bot.py`** - Original general post fetcher (still functional)
- **`enhanced_bot.py`** - Enhanced general bot with web interface
- **`examples.py`** - Usage examples and demonstrations
- **`requirements.txt`** - All Python dependencies

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Interactive Job Search
```bash
python job_search_bot.py
```

### 3. Web Interface (Recommended)
```bash
python job_search_web.py
```
Then visit http://localhost:5000

### 4. Command Line Search
```bash
python -c "from job_search_bot import JobSearchBot; bot = JobSearchBot(); results = bot.search_jobs('python developer', 'remote'); bot.print_jobs(results)"
```

## 🎯 Usage Examples

### Example 1: Basic Job Search
```python
from job_search_bot import JobSearchBot

bot = JobSearchBot()
results = bot.search_jobs("data scientist", "San Francisco", "full-time")
bot.print_jobs(results)
```

### Example 2: Advanced Filtering
```python
# Search with filters
results = bot.search_jobs("software engineer", "remote")

# Apply advanced filters
filtered_jobs = bot.filter_jobs(results['aggregated'], 
    experience_level='senior',
    remote_only=True,
    min_salary=120000,
    tags=['python', 'machine learning']
)

# Rank by relevance
ranked_jobs = bot.rank_jobs(filtered_jobs, "machine learning engineer")
```

### Example 3: Save Job Search Results
```python
bot = JobSearchBot()
results = bot.search_jobs("product manager", "New York")

# Save to file
filename = bot.save_jobs(results)
print(f"Jobs saved to {filename}")
```

### Example 4: Monitor Specific Companies
```python
# Search for jobs at specific companies
results = bot.search_jobs("engineer Google Microsoft Amazon", limit=20)

# Filter by engagement and recency
high_quality = bot.rank_jobs(results['aggregated'], "software engineer")
for job in high_quality[:5]:
    print(f"{job.title} at {job.company} - {job.salary_range}")
```

## 🔧 Data Sources

### LinkedIn (Primary Source)
- **Method**: Web scraping with BeautifulSoup + Selenium fallback
- **Data**: Job titles, companies, locations, salaries, requirements
- **Features**: Real-time job postings, detailed company information
- **Limitations**: Rate-limited, may require CAPTCHA solving

### Reddit Job Communities
- **Subreddits**: r/jobs, r/forhire, r/remotework, r/cscareerquestions, etc.
- **Data**: Job postings, salary discussions, company reviews
- **Features**: Real user experiences, salary negotiations, career advice
- **Benefits**: Authentic community discussions, insider information

### Twitter/X Job Posts
- **Hashtags**: #hiring, #remotejobs, #techjobs, #jobsearch
- **Data**: Company announcements, recruiter posts, job alerts
- **Features**: Real-time job announcements, direct recruiter contact
- **Benefits**: Immediate job alerts, networking opportunities

## 🌐 Web Interface Features

### Professional Job Search Portal
- **Modern Design**: Clean, responsive interface optimized for job searching
- **Advanced Filters**: All search options in an intuitive layout
- **Real-time Search**: Instant results from multiple sources
- **Mobile Friendly**: Works perfectly on phones and tablets
- **Export Options**: Save searches and create job alerts

### Search Capabilities
- **Multi-source Search**: LinkedIn, Reddit, Twitter simultaneously
- **Smart Filtering**: Experience level, salary, location, remote work
- **Result Ranking**: Jobs ranked by relevance and quality
- **Save & Share**: Export results and share job postings

## 📊 Job Data Structure

```python
@dataclass
class JobPost:
    title: str                    # "Senior Software Engineer"
    company: str                  # "Google"
    location: str                 # "Mountain View, CA" or "Remote"
    job_type: str                 # "full-time", "contract", etc.
    description: str              # Full job description
    requirements: str             # Required skills and experience
    salary_range: str             # "$120,000 - $160,000"
    experience_level: str         # "senior", "mid", "entry"
    remote_friendly: bool         # True/False
    url: str                      # Direct link to job posting
    posted_date: str              # ISO format date
    source: str                   # "LinkedIn", "Reddit", etc.
    tags: Set[str]               # ["python", "machine learning"]
    author: str                   # Recruiter or poster name
    engagement_score: int         # Social media engagement
```

## 🔍 Search Strategies

### For Software Engineers
```python
# Target specific technologies
results = bot.search_jobs("python developer machine learning", "remote")

# Focus on senior roles
senior_jobs = bot.filter_jobs(results['aggregated'], 
    experience_level='senior', 
    min_salary=130000
)
```

### For Recent Graduates
```python
# Entry-level positions
results = bot.search_jobs("junior developer entry level", "any")
entry_jobs = bot.filter_jobs(results['aggregated'], 
    experience_level='entry'
)
```

### For Remote Workers
```python
# Remote-only search
results = bot.search_jobs("data scientist", "remote")
remote_jobs = bot.filter_jobs(results['aggregated'], 
    remote_only=True
)
```

## ⚡ Performance & Rate Limiting

### Respectful Scraping
- **Rate Limiting**: 2-3 second delays between requests
- **User Agents**: Proper browser headers
- **Robots.txt**: Respect for website policies
- **Error Handling**: Graceful fallbacks when blocked

### Optimization Tips
- **Cache Results**: Save frequent searches to avoid re-scraping
- **Targeted Searches**: Use specific keywords to reduce API calls
- **Batch Processing**: Search multiple terms in single sessions
- **Source Selection**: Choose relevant sources for your industry

## 🛠️ Customization

### Adding New Job Sources
```python
from job_search_bot import JobFetcher, JobPost

class IndeedFetcher(JobFetcher):
    def fetch_jobs(self, query: str, location: str = "", job_type: str = "", limit: int = 10):
        # Your Indeed scraping implementation
        return job_posts

# Add to bot
bot = JobSearchBot()
bot.fetchers['indeed'] = IndeedFetcher()
```

### Custom Filtering
```python
def filter_by_company_size(jobs, min_employees=100):
    """Filter jobs by company size"""
    return [job for job in jobs if company_size(job.company) >= min_employees]

def filter_by_technologies(jobs, required_techs):
    """Filter by required technologies"""
    return [job for job in jobs if any(tech in job.tags for tech in required_techs)]
```

## 🔒 Privacy & Ethics

### Responsible Usage
- **Personal Use**: Designed for individual job searching
- **Rate Limiting**: Respectful of website resources
- **No Automation**: Manual searches only, no spam
- **Public Data**: Only scrapes publicly available information

### Best Practices
- **Don't Overwhelm**: Limit search frequency
- **Respect Terms**: Follow website terms of service
- **Use APIs**: Prefer official APIs when available
- **Be Ethical**: Don't scrape personal information

## 🚀 Future Enhancements

### Planned Features
- [ ] **Indeed Integration**: Official Indeed API support
- [ ] **Glassdoor Integration**: Company reviews and salary data
- [ ] **AngelList**: Startup job opportunities
- [ ] **Email Alerts**: Automated job matching notifications
- [ ] **Resume Matching**: AI-powered job-resume compatibility
- [ ] **Application Tracking**: Track applied positions
- [ ] **Salary Analysis**: Market rate analysis and trends
- [ ] **Company Intelligence**: Detailed company research

### Advanced Features
- [ ] **Machine Learning**: Job recommendation engine
- [ ] **Natural Language**: Chat-based job search
- [ ] **Chrome Extension**: Browser-based job hunting
- [ ] **Mobile App**: Native mobile application
- [ ] **Calendar Integration**: Interview scheduling
- [ ] **Network Analysis**: Connection-based job discovery

## 📱 Mobile Usage

The web interface is fully responsive and optimized for mobile job searching:
- **Touch-Friendly**: Large buttons and easy navigation
- **Fast Loading**: Optimized for mobile networks
- **Offline Capable**: Save results for offline viewing
- **Share Integration**: Native sharing to other apps

## 🎯 Industry-Specific Usage

### Tech Jobs
```python
tech_results = bot.search_jobs("software engineer", sources=['linkedin', 'reddit'])
```

### Data Science
```python
ds_results = bot.search_jobs("data scientist machine learning", "remote")
```

### Product Management
```python
pm_results = bot.search_jobs("product manager", "San Francisco")
```

### Marketing
```python
marketing_results = bot.search_jobs("digital marketing manager", "New York")
```

---

## 🎉 Start Your Job Search Today!

```bash
# Quick start command
python job_search_bot.py
```

**Happy job hunting! 🚀** This bot will help you discover opportunities across LinkedIn, Reddit, and Twitter that you might have missed otherwise. The advanced filtering and ranking system ensures you see the most relevant positions first.

For support or feature requests, modify the code to suit your specific job search needs. The modular design makes it easy to add new sources and customize the search logic.