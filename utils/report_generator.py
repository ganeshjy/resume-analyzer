from jinja2 import Template
from datetime import datetime

class ReportGenerator:
    """Generate downloadable career reports"""
    
    def generate_html_report(self, resume_data, skills, experience, matches, recommendations):
        """Generate HTML report using Jinja2 templating"""
        
        template_str = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Career Analysis Report</title>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <style>
                * {
                    margin: 0;
                    padding: 0;
                    box-sizing: border-box;
                }
                body { 
                    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; 
                    margin: 0;
                    padding: 0;
                    background-color: #f5f5f5;
                }
                .container {
                    max-width: 1000px;
                    margin: 0 auto;
                    background-color: white;
                    box-shadow: 0 0 20px rgba(0,0,0,0.1);
                }
                .header {
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    padding: 40px;
                    text-align: center;
                }
                .header h1 {
                    font-size: 2.5em;
                    margin-bottom: 10px;
                }
                .score-badge {
                    font-size: 48px;
                    font-weight: bold;
                    color: #4CAF50;
                    background: white;
                    display: inline-block;
                    padding: 20px 40px;
                    border-radius: 50px;
                    margin-top: 20px;
                    box-shadow: 0 4px 15px rgba(0,0,0,0.2);
                }
                .section { 
                    margin: 30px;
                    padding: 25px;
                    background-color: white;
                    border-radius: 10px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.05);
                }
                .section h2 {
                    color: #333;
                    border-bottom: 3px solid #667eea;
                    padding-bottom: 10px;
                    margin-bottom: 20px;
                    font-size: 1.8em;
                }
                .info-grid {
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
                    gap: 20px;
                    margin-top: 20px;
                }
                .info-card {
                    background: #f8f9fa;
                    padding: 15px;
                    border-radius: 8px;
                    border-left: 4px solid #667eea;
                }
                .info-card h3 {
                    color: #667eea;
                    margin-bottom: 10px;
                    font-size: 1.2em;
                }
                .skills-container {
                    display: flex;
                    flex-wrap: wrap;
                    gap: 10px;
                    margin-top: 15px;
                }
                .skill-tag {
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    padding: 8px 16px;
                    border-radius: 20px;
                    font-size: 0.9em;
                    box-shadow: 0 2px 5px rgba(102, 126, 234, 0.3);
                }
                .job-card {
                    background: #f8f9fa;
                    padding: 20px;
                    margin-bottom: 20px;
                    border-radius: 10px;
                    border-left: 4px solid #4CAF50;
                }
                .job-title {
                    font-size: 1.3em;
                    font-weight: bold;
                    color: #333;
                    margin-bottom: 5px;
                }
                .company {
                    color: #667eea;
                    font-weight: 500;
                    margin-bottom: 10px;
                }
                .match-score {
                    display: inline-block;
                    background: #4CAF50;
                    color: white;
                    padding: 5px 15px;
                    border-radius: 20px;
                    font-weight: bold;
                    margin: 10px 0;
                }
                .missing-skills {
                    color: #dc3545;
                    margin-top: 10px;
                    font-size: 0.95em;
                }
                .recommendation-item {
                    background: #fff3cd;
                    border-left: 4px solid #ffc107;
                    padding: 15px;
                    margin: 10px 0;
                    border-radius: 5px;
                }
                .footer {
                    text-align: center;
                    padding: 30px;
                    color: #666;
                    background: #f8f9fa;
                    border-top: 1px solid #ddd;
                }
                .footer a {
                    color: #667eea;
                    text-decoration: none;
                }
                .footer a:hover {
                    text-decoration: underline;
                }
                @media print {
                    body { background: white; }
                    .container { box-shadow: none; }
                }
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>📄 Career Analysis Report</h1>
                    <p>Generated on {{ date }}</p>
                </div>
                
                <div class="section">
                    <h2>👤 Resume Summary</h2>
                    <div class="info-grid">
                        <div class="info-card">
                            <h3>📧 Email</h3>
                            <p>{{ resume_data.email or 'Not provided' }}</p>
                        </div>
                        <div class="info-card">
                            <h3>📱 Phone</h3>
                            <p>{{ resume_data.phone or 'Not provided' }}</p>
                        </div>
                        <div class="info-card">
                            <h3>🎯 Experience Level</h3>
                            <p>{{ experience.level }}</p>
                        </div>
                        <div class="info-card">
                            <h3>⏱️ Total Experience</h3>
                            <p>{{ experience.years }} years</p>
                        </div>
                    </div>
                </div>
                
                <div class="section">
                    <h2>🔧 Skills</h2>
                    {% for category, skill_list in skills.items() %}
                    <div style="margin-bottom: 25px;">
                        <h3 style="color: #667eea; margin-bottom: 10px;">{{ category.replace('_', ' ').title() }}</h3>
                        <div class="skills-container">
                            {% for skill in skill_list|sort %}
                            <span class="skill-tag">{{ skill }}</span>
                            {% endfor %}
                        </div>
                    </div>
                    {% endfor %}
                </div>
                
                <div class="section">
                    <h2>🎯 Top Job Matches</h2>
                    {% for match in matches[:5] %}
                    <div class="job-card">
                        <div class="job-title">{{ match.title }}</div>
                        <div class="company">{{ match.company }} • {{ match.location }}</div>
                        <div class="match-score">Match Score: {{ match.score|round|int }}%</div>
                        {% if match.missing %}
                        <div class="missing-skills">
                            <strong>Skills to acquire:</strong> {{ match.missing|join(', ') }}
                        </div>
                        {% endif %}
                    </div>
                    {% endfor %}
                </div>
                
                <div class="section">
                    <h2>📚 Recommendations</h2>
                    {% for rec in recommendations %}
                    <div class="recommendation-item">
                        <strong>📌</strong> {{ rec }}
                    </div>
                    {% endfor %}
                    
                    <div style="margin-top: 20px; padding: 15px; background: #e8f4fd; border-radius: 8px;">
                        <h3 style="color: #0366d6;">💡 Pro Tips</h3>
                        <ul style="margin-left: 20px; line-height: 1.6;">
                            <li>Add metrics to your resume (e.g., "Improved performance by 30%")</li>
                            <li>Tailor your resume for each job application</li>
                            <li>Keep your LinkedIn profile updated</li>
                            <li>Build projects to demonstrate your skills</li>
                        </ul>
                    </div>
                </div>
                
                <div class="footer">
                    <p>🚀 Generated by AI Resume Analyzer for HACKON 2026</p>
                    <p><a href="#">www.resume-analyzer.com</a></p>
                </div>
            </div>
        </body>
        </html>
        """
        
        template = Template(template_str)
        html = template.render(
            date=datetime.now().strftime("%B %d, %Y at %I:%M %p"),
            resume_data=resume_data,
            experience=experience,
            skills=skills,
            matches=matches,
            recommendations=recommendations
        )
        
        return html