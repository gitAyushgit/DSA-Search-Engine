import json
import re
from typing import List, Dict
from app.models import Problem, ProblemDatabase
from config import Config

class DataProcessor:
    """Process and clean scraped problem data"""
    
    def __init__(self, database: ProblemDatabase):
        self.database = database
    
    def process_problems(self, problems: List[Problem]) -> List[Problem]:
        """Process and clean problem data"""
        processed_problems = []
        
        for problem in problems:
            processed_problem = self._process_single_problem(problem)
            if processed_problem:
                processed_problems.append(processed_problem)
        
        return processed_problems
    
    def _process_single_problem(self, problem: Problem) -> Problem:
        """Process a single problem"""
        # Clean title
        problem.title = self._clean_text(problem.title)
        
        # Clean description
        problem.description = self._clean_description(problem.description)
        
        # Clean and validate tags
        problem.tags = self._clean_tags(problem.tags)
        
        # Validate difficulty
        problem.difficulty = self._validate_difficulty(problem.difficulty)
        
        # Clean category
        problem.category = self._clean_category(problem.category)
        
        # Validate acceptance rate
        problem.acceptance_rate = self._validate_acceptance_rate(problem.acceptance_rate)
        
        return problem
    
    def _clean_text(self, text: str) -> str:
        """Clean text content"""
        if not text:
            return ""
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters that might cause issues
        text = re.sub(r'[^\w\s\-.,!?()]', '', text)
        
        return text.strip()
    
    def _clean_description(self, description: str) -> str:
        """Clean problem description"""
        if not description:
            return ""
        
        # Remove HTML tags
        description = re.sub(r'<[^>]+>', '', description)
        
        # Remove extra whitespace and newlines
        description = re.sub(r'\s+', ' ', description)
        
        # Limit length
        if len(description) > 1000:
            description = description[:1000] + "..."
        
        return description.strip()
    
    def _clean_tags(self, tags: List[str]) -> List[str]:
        """Clean and validate tags"""
        if not tags:
            return []
        
        cleaned_tags = []
        for tag in tags:
            if tag and len(tag) < 50:  # Reasonable tag length
                cleaned_tag = self._clean_text(tag)
                if cleaned_tag and cleaned_tag not in cleaned_tags:
                    cleaned_tags.append(cleaned_tag)
        
        return cleaned_tags[:10]  # Limit to 10 tags
    
    def _validate_difficulty(self, difficulty: str) -> str:
        """Validate and standardize difficulty"""
        if not difficulty:
            return "Unknown"
        
        difficulty_lower = difficulty.lower()
        if 'easy' in difficulty_lower:
            return "Easy"
        elif 'medium' in difficulty_lower:
            return "Medium"
        elif 'hard' in difficulty_lower:
            return "Hard"
        else:
            return "Unknown"
    
    def _clean_category(self, category: str) -> str:
        """Clean and standardize category"""
        if not category:
            return "Algorithms"
        
        # Standardize common categories
        category_lower = category.lower()
        category_mapping = {
            'array': 'Array',
            'string': 'String',
            'linked list': 'Linked List',
            'tree': 'Tree',
            'binary tree': 'Binary Tree',
            'graph': 'Graph',
            'dynamic programming': 'Dynamic Programming',
            'dp': 'Dynamic Programming',
            'backtracking': 'Backtracking',
            'greedy': 'Greedy',
            'math': 'Math',
            'bit manipulation': 'Bit Manipulation',
            'two pointers': 'Two Pointers',
            'sliding window': 'Sliding Window',
            'stack': 'Stack',
            'queue': 'Queue',
            'heap': 'Heap',
            'hash table': 'Hash Table',
            'binary search': 'Binary Search',
            'sorting': 'Sorting'
        }
        
        for key, value in category_mapping.items():
            if key in category_lower:
                return value
        
        # Capitalize first letter if not found in mapping
        return category.capitalize()
    
    def _validate_acceptance_rate(self, rate: float) -> float:
        """Validate acceptance rate"""
        if rate is None or rate < 0 or rate > 100:
            return 0.0
        return round(rate, 1)
    
    def generate_sample_data(self, num_problems: int = 100) -> List[Problem]:
        """Generate sample problem data for testing"""
        sample_problems = []
        
        # Sample problem templates
        templates = [
            {
                "title": "Two Sum",
                "difficulty": "Easy",
                "category": "Array",
                "description": "Given an array of integers nums and an integer target, return indices of the two numbers such that they add up to target.",
                "tags": ["Array", "Hash Table"],
                "acceptance_rate": 45.5
            },
            {
                "title": "Add Two Numbers",
                "difficulty": "Medium",
                "category": "Linked List",
                "description": "You are given two non-empty linked lists representing two non-negative integers. The digits are stored in reverse order.",
                "tags": ["Linked List", "Math"],
                "acceptance_rate": 35.2
            },
            {
                "title": "Longest Substring Without Repeating Characters",
                "difficulty": "Medium",
                "category": "String",
                "description": "Given a string s, find the length of the longest substring without repeating characters.",
                "tags": ["String", "Sliding Window"],
                "acceptance_rate": 32.1
            },
            {
                "title": "Median of Two Sorted Arrays",
                "difficulty": "Hard",
                "category": "Array",
                "description": "Given two sorted arrays nums1 and nums2 of size m and n respectively, return the median of the two sorted arrays.",
                "tags": ["Array", "Binary Search", "Divide and Conquer"],
                "acceptance_rate": 28.7
            },
            {
                "title": "Regular Expression Matching",
                "difficulty": "Hard",
                "category": "String",
                "description": "Given an input string s and a pattern p, implement regular expression matching with support for '.' and '*'.",
                "tags": ["String", "Dynamic Programming"],
                "acceptance_rate": 25.3
            }
        ]
        
        # Generate problems based on templates
        for i in range(num_problems):
            template = templates[i % len(templates)]
            
            # Create variations
            problem = Problem(
                id=i + 1,
                title=f"{template['title']} #{i + 1}",
                difficulty=template['difficulty'],
                category=template['category'],
                description=template['description'],
                tags=template['tags'] + [template['difficulty']],
                url=f"https://leetcode.com/problems/sample-{i + 1}/",
                acceptance_rate=template['acceptance_rate'] + (i % 10)
            )
            
            sample_problems.append(problem)
        
        return sample_problems
    
    def export_to_json(self, problems: List[Problem], file_path: str):
        """Export problems to JSON file"""
        try:
            data = [problem.to_dict() for problem in problems]
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            print(f"Exported {len(problems)} problems to {file_path}")
        except Exception as e:
            print(f"Error exporting to JSON: {e}")
    
    def import_from_json(self, file_path: str) -> List[Problem]:
        """Import problems from JSON file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            problems = [Problem.from_dict(problem_data) for problem_data in data]
            print(f"Imported {len(problems)} problems from {file_path}")
            return problems
        except Exception as e:
            print(f"Error importing from JSON: {e}")
            return []
    
    def get_statistics(self, problems: List[Problem]) -> Dict:
        """Get statistics about the problem dataset"""
        if not problems:
            return {}
        
        difficulties = {}
        categories = {}
        tag_counts = {}
        
        for problem in problems:
            # Count difficulties
            difficulties[problem.difficulty] = difficulties.get(problem.difficulty, 0) + 1
            
            # Count categories
            categories[problem.category] = categories.get(problem.category, 0) + 1
            
            # Count tags
            for tag in problem.tags:
                tag_counts[tag] = tag_counts.get(tag, 0) + 1
        
        return {
            'total_problems': len(problems),
            'difficulties': difficulties,
            'categories': categories,
            'popular_tags': sorted(tag_counts.items(), key=lambda x: x[1], reverse=True)[:10],
            'avg_acceptance_rate': sum(p.acceptance_rate for p in problems) / len(problems) if problems else 0
        }
