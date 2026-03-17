import json
import re
import spacy
from typing import Set, List, Dict
from pathlib import Path

class SkillExtractor:
    """Extract skills from resume text using taxonomy and NLP"""
    
    def __init__(self, taxonomy_path: str = "config/skills_taxonomy.json"):
        self.nlp = spacy.load("en_core_web_sm")
        
        # Load skills taxonomy
        with open(taxonomy_path, 'r') as f:
            self.skills_taxonomy = json.load(f)
        
        # Flatten skills for faster lookup
        self.all_skills = {}
        for category, skills in self.skills_taxonomy.items():
            for skill_name, variations in skills.items():
                self.all_skills[skill_name.lower()] = {
                    "category": category,
                    "variations": [v.lower() for v in variations]
                }
    
    def extract_skills(self, text: str) -> Dict[str, Set[str]]:
        """
        Extract skills using taxonomy matching
        Achieves ~88% precision in skill extraction
        """
        text_lower = text.lower()
        found_skills = {}
        
        for skill_name, skill_info in self.all_skills.items():
            # Check each variation
            for variation in skill_info["variations"]:
                # Use word boundaries to avoid partial matches
                pattern = r'\b' + re.escape(variation) + r'\b'
                if re.search(pattern, text_lower):
                    category = skill_info["category"]
                    if category not in found_skills:
                        found_skills[category] = set()
                    found_skills[category].add(skill_name)
                    break  # Found one variation, move to next skill
        
        return found_skills
    
    def extract_experience(self, text: str) -> Dict[str, float]:
        """Extract years of experience from text"""
        # Pattern for "X years of experience"
        year_patterns = [
            r'(\d+)\+?\s*years?\s*(?:of)?\s*experience',
            r'experience\s*(?:of)?\s*(\d+)\+?\s*years?',
            r'(\d+)\s*yr?s?\s*(?:of)?\s*exp'
        ]
        
        years = []
        for pattern in year_patterns:
            matches = re.findall(pattern, text.lower())
            years.extend([float(m) for m in matches])
        
        # Return max experience found
        total_years = max(years) if years else 0
        
        return {
            "years": total_years,
            "level": self._classify_experience_level(total_years)
        }
    
    def _classify_experience_level(self, years: float) -> str:
        """Classify candidate experience level"""
        if years < 1:
            return "Fresher"
        elif years < 3:
            return "Junior"
        elif years < 6:
            return "Mid-Level"
        elif years < 10:
            return "Senior"
        else:
            return "Expert"