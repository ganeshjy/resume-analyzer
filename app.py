import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import tempfile
import time
from datetime import datetime
import base64

from parsers.resume_parser import ResumeParser
from extractors.skill_extractor import SkillExtractor
from matcher.similarity import JobMatcher
from jobs.job_fetcher import JobFetcher
from utils.report_generator import ReportGenerator

# Page configuration
st.set_page_config(
    page_title="AI Resume Analyzer & Job Matcher",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 30px;
    }
    .score-card {
        background: white;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        text-align: center;
    }
    .skill-tag {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 5px 15px;
        border-radius: 20px;
        display: inline-block;
        margin: 5px;
        font-size: 0.9em;
    }
    .job-card {
        background: #f8f9fa;
        padding: 20px;
        border-radius: 10px;
        margin-bottom: 15px;
        border-left: 4px solid #667eea;
    }
    .stButton>button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 10px 25px;
        border-radius: 25px;
        font-weight: bold;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
    }
</style>
""", unsafe_allow_html=True)

# Initialize components
@st.cache_resource
def init_components():
    return {
        "parser": ResumeParser(),
        "skill_extractor": SkillExtractor(),
        "matcher": JobMatcher(use_embeddings=True),
        "job_fetcher": JobFetcher(),
        "report_gen": ReportGenerator()
    }

components = init_components()

# Initialize session state with all required variables
if 'resume_data' not in st.session_state:
    st.session_state['resume_data'] = None
if 'skills' not in st.session_state:
    st.session_state['skills'] = None
if 'experience' not in st.session_state:
    st.session_state['experience'] = None
if 'fetched_jobs' not in st.session_state:
    st.session_state['fetched_jobs'] = None
if 'matches' not in st.session_state:
    st.session_state['matches'] = []
if 'selected_job' not in st.session_state:
    st.session_state['selected_job'] = None
if 'show_job_details' not in st.session_state:
    st.session_state['show_job_details'] = False

# Sidebar
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/resume.png", width=80)
    st.title("🎯 AI Resume Analyzer")
    st.markdown("---")
    
    st.subheader("⚙️ Settings")
    use_semantic = st.checkbox("Use Semantic Matching", value=True,
                               help="Enable for more accurate but slightly slower matching")
    components["matcher"].use_embeddings = use_semantic
    
    st.markdown("---")
    st.subheader("📊 Scoring Weights")
    st.info("""
    - **Skills Match:** 50%
    - **Semantic Match:** 25%  
    - **Experience:** 15%
    - **Education:** 10%
    """)
    
    st.markdown("---")
    st.markdown("### 🚀 About")
    st.markdown("""
    This AI-powered tool helps you:
    - Extract skills from your resume
    - Match with job descriptions
    - Find real-time job opportunities
    - Get career recommendations
    """)

# Main content
st.markdown('<div class="main-header"><h1>📄 AI Resume Analyzer + Job Matcher</h1><p>Upload your resume and find your perfect job match!</p></div>', unsafe_allow_html=True)

# Create tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "📤 Upload Resume", 
    "🔍 Job Matching", 
    "📊 Skill Analysis", 
    "📈 Career Insights"
])

# Tab 1: Resume Upload and Parsing
with tab1:
    col1, col2 = st.columns([2, 1])
    
    with col1:
        uploaded_file = st.file_uploader(
            "📎 Upload your resume (PDF or DOCX)",
            type=['pdf', 'docx'],
            help="Upload your resume to analyze skills and find matching jobs"
        )
        
        if uploaded_file:
            # Save to temp file
            with tempfile.NamedTemporaryFile(delete=False, suffix=Path(uploaded_file.name).suffix) as tmp_file:
                tmp_file.write(uploaded_file.getvalue())
                tmp_path = Path(tmp_file.name)
            
            with st.spinner("🔄 Parsing your resume..."):
                # Parse resume
                resume_data = components["parser"].parse_resume(tmp_path)
                
                # Extract skills
                skills = components["skill_extractor"].extract_skills(resume_data["text"])
                
                # Extract experience
                experience = components["skill_extractor"].extract_experience(resume_data["text"])
                
                # Store in session state
                st.session_state['resume_data'] = resume_data
                st.session_state['skills'] = skills
                st.session_state['experience'] = experience
                
                st.success("✅ Resume parsed successfully!")
                st.balloons()
    
    with col2:
        if st.session_state['resume_data']:
            st.markdown('<div class="score-card">', unsafe_allow_html=True)
            st.metric("📧 Email", st.session_state['resume_data'].get('email', 'Not found'))
            st.metric("📱 Phone", st.session_state['resume_data'].get('phone', 'Not found'))
            st.metric("🎯 Experience Level", st.session_state['experience']['level'])
            st.metric("⏱️ Total Years", f"{st.session_state['experience']['years']:.1f}")
            st.markdown('</div>', unsafe_allow_html=True)
    
    # Display extracted skills
    if st.session_state['skills']:
        st.subheader("📋 Extracted Skills")
        skills = st.session_state['skills']
        
        # Create columns for each category
        if skills:
            cols = st.columns(min(len(skills), 3))
            for idx, (category, skill_set) in enumerate(skills.items()):
                with cols[idx % 3]:
                    with st.expander(f"**{category.replace('_', ' ').title()}** ({len(skill_set)})"):
                        for skill in sorted(skill_set):
                            st.markdown(f'<span class="skill-tag">{skill}</span>', unsafe_allow_html=True)
        else:
            st.warning("No skills detected. Try uploading a more detailed resume.")

# Tab 2: Job Matching
with tab2:
    if not st.session_state['skills']:
        st.warning("⚠️ Please upload your resume first in the Upload tab.")
    else:
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.subheader("🎯 Job Description")
            
            # Option 1: Manual JD entry
            jd_text = st.text_area(
                "Paste job description here:",
                height=200,
                placeholder="e.g., Looking for Python developer with 3+ years experience in Django and AWS..."
            )
            
            st.markdown("---")
            st.subheader("🌐 Or search for jobs")
            
            job_title = st.text_input("Job title", "Python Developer")
            location = st.text_input("Location", "Remote")
            
            if st.button("🔍 Find Matching Jobs", type="primary", use_container_width=True):
                with st.spinner("Fetching jobs..."):
                    jobs = components["job_fetcher"].fetch_jsearch_jobs(job_title, location)
                    st.session_state['fetched_jobs'] = jobs
                    st.success(f"✅ Found {len(jobs)} jobs!")
        
        with col2:
            if jd_text:
                st.subheader("📊 Match Results")
                
                # Parse JD skills
                jd_skills = components["skill_extractor"].extract_skills(jd_text)
                
                # Calculate matches
                skills_score, matched, missing = components["matcher"].calculate_skills_match(
                    st.session_state['skills'], jd_skills
                )
                
                semantic_score = components["matcher"].semantic_similarity(
                    st.session_state['resume_data']['text'], jd_text
                )
                
                # Assuming JD requires 3 years (you can make this dynamic)
                exp_score = components["matcher"].calculate_experience_match(
                    st.session_state['experience']['years'], 3.0
                )
                
                overall_score = components["matcher"].calculate_overall_score(
                    skills_score, semantic_score, exp_score
                )
                
                # Display score gauge
                fig = go.Figure(go.Indicator(
                    mode="gauge+number+delta",
                    value=overall_score,
                    domain={'x': [0, 1], 'y': [0, 1]},
                    title={'text': "Match Score", 'font': {'size': 24}},
                    delta={'reference': 70, 'increasing': {'color': "green"}},
                    gauge={
                        'axis': {'range': [None, 100], 'tickwidth': 1, 'tickcolor': "darkblue"},
                        'bar': {'color': "darkblue"},
                        'bgcolor': "white",
                        'borderwidth': 2,
                        'bordercolor': "gray",
                        'steps': [
                            {'range': [0, 40], 'color': '#ff4444'},
                            {'range': [40, 70], 'color': '#ffbb33'},
                            {'range': [70, 100], 'color': '#00C851'}
                        ],
                        'threshold': {
                            'line': {'color': "red", 'width': 4},
                            'thickness': 0.75,
                            'value': 70
                        }
                    }
                ))
                fig.update_layout(height=300, margin=dict(l=10, r=10, t=50, b=10))
                st.plotly_chart(fig, use_container_width=True)
                
                # Skills match details
                col_a, col_b = st.columns(2)
                with col_a:
                    st.markdown("✅ **Matched Skills**")
                    for skill in matched[:5]:
                        st.markdown(f'<span class="skill-tag">{skill}</span>', unsafe_allow_html=True)
                
                with col_b:
                    st.markdown("⚠️ **Missing Skills**")
                    for skill in missing[:5]:
                        st.markdown(f'<span style="background:#ff4444; color:white; padding:5px 15px; border-radius:20px; display:inline-block; margin:5px;">{skill}</span>', unsafe_allow_html=True)
        
        # Display fetched jobs - IMPROVED VERSION WITH WORKING DETAILS BUTTON
        if st.session_state['fetched_jobs']:
            st.subheader("📋 Matching Jobs")
            jobs = st.session_state['fetched_jobs']
            matches = []
            
            for job in jobs:
                # Extract job skills
                job_skills = components["skill_extractor"].extract_skills(job['description'])
                
                # Calculate match
                skills_score, matched_skills, missing_skills = components["matcher"].calculate_skills_match(
                    st.session_state['skills'], job_skills
                )
                
                job['match_score'] = skills_score
                job['matched_skills'] = matched_skills
                job['missing_skills'] = missing_skills
                
                matches.append({
                    'title': job['title'],
                    'company': job['company'],
                    'location': job['location'],
                    'score': skills_score,
                    'missing': missing_skills
                })
            
            st.session_state['matches'] = matches
            
            # Sort by match score
            jobs.sort(key=lambda x: x.get('match_score', 0), reverse=True)
            
            # Display as cards with clickable buttons
            for i, job in enumerate(jobs[:10]):  # Show top 10
                # Create a unique key for each job
                job_key = f"job_{i}_{job['title'].replace(' ', '_')}"
                
                # Create columns for better layout
                col1, col2, col3 = st.columns([3, 1, 1])
                
                with col1:
                    st.markdown(f"**{job['title']}**")
                    st.markdown(f"*{job['company']}* • 📍 {job.get('location', 'Remote')}")
                    
                    # Show matched skills
                    if job.get('matched_skills'):
                        matched_display = ", ".join(job['matched_skills'][:3])
                        st.markdown(f"✅ **Matched:** {matched_display}")
                    
                    # Show missing skills
                    if job.get('missing_skills'):
                        missing_display = ", ".join(job['missing_skills'][:3])
                        st.markdown(f"⚠️ **Missing:** {missing_display}")
                
                with col2:
                    # Show match score with color coding
                    score = job.get('match_score', 0)
                    if score >= 70:
                        color = "green"
                    elif score >= 40:
                        color = "orange"
                    else:
                        color = "red"
                    st.markdown(f"<h3 style='color: {color};'>{score:.0f}%</h3>", unsafe_allow_html=True)
                
                with col3:
                    # View Details button - now it will work!
                    if st.button("📋 Details", key=job_key):
                        # Store selected job in session state
                        st.session_state['selected_job'] = job
                        st.session_state['show_job_details'] = True
                
                st.markdown("---")
            
            # Show job details if a job was selected
            if st.session_state.get('show_job_details', False):
                job = st.session_state['selected_job']
                with st.expander(f"📌 Details for {job['title']} at {job['company']}", expanded=True):
                    st.markdown(f"### {job['title']}")
                    st.markdown(f"**Company:** {job['company']}")
                    st.markdown(f"**Location:** {job.get('location', 'Remote')}")
                    st.markdown(f"**Match Score:** {job.get('match_score', 0):.0f}%")
                    st.markdown("### Job Description")
                    st.markdown(job.get('description', 'No description available'))
                    
                    if job.get('url') and job['url'] != '#':
                        st.markdown(f"[Apply Here]({job['url']})")
                    
                    if st.button("Close Details", key="close_details"):
                        st.session_state['show_job_details'] = False
                        st.rerun()

# Tab 3: Skill Analysis
with tab3:
    if not st.session_state['skills']:
        st.warning("⚠️ Please upload your resume first.")
    else:
        st.subheader("📊 Skill Distribution")
        
        # Prepare data for visualization
        skill_data = []
        for category, skills in st.session_state['skills'].items():
            for skill in skills:
                skill_data.append({"Category": category.replace('_', ' ').title(), "Skill": skill})
        
        if skill_data:
            df = pd.DataFrame(skill_data)
            
            # Pie chart of skill categories
            cat_counts = df['Category'].value_counts().reset_index()
            cat_counts.columns = ['Category', 'Count']
            
            col1, col2 = st.columns(2)
            
            with col1:
                fig = px.pie(cat_counts, values='Count', names='Category', 
                            title="Skills by Category",
                            color_discrete_sequence=px.colors.sequential.Purples_r)
                fig.update_traces(textposition='inside', textinfo='percent+label')
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                fig2 = px.bar(cat_counts, x='Category', y='Count',
                             title="Number of Skills per Category",
                             color='Count',
                             color_continuous_scale='Purples')
                st.plotly_chart(fig2, use_container_width=True)
            
            # Skill word cloud representation
            st.subheader("☁️ Skill Cloud")
            all_skills = [skill for skills in st.session_state['skills'].values() for skill in skills]
            skill_freq = pd.Series(all_skills).value_counts()
            
            # Create bubble chart
            fig3 = go.Figure(data=[go.Scatter(
                x=list(range(len(skill_freq))),
                y=skill_freq.values,
                mode='markers+text',
                marker=dict(
                    size=skill_freq.values * 10,
                    color=skill_freq.values,
                    colorscale='Viridis',
                    showscale=True
                ),
                text=skill_freq.index,
                textposition="top center"
            )])
            fig3.update_layout(title="Skill Frequency", showlegend=False)
            st.plotly_chart(fig3, use_container_width=True)

# Tab 4: Career Insights
with tab4:
    st.subheader("🎓 Career Recommendations")
    
    if st.session_state['skills']:
        # Suggest trending skills
        trending_skills = [
            "AWS", "Docker", "Kubernetes", "TensorFlow", "PyTorch",
            "React", "TypeScript", "Go", "Rust", "GraphQL",
            "Machine Learning", "Data Science", "DevOps", "Cybersecurity"
        ]
        
        current_skills = set()
        for skills in st.session_state['skills'].values():
            current_skills.update(skills)
        
        recommendations = [s for s in trending_skills if s not in current_skills]
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 📚 Skills to Learn")
            if recommendations:
                for skill in recommendations[:8]:
                    st.markdown(f'''
                    <div style="background: #f8f9fa; padding: 15px; margin: 10px 0; border-radius: 8px; border-left: 4px solid #667eea;">
                        <strong>{skill}</strong><br>
                        <a href="https://www.coursera.org/search?query={skill}" target="_blank">Coursera</a> • 
                        <a href="https://www.youtube.com/results?search_query={skill}+tutorial" target="_blank">YouTube</a> • 
                        <a href="https://www.udemy.com/courses/search/?q={skill}" target="_blank">Udemy</a>
                    </div>
                    ''', unsafe_allow_html=True)
            else:
                st.success("You have all trending skills! Great job!")
        
        with col2:
            st.markdown("### 💼 Career Paths")
            
            # Suggest career paths based on skills
            if "Python" in current_skills:
                st.markdown("""
                **🐍 Python Developer**  
                - Build web apps with Django/Flask  
                - Work on data science projects  
                - Automate tasks and scripts  
                """)
            
            if any(s in current_skills for s in ["React", "JavaScript", "Vue.js"]):
                st.markdown("""
                **⚛️ Frontend Developer**  
                - Create responsive UIs  
                - Build single-page applications  
                - Optimize web performance  
                """)
            
            if any(s in current_skills for s in ["AWS", "Docker", "Kubernetes"]):
                st.markdown("""
                **☁️ DevOps Engineer**  
                - Manage cloud infrastructure  
                - Implement CI/CD pipelines  
                - Ensure system reliability  
                """)
            
            if any(s in current_skills for s in ["Machine Learning", "TensorFlow", "PyTorch"]):
                st.markdown("""
                **🤖 AI/ML Engineer**  
                - Build and train models  
                - Deploy ML solutions  
                - Work with big data  
                """)
        
        # Download Report
        st.markdown("---")
        st.subheader("📥 Download Career Report")
        
        if st.button("Generate PDF Report", type="primary"):
            with st.spinner("Generating report..."):
                # Generate HTML report
                html_report = components["report_gen"].generate_html_report(
                    st.session_state['resume_data'],
                    st.session_state['skills'],
                    st.session_state['experience'],
                    st.session_state['matches'],
                    recommendations[:8]
                )
                
                # Create download link
                b64 = base64.b64encode(html_report.encode()).decode()
                href = f'<a href="data:text/html;base64,{b64}" download="career_report.html">📄 Click here to download your report</a>'
                st.markdown(href, unsafe_allow_html=True)
                st.success("Report generated successfully!")
    
    else:
        st.warning("⚠️ Upload your resume to get personalized career insights.")

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; padding: 20px;">
    🚀 Built with ❤️ for HACKON 2026 | AI Resume Analyzer + Job Matcher<br>
    <small>© 2026 HackerRank Campus Crew - AITS</small>
</div>
""", unsafe_allow_html=True)