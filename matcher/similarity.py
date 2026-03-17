import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Tuple

class JobMatcher:
    """
    Match resumes with job descriptions using multiple techniques
    Combines TF-IDF, semantic embeddings, and weighted scoring
    """
    
    def __init__(self, use_embeddings: bool = True):
        self.use_embeddings = use_embeddings
        if use_embeddings:
            # MiniLM-L6-V2 gives good performance/speed tradeoff
            self.embedder = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Scoring weights
        self.weights = {
            'skills_match': 0.50,      # 50% - Required skills
            'semantic_match': 0.25,     # 25% - Overall text similarity
            'experience': 0.15,         # 15% - Years of experience
            'education': 0.10           # 10% - Education level
        }
    
    def tfidf_similarity(self, resume_text: str, jd_text: str) -> float:
        """Calculate TF-IDF cosine similarity"""
        vectorizer = TfidfVectorizer(stop_words='english', max_features=5000)
        
        try:
            tfidf_matrix = vectorizer.fit_transform([resume_text, jd_text])
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])
            return float(similarity[0][0])
        except:
            return 0.0
    
    def semantic_similarity(self, resume_text: str, jd_text: str) -> float:
        """Calculate semantic similarity using embeddings"""
        if not self.use_embeddings:
            return self.tfidf_similarity(resume_text, jd_text)
        
        # Truncate long texts
        resume_text = resume_text[:5000]
        jd_text = jd_text[:5000]
        
        # Generate embeddings
        resume_emb = self.embedder.encode(resume_text)
        jd_emb = self.embedder.encode(jd_text)
        
        # Cosine similarity
        similarity = np.dot(resume_emb, jd_emb) / (np.linalg.norm(resume_emb) * np.linalg.norm(jd_emb))
        return float(similarity)
    
    def calculate_skills_match(self, resume_skills: Dict, jd_skills: Dict) -> Tuple[float, List, List]:
        """
        Calculate skills match percentage and identify gaps
        Returns (score, matched_skills, missing_skills)
        """
        # Flatten skills from both sides
        resume_flat = set()
        for category, skills in resume_skills.items():
            resume_flat.update(skills)
        
        jd_flat = set()
        for category, skills in jd_skills.items():
            jd_flat.update(skills)
        
        if not jd_flat:
            return 0.0, [], []
        
        matched = resume_flat.intersection(jd_flat)
        missing = jd_flat - resume_flat
        
        score = (len(matched) / len(jd_flat)) * 100
        
        return score, list(matched), list(missing)
    
    def calculate_experience_match(self, resume_years: float, jd_years: float) -> float:
        """Calculate experience match score"""
        if jd_years == 0:
            return 100.0
        
        if resume_years >= jd_years:
            # Exceeds requirement
            return 100.0
        else:
            # Below requirement - proportional score
            return (resume_years / jd_years) * 100
    
    def calculate_overall_score(self, 
                               skills_score: float,
                               semantic_score: float,
                               experience_score: float,
                               education_score: float = 100.0) -> float:
        """Calculate weighted overall score"""
        
        total = (skills_score * self.weights['skills_match'] +
                 semantic_score * 100 * self.weights['semantic_match'] +  # Convert to percentage
                 experience_score * self.weights['experience'] +
                 education_score * self.weights['education'])
        
        return round(total, 2)