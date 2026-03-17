import requests
from typing import List, Dict
import os
from dotenv import load_dotenv

load_dotenv()

class JobFetcher:
    """Fetch job listings - uses built-in sample jobs for reliability"""
    
    def __init__(self):
        self.jsearch_api_key = os.getenv("JSEARCH_API_KEY")
    
    def get_builtin_jobs(self, query: str = "") -> List[Dict]:
        """
        Built-in job database - always returns jobs, no API needed!
        This is perfect for hackathon demos
        """
        # Comprehensive job database
        all_jobs = [
            # Python/Backend Jobs
            {
                "title": "Senior Python Developer",
                "company": "TechCorp Solutions",
                "location": "Remote",
                "description": "Looking for a senior Python developer with 5+ years experience in Django, Flask, and REST APIs. Must have strong database skills and cloud experience.",
                "skills": ["Python", "Django", "Flask", "REST API", "PostgreSQL", "AWS"],
                "url": "https://example.com/job1",
                "source": "Built-in"
            },
            {
                "title": "Python Backend Engineer",
                "company": "StartupHub",
                "location": "New York",
                "description": "Join our fast-growing startup as a backend engineer. You'll build scalable APIs, work with microservices, and influence technical decisions.",
                "skills": ["Python", "FastAPI", "Docker", "MongoDB", "Redis"],
                "url": "https://example.com/job2",
                "source": "Built-in"
            },
            {
                "title": "Django Developer",
                "company": "WebAgency",
                "location": "Remote",
                "description": "Build robust web applications using Django. Experience with Django REST Framework, PostgreSQL, and frontend integration required.",
                "skills": ["Python", "Django", "DRF", "PostgreSQL", "JavaScript"],
                "url": "https://example.com/job3",
                "source": "Built-in"
            },
            
            # Data Science Jobs
            {
                "title": "Data Scientist",
                "company": "DataWorks Analytics",
                "location": "San Francisco",
                "description": "Apply machine learning to solve real business problems. Experience with Python, scikit-learn, and deep learning frameworks required.",
                "skills": ["Python", "Machine Learning", "Scikit-learn", "TensorFlow", "SQL", "Pandas"],
                "url": "https://example.com/job4",
                "source": "Built-in"
            },
            {
                "title": "ML Engineer",
                "company": "AI Innovations",
                "location": "Remote",
                "description": "Build and deploy machine learning models at scale. Strong Python skills and experience with MLOps practices required.",
                "skills": ["Python", "PyTorch", "TensorFlow", "Docker", "Kubernetes", "AWS"],
                "url": "https://example.com/job5",
                "source": "Built-in"
            },
            {
                "title": "Data Analyst",
                "company": "Business Insights",
                "location": "Chicago",
                "description": "Transform data into actionable insights. Strong SQL skills, data visualization experience, and business acumen required.",
                "skills": ["SQL", "Python", "Pandas", "Tableau", "Excel", "Statistics"],
                "url": "https://example.com/job6",
                "source": "Built-in"
            },
            
            # Full Stack Jobs
            {
                "title": "Full Stack Developer",
                "company": "WebTech Innovations",
                "location": "Remote",
                "description": "Build modern web applications with React and Node.js. Full-stack position with opportunity to work on greenfield projects.",
                "skills": ["JavaScript", "React", "Node.js", "MongoDB", "Express", "AWS"],
                "url": "https://example.com/job7",
                "source": "Built-in"
            },
            {
                "title": "MERN Stack Developer",
                "company": "Digital Agency",
                "location": "Austin",
                "description": "Develop full-stack applications using MongoDB, Express, React, and Node.js. Experience with GraphQL is a plus.",
                "skills": ["MongoDB", "Express", "React", "Node.js", "GraphQL", "JavaScript"],
                "url": "https://example.com/job8",
                "source": "Built-in"
            },
            {
                "title": "Frontend Developer (React)",
                "company": "Creative Studio",
                "location": "Remote",
                "description": "Create beautiful, responsive user interfaces with React. Work closely with designers to implement pixel-perfect designs.",
                "skills": ["React", "JavaScript", "TypeScript", "CSS", "HTML", "Redux"],
                "url": "https://example.com/job9",
                "source": "Built-in"
            },
            
            # DevOps & Cloud Jobs
            {
                "title": "DevOps Engineer",
                "company": "CloudNative Inc",
                "location": "Remote",
                "description": "Manage cloud infrastructure, implement CI/CD pipelines, and ensure system reliability. Experience with AWS and Kubernetes required.",
                "skills": ["AWS", "Docker", "Kubernetes", "Jenkins", "Terraform", "Linux"],
                "url": "https://example.com/job10",
                "source": "Built-in"
            },
            {
                "title": "Cloud Engineer",
                "company": "Tech Giant",
                "location": "Seattle",
                "description": "Design and implement cloud solutions on AWS. Experience with infrastructure as code and serverless architectures required.",
                "skills": ["AWS", "Terraform", "Python", "Serverless", "Docker", "CI/CD"],
                "url": "https://example.com/job11",
                "source": "Built-in"
            },
            
            # Java Jobs
            {
                "title": "Java Developer",
                "company": "Enterprise Systems",
                "location": "New York",
                "description": "Build enterprise applications using Java and Spring Boot. Experience with microservices and Oracle databases required.",
                "skills": ["Java", "Spring Boot", "Hibernate", "Oracle", "Microservices", "Maven"],
                "url": "https://example.com/job12",
                "source": "Built-in"
            },
            {
                "title": "Spring Boot Developer",
                "company": "FinTech Corp",
                "location": "Remote",
                "description": "Develop robust backend services using Spring Boot. Knowledge of REST APIs, security, and database design essential.",
                "skills": ["Java", "Spring Boot", "REST API", "JPA", "MySQL", "Git"],
                "url": "https://example.com/job13",
                "source": "Built-in"
            },
            
            # Mobile Development
            {
                "title": "React Native Developer",
                "company": "Mobile First",
                "location": "Remote",
                "description": "Build cross-platform mobile apps with React Native. Experience with iOS and Android deployment required.",
                "skills": ["React Native", "JavaScript", "Redux", "iOS", "Android", "Firebase"],
                "url": "https://example.com/job14",
                "source": "Built-in"
            },
            {
                "title": "iOS Developer",
                "company": "App Studio",
                "location": "San Francisco",
                "description": "Create beautiful iOS applications using Swift. Experience with UIKit, SwiftUI, and app store deployment required.",
                "skills": ["Swift", "iOS", "UIKit", "SwiftUI", "Core Data", "Xcode"],
                "url": "https://example.com/job15",
                "source": "Built-in"
            }
        ]
        
        # Filter based on query if provided
        if query and query.strip():
            query_lower = query.lower()
            filtered = []
            for job in all_jobs:
                if (query_lower in job['title'].lower() or 
                    query_lower in job['description'].lower() or
                    any(query_lower in skill.lower() for skill in job['skills'])):
                    filtered.append(job)
            return filtered if filtered else all_jobs[:5]  # Return top 5 if no matches
        
        return all_jobs[:10]  # Return top 10 jobs by default
    
    def fetch_jsearch_jobs(self, query: str, location: str = "us") -> List[Dict]:
        """
        Main method called by the app
        Now uses built-in jobs for 100% reliability!
        """
        print(f"Fetching jobs for: {query}")  # Debug print
        jobs = self.get_builtin_jobs(query)
        print(f"Found {len(jobs)} jobs")  # Debug print
        return jobs
    
    def get_sample_jobs(self) -> List[Dict]:
        """Legacy method - kept for compatibility"""
        return self.get_builtin_jobs()
    
    def extract_skills_from_jd(self, description: str) -> List[str]:
        """Basic skill extraction from job description"""
        common_skills = [
            "Python", "Java", "SQL", "AWS", "Docker", "React", 
            "Machine Learning", "Django", "Flask", "MongoDB",
            "JavaScript", "Node.js", "Kubernetes", "TensorFlow",
            "Spring", "Angular", "Vue.js", "PostgreSQL", "Redis",
            "Git", "Linux", "REST", "API", "Microservices"
        ]
        found = []
        for skill in common_skills:
            if skill.lower() in description.lower():
                found.append(skill)
        return found