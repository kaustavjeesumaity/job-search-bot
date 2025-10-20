"""
Job Search Web Application
Flask web interface optimized for job searching with advanced filtering
"""

from flask import Flask, render_template, request, jsonify, send_file
import json
import os
from datetime import datetime
from job_search_bot import JobSearchBot, JobPost
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
bot = JobSearchBot()

@app.route('/')
def index():
    """Main job search page"""
    return render_template('job_search.html')

@app.route('/api/search', methods=['POST'])
def api_search():
    """API endpoint for job searching"""
    try:
        data = request.get_json()
        
        # Required parameters
        query = data.get('query', '').strip()
        if not query:
            return jsonify({'error': 'Search query is required'}), 400
        
        # Optional parameters
        location = data.get('location', '').strip()
        job_type = data.get('job_type', '').strip()
        sources = data.get('sources', ['linkedin', 'reddit', 'twitter'])
        limit = min(data.get('limit', 10), 20)  # Cap at 20 per source
        
        # Advanced filters
        experience_level = data.get('experience_level', '')
        remote_only = data.get('remote_only', False)
        min_salary = data.get('min_salary', 0)
        required_tags = data.get('tags', [])
        
        logger.info(f"Job search: {query} | Location: {location} | Type: {job_type}")
        
        # Search for jobs
        results = bot.search_jobs(query, location, job_type, sources, limit)
        
        # Apply additional filters
        if 'aggregated' in results:
            filters = {
                'experience_level': experience_level,
                'remote_only': remote_only,
                'min_salary': min_salary,
                'tags': required_tags
            }
            results['aggregated'] = bot.filter_jobs(results['aggregated'], **filters)
            results['ranked'] = bot.rank_jobs(results['aggregated'], query)
        
        # Convert to JSON-serializable format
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
                    'post_id': job.post_id,
                    'contact_info': job.contact_info,
                    'application_deadline': job.application_deadline
                }
                for job in jobs
            ]
        
        return jsonify({
            'success': True,
            'query': query,
            'location': location,
            'results': json_results,
            'total_jobs': sum(len(jobs) for jobs in results.values()),
            'search_timestamp': datetime.now().isoformat()
        })
    
    except Exception as e:
        logger.error(f"Search error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/save-search', methods=['POST'])
def api_save_search():
    """Save search results to file"""
    try:
        data = request.get_json()
        results = data.get('results', {})
        
        # Convert back to JobPost objects for saving
        job_results = {}
        for source, jobs_data in results.items():
            job_results[source] = []
            for job_data in jobs_data:
                # Create a simplified JobPost for saving
                job = JobPost(
                    title=job_data['title'],
                    company=job_data['company'],
                    location=job_data['location'],
                    job_type=job_data['job_type'],
                    description=job_data['description'],
                    requirements=job_data['requirements'],
                    salary_range=job_data.get('salary_range'),
                    experience_level=job_data.get('experience_level'),
                    remote_friendly=job_data.get('remote_friendly', False),
                    url=job_data['url'],
                    posted_date=job_data['posted_date'],
                    source=job_data['source'],
                    author=job_data.get('author', ''),
                    engagement_score=job_data.get('engagement_score'),
                    post_id=job_data.get('post_id', '')
                )
                job.tags = set(job_data.get('tags', []))
                job_results[source].append(job)
        
        filename = bot.save_jobs(job_results)
        
        return jsonify({
            'success': True,
            'filename': filename,
            'message': f'Search results saved to {filename}'
        })
    
    except Exception as e:
        logger.error(f"Save error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/job-alerts', methods=['POST'])
def api_create_alert():
    """Create a job alert for future notifications"""
    try:
        data = request.get_json()
        
        alert = {
            'id': datetime.now().strftime('%Y%m%d_%H%M%S'),
            'query': data.get('query'),
            'location': data.get('location'),
            'job_type': data.get('job_type'),
            'experience_level': data.get('experience_level'),
            'remote_only': data.get('remote_only', False),
            'min_salary': data.get('min_salary', 0),
            'email': data.get('email'),
            'frequency': data.get('frequency', 'daily'),
            'created_at': datetime.now().isoformat(),
            'active': True
        }
        
        # Save alert to file (in a real app, use a database)
        alerts_file = 'job_alerts.json'
        alerts = []
        if os.path.exists(alerts_file):
            with open(alerts_file, 'r') as f:
                alerts = json.load(f)
        
        alerts.append(alert)
        
        with open(alerts_file, 'w') as f:
            json.dump(alerts, f, indent=2)
        
        return jsonify({
            'success': True,
            'alert_id': alert['id'],
            'message': 'Job alert created successfully'
        })
    
    except Exception as e:
        logger.error(f"Alert creation error: {e}")
        return jsonify({'error': str(e)}), 500

def create_job_search_template():
    """Create the HTML template for job search interface"""
    os.makedirs('templates', exist_ok=True)
    
    html_template = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>💼 Job Search Bot</title>
    <style>
        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 15px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
            overflow: hidden;
        }
        
        .header {
            background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }
        
        .header h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
        }
        
        .header p {
            font-size: 1.2em;
            opacity: 0.9;
        }
        
        .search-section {
            padding: 40px;
            border-bottom: 1px solid #eee;
        }
        
        .search-form {
            display: grid;
            gap: 20px;
            margin-bottom: 30px;
        }
        
        .form-row {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 15px;
        }
        
        .form-group {
            display: flex;
            flex-direction: column;
        }
        
        .form-group label {
            font-weight: 600;
            margin-bottom: 8px;
            color: #333;
        }
        
        .form-group input, .form-group select {
            padding: 12px;
            border: 2px solid #ddd;
            border-radius: 8px;
            font-size: 16px;
            transition: border-color 0.3s ease;
        }
        
        .form-group input:focus, .form-group select:focus {
            outline: none;
            border-color: #667eea;
        }
        
        .advanced-filters {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 10px;
            margin-top: 20px;
        }
        
        .advanced-filters h3 {
            margin-bottom: 15px;
            color: #333;
        }
        
        .checkbox-group {
            display: flex;
            flex-wrap: wrap;
            gap: 15px;
            margin-bottom: 15px;
        }
        
        .checkbox-item {
            display: flex;
            align-items: center;
            gap: 8px;
        }
        
        .search-button {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 15px 40px;
            font-size: 18px;
            font-weight: 600;
            border-radius: 50px;
            cursor: pointer;
            transition: transform 0.2s ease;
            justify-self: center;
            margin-top: 20px;
        }
        
        .search-button:hover {
            transform: translateY(-2px);
        }
        
        .search-button:disabled {
            opacity: 0.6;
            cursor: not-allowed;
            transform: none;
        }
        
        .results-section {
            padding: 40px;
        }
        
        .results-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 30px;
        }
        
        .results-stats {
            color: #666;
            font-size: 14px;
        }
        
        .save-results-btn {
            background: #28a745;
            color: white;
            border: none;
            padding: 10px 20px;
            border-radius: 5px;
            cursor: pointer;
        }
        
        .job-card {
            background: white;
            border: 1px solid #e0e0e0;
            border-radius: 10px;
            padding: 25px;
            margin-bottom: 20px;
            transition: box-shadow 0.3s ease;
        }
        
        .job-card:hover {
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        }
        
        .job-header {
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            margin-bottom: 15px;
        }
        
        .job-title {
            font-size: 1.4em;
            font-weight: 600;
            color: #2c3e50;
            margin-bottom: 5px;
        }
        
        .job-company {
            font-size: 1.1em;
            color: #667eea;
            font-weight: 500;
        }
        
        .job-meta {
            display: flex;
            flex-wrap: wrap;
            gap: 15px;
            margin-bottom: 15px;
        }
        
        .meta-item {
            display: flex;
            align-items: center;
            gap: 5px;
            color: #666;
            font-size: 14px;
        }
        
        .job-tags {
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            margin-bottom: 15px;
        }
        
        .tag {
            background: #e3f2fd;
            color: #1976d2;
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: 500;
        }
        
        .job-description {
            color: #555;
            line-height: 1.6;
            margin-bottom: 15px;
        }
        
        .job-actions {
            display: flex;
            gap: 10px;
        }
        
        .btn {
            padding: 8px 16px;
            border-radius: 5px;
            text-decoration: none;
            font-weight: 500;
            transition: transform 0.2s ease;
        }
        
        .btn:hover {
            transform: translateY(-1px);
        }
        
        .btn-primary {
            background: #667eea;
            color: white;
        }
        
        .btn-secondary {
            background: #f8f9fa;
            color: #333;
            border: 1px solid #ddd;
        }
        
        .loading {
            text-align: center;
            padding: 40px;
            color: #666;
        }
        
        .error {
            background: #f8d7da;
            color: #721c24;
            padding: 15px;
            border-radius: 5px;
            margin: 20px 0;
        }
        
        .success {
            background: #d4edda;
            color: #155724;
            padding: 15px;
            border-radius: 5px;
            margin: 20px 0;
        }
        
        .source-section {
            margin-bottom: 40px;
        }
        
        .source-title {
            font-size: 1.5em;
            font-weight: 600;
            color: #2c3e50;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 2px solid #667eea;
        }
        
        @media (max-width: 768px) {
            .form-row {
                grid-template-columns: 1fr;
            }
            
            .job-header {
                flex-direction: column;
                align-items: flex-start;
            }
            
            .job-meta {
                flex-direction: column;
                gap: 8px;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>💼 Job Search Bot</h1>
            <p>Find your next opportunity across LinkedIn, Reddit, and social media</p>
        </div>
        
        <div class="search-section">
            <div class="search-form">
                <div class="form-row">
                    <div class="form-group">
                        <label for="query">Job Title / Skills *</label>
                        <input type="text" id="query" placeholder="e.g., Software Engineer, Python Developer, Data Scientist" required>
                    </div>
                    <div class="form-group">
                        <label for="location">Location</label>
                        <input type="text" id="location" placeholder="e.g., San Francisco, Remote, New York">
                    </div>
                </div>
                
                <div class="form-row">
                    <div class="form-group">
                        <label for="job_type">Job Type</label>
                        <select id="job_type">
                            <option value="">Any</option>
                            <option value="full-time">Full-time</option>
                            <option value="part-time">Part-time</option>
                            <option value="contract">Contract</option>
                            <option value="internship">Internship</option>
                        </select>
                    </div>
                    <div class="form-group">
                        <label for="experience_level">Experience Level</label>
                        <select id="experience_level">
                            <option value="">Any</option>
                            <option value="entry">Entry Level</option>
                            <option value="mid">Mid Level</option>
                            <option value="senior">Senior Level</option>
                            <option value="executive">Executive</option>
                        </select>
                    </div>
                </div>
                
                <div class="advanced-filters">
                    <h3>🔧 Advanced Filters</h3>
                    
                    <div class="form-row">
                        <div class="form-group">
                            <label>Data Sources</label>
                            <div class="checkbox-group">
                                <div class="checkbox-item">
                                    <input type="checkbox" id="source_linkedin" value="linkedin" checked>
                                    <label for="source_linkedin">LinkedIn</label>
                                </div>
                                <div class="checkbox-item">
                                    <input type="checkbox" id="source_reddit" value="reddit" checked>
                                    <label for="source_reddit">Reddit</label>
                                </div>
                                <div class="checkbox-item">
                                    <input type="checkbox" id="source_twitter" value="twitter" checked>
                                    <label for="source_twitter">Twitter</label>
                                </div>
                            </div>
                        </div>
                    </div>
                    
                    <div class="form-row">
                        <div class="form-group">
                            <div class="checkbox-item">
                                <input type="checkbox" id="remote_only">
                                <label for="remote_only">Remote work only</label>
                            </div>
                        </div>
                        <div class="form-group">
                            <label for="min_salary">Minimum Salary (USD)</label>
                            <input type="number" id="min_salary" placeholder="e.g., 80000">
                        </div>
                    </div>
                </div>
                
                <button class="search-button" onclick="searchJobs()">🔍 Search Jobs</button>
            </div>
        </div>
        
        <div id="results" class="results-section" style="display: none;">
            <div class="results-header">
                <div>
                    <h2>Search Results</h2>
                    <div class="results-stats" id="results-stats"></div>
                </div>
                <button class="save-results-btn" onclick="saveResults()" id="save-btn" style="display: none;">💾 Save Results</button>
            </div>
            <div id="results-content"></div>
        </div>
    </div>

    <script>
        let currentResults = null;
        
        async function searchJobs() {
            const query = document.getElementById('query').value.trim();
            if (!query) {
                alert('Please enter a job title or skills');
                return;
            }
            
            const searchData = {
                query: query,
                location: document.getElementById('location').value.trim(),
                job_type: document.getElementById('job_type').value,
                experience_level: document.getElementById('experience_level').value,
                remote_only: document.getElementById('remote_only').checked,
                min_salary: parseInt(document.getElementById('min_salary').value) || 0,
                sources: getSelectedSources(),
                limit: 10
            };
            
            const searchButton = document.querySelector('.search-button');
            const resultsDiv = document.getElementById('results');
            const resultsContent = document.getElementById('results-content');
            
            // Show loading state
            searchButton.disabled = true;
            searchButton.textContent = '🔍 Searching...';
            resultsDiv.style.display = 'block';
            resultsContent.innerHTML = '<div class="loading">🔍 Searching for job opportunities...</div>';
            
            try {
                const response = await fetch('/api/search', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify(searchData)
                });
                
                const data = await response.json();
                
                if (data.success) {
                    currentResults = data.results;
                    displayResults(data);
                    document.getElementById('save-btn').style.display = 'block';
                } else {
                    resultsContent.innerHTML = `<div class="error">Error: ${data.error}</div>`;
                }
            } catch (error) {
                resultsContent.innerHTML = `<div class="error">Network error: ${error.message}</div>`;
            } finally {
                searchButton.disabled = false;
                searchButton.textContent = '🔍 Search Jobs';
            }
        }
        
        function getSelectedSources() {
            const sources = [];
            if (document.getElementById('source_linkedin').checked) sources.push('linkedin');
            if (document.getElementById('source_reddit').checked) sources.push('reddit');
            if (document.getElementById('source_twitter').checked) sources.push('twitter');
            return sources;
        }
        
        function displayResults(data) {
            const resultsContent = document.getElementById('results-content');
            const resultsStats = document.getElementById('results-stats');
            
            resultsStats.textContent = `Found ${data.total_jobs} jobs • Searched at ${new Date(data.search_timestamp).toLocaleString()}`;
            
            let html = '';
            
            // Show ranked results first if available
            if (data.results.ranked && data.results.ranked.length > 0) {
                html += `<div class="source-section">`;
                html += `<div class="source-title">🏆 Top Ranked Jobs</div>`;
                html += generateJobCards(data.results.ranked.slice(0, 10));
                html += `</div>`;
            }
            
            // Show results by source
            for (const [source, jobs] of Object.entries(data.results)) {
                if (source === 'ranked' || source === 'aggregated') continue;
                
                html += `<div class="source-section">`;
                html += `<div class="source-title">${getSourceIcon(source)} ${source.charAt(0).toUpperCase() + source.slice(1)}</div>`;
                
                if (jobs.length === 0) {
                    html += '<div>No jobs found from this source.</div>';
                } else {
                    html += generateJobCards(jobs);
                }
                
                html += `</div>`;
            }
            
            resultsContent.innerHTML = html;
        }
        
        function generateJobCards(jobs) {
            return jobs.map(job => `
                <div class="job-card">
                    <div class="job-header">
                        <div>
                            <div class="job-title">${escapeHtml(job.title)}</div>
                            <div class="job-company">${escapeHtml(job.company)}</div>
                        </div>
                    </div>
                    
                    <div class="job-meta">
                        <div class="meta-item">📍 ${escapeHtml(job.location)}</div>
                        <div class="meta-item">⏰ ${job.job_type}</div>
                        ${job.salary_range ? `<div class="meta-item">💰 ${job.salary_range}</div>` : ''}
                        ${job.experience_level ? `<div class="meta-item">📊 ${job.experience_level} level</div>` : ''}
                        ${job.remote_friendly ? '<div class="meta-item">🌐 Remote friendly</div>' : ''}
                        <div class="meta-item">📅 ${new Date(job.posted_date).toLocaleDateString()}</div>
                    </div>
                    
                    ${job.tags.length > 0 ? `
                        <div class="job-tags">
                            ${job.tags.slice(0, 8).map(tag => `<span class="tag">${escapeHtml(tag)}</span>`).join('')}
                        </div>
                    ` : ''}
                    
                    <div class="job-description">
                        ${escapeHtml(job.description.length > 300 ? job.description.substring(0, 300) + '...' : job.description)}
                    </div>
                    
                    <div class="job-actions">
                        <a href="${job.url}" target="_blank" class="btn btn-primary">View Job</a>
                        <button class="btn btn-secondary" onclick="shareJob('${job.title}', '${job.url}')">Share</button>
                    </div>
                </div>
            `).join('');
        }
        
        function getSourceIcon(source) {
            const icons = {
                'linkedin': '💼',
                'reddit': '🔗',
                'twitter': '🐦'
            };
            return icons[source] || '📄';
        }
        
        function escapeHtml(text) {
            const div = document.createElement('div');
            div.textContent = text;
            return div.innerHTML;
        }
        
        function shareJob(title, url) {
            if (navigator.share) {
                navigator.share({
                    title: title,
                    url: url
                });
            } else {
                navigator.clipboard.writeText(url);
                alert('Job URL copied to clipboard!');
            }
        }
        
        async function saveResults() {
            if (!currentResults) return;
            
            try {
                const response = await fetch('/api/save-search', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ results: currentResults })
                });
                
                const data = await response.json();
                
                if (data.success) {
                    document.getElementById('results-content').insertAdjacentHTML('afterbegin', 
                        `<div class="success">✅ ${data.message}</div>`
                    );
                } else {
                    document.getElementById('results-content').insertAdjacentHTML('afterbegin', 
                        `<div class="error">❌ Error saving results: ${data.error}</div>`
                    );
                }
            } catch (error) {
                document.getElementById('results-content').insertAdjacentHTML('afterbegin', 
                    `<div class="error">❌ Network error: ${error.message}</div>`
                );
            }
        }
        
        // Allow Enter key to trigger search
        document.getElementById('query').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                searchJobs();
            }
        });
        
        // Auto-focus on search input
        document.getElementById('query').focus();
    </script>
</body>
</html>'''
    
    with open('templates/job_search.html', 'w', encoding='utf-8') as f:
        f.write(html_template)

def main():
    """Run the job search web application"""
    print("🚀 Starting Job Search Web Application...")
    create_job_search_template()
    print("🌐 Visit http://localhost:5000 to start searching for jobs")
    print("📱 The interface is mobile-friendly and optimized for job searching")
    
    app.run(debug=True, host='0.0.0.0', port=5000)

if __name__ == "__main__":
    main()