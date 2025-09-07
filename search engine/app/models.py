import json
import os
from datetime import datetime
from typing import List, Dict, Optional

class Problem:
    """Data model for a LeetCode problem"""
    
    def __init__(self, id: int, title: str, difficulty: str, category: str, 
                 description: str, tags: List[str], url: str, acceptance_rate: float = 0.0):
        self.id = id
        self.title = title
        self.difficulty = difficulty
        self.category = category
        self.description = description
        self.tags = tags
        self.url = url
        self.acceptance_rate = acceptance_rate
        self.created_at = datetime.now().isoformat()
    
    def to_dict(self) -> Dict:
        """Convert problem to dictionary"""
        return {
            'id': self.id,
            'title': self.title,
            'difficulty': self.difficulty,
            'category': self.category,
            'description': self.description,
            'tags': self.tags,
            'url': self.url,
            'acceptance_rate': self.acceptance_rate,
            'created_at': self.created_at
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Problem':
        """Create problem from dictionary"""
        return cls(
            id=data['id'],
            title=data['title'],
            difficulty=data['difficulty'],
            category=data['category'],
            description=data['description'],
            tags=data['tags'],
            url=data['url'],
            acceptance_rate=data.get('acceptance_rate', 0.0)
        )

class ProblemDatabase:
    """Database manager for problems"""
    
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.problems: List[Problem] = []
        self.load_problems()
    
    def load_problems(self):
        """Load problems from JSON file"""
        if os.path.exists(self.file_path):
            try:
                with open(self.file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.problems = [Problem.from_dict(problem_data) for problem_data in data]
            except Exception as e:
                print(f"Error loading problems: {e}")
                self.problems = []
        else:
            self.problems = []
    
    def save_problems(self):
        """Save problems to JSON file"""
        try:
            with open(self.file_path, 'w', encoding='utf-8') as f:
                json.dump([problem.to_dict() for problem in self.problems], f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving problems: {e}")
    
    def add_problem(self, problem: Problem):
        """Add a new problem"""
        # Check if problem already exists
        if not any(p.id == problem.id for p in self.problems):
            self.problems.append(problem)
            self.save_problems()
    
    def get_problem_by_id(self, problem_id: int) -> Optional[Problem]:
        """Get problem by ID"""
        for problem in self.problems:
            if problem.id == problem_id:
                return problem
        return None
    
    def get_all_problems(self) -> List[Problem]:
        """Get all problems"""
        return self.problems
    
    def get_problems_by_difficulty(self, difficulty: str) -> List[Problem]:
        """Get problems by difficulty"""
        return [p for p in self.problems if p.difficulty.lower() == difficulty.lower()]
    
    def get_problems_by_category(self, category: str) -> List[Problem]:
        """Get problems by category"""
        return [p for p in self.problems if p.category.lower() == category.lower()]
    
    def search_problems_by_tags(self, tags: List[str]) -> List[Problem]:
        """Search problems by tags"""
        tag_set = set(tag.lower() for tag in tags)
        return [p for p in self.problems if any(tag.lower() in tag_set for tag in p.tags)]
    
    def get_statistics(self) -> Dict:
        """Get database statistics"""
        total = len(self.problems)
        difficulties = {}
        categories = {}
        
        for problem in self.problems:
            difficulties[problem.difficulty] = difficulties.get(problem.difficulty, 0) + 1
            categories[problem.category] = categories.get(problem.category, 0) + 1
        
        return {
            'total_problems': total,
            'difficulties': difficulties,
            'categories': categories
        }
