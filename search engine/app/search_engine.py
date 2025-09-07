import re
import time
from typing import List, Tuple, Dict
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from app.models import Problem, ProblemDatabase
from config import Config

class DSASearchEngine:
    """TF-IDF based search engine for DSA problems"""
    
    def __init__(self, database: ProblemDatabase):
        self.database = database
        self.vectorizer = None
        self.tfidf_matrix = None
        self.problems = []
        self._build_index()
    
    def _preprocess_text(self, text: str) -> str:
        """Preprocess text for better search results"""
        # Convert to lowercase
        text = text.lower()
        
        # Remove special characters but keep spaces
        text = re.sub(r'[^\w\s]', ' ', text)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def _build_document_text(self, problem: Problem) -> str:
        """Build searchable text from problem"""
        # Combine title, description, tags, and category
        text_parts = [
            problem.title,
            problem.description,
            ' '.join(problem.tags),
            problem.category,
            problem.difficulty
        ]
        
        return ' '.join(text_parts)
    
    def _build_index(self):
        """Build TF-IDF index"""
        self.problems = self.database.get_all_problems()
        
        if not self.problems:
            return
        
        # Prepare documents for vectorization
        documents = []
        for problem in self.problems:
            doc_text = self._build_document_text(problem)
            processed_text = self._preprocess_text(doc_text)
            documents.append(processed_text)
        
        # Create TF-IDF vectorizer
        self.vectorizer = TfidfVectorizer(
            max_features=5000,
            stop_words='english',
            ngram_range=(1, 2),
            min_df=2,
            max_df=0.8
        )
        
        # Fit and transform documents
        self.tfidf_matrix = self.vectorizer.fit_transform(documents)
    
    def search(self, query: str, max_results: int = None) -> List[Tuple[Problem, float]]:
        """Search for problems using TF-IDF"""
        start_time = time.time()
        
        if max_results is None:
            max_results = Config.MAX_RESULTS
        
        if not self.problems or self.vectorizer is None:
            return []
        
        # Preprocess query
        processed_query = self._preprocess_text(query)
        
        # Transform query to TF-IDF vector
        query_vector = self.vectorizer.transform([processed_query])
        
        # Calculate cosine similarity
        similarities = cosine_similarity(query_vector, self.tfidf_matrix).flatten()
        
        # Create list of (problem, score) tuples
        problem_scores = list(zip(self.problems, similarities))
        
        # Filter by minimum score threshold
        problem_scores = [(p, s) for p, s in problem_scores if s >= Config.MIN_SCORE_THRESHOLD]
        
        # Sort by score (descending)
        problem_scores.sort(key=lambda x: x[1], reverse=True)
        
        # Limit results
        results = problem_scores[:max_results]
        
        # Check performance
        search_time = time.time() - start_time
        if search_time > Config.SEARCH_TIMEOUT:
            print(f"Warning: Search took {search_time:.3f}s (exceeds {Config.SEARCH_TIMEOUT}s)")
        
        return results
    
    def search_by_difficulty(self, query: str, difficulty: str, max_results: int = None) -> List[Tuple[Problem, float]]:
        """Search problems with difficulty filter"""
        if max_results is None:
            max_results = Config.MAX_RESULTS
        
        # Get all results first
        all_results = self.search(query, len(self.problems))
        
        # Filter by difficulty
        filtered_results = [
            (problem, score) for problem, score in all_results 
            if problem.difficulty.lower() == difficulty.lower()
        ]
        
        return filtered_results[:max_results]
    
    def search_by_category(self, query: str, category: str, max_results: int = None) -> List[Tuple[Problem, float]]:
        """Search problems with category filter"""
        if max_results is None:
            max_results = Config.MAX_RESULTS
        
        # Get all results first
        all_results = self.search(query, len(self.problems))
        
        # Filter by category
        filtered_results = [
            (problem, score) for problem, score in all_results 
            if problem.category.lower() == category.lower()
        ]
        
        return filtered_results[:max_results]
    
    def get_suggestions(self, partial_query: str, max_suggestions: int = 5) -> List[str]:
        """Get search suggestions based on partial query"""
        if not self.problems:
            return []
        
        suggestions = set()
        partial_lower = partial_query.lower()
        
        # Search in titles
        for problem in self.problems:
            if partial_lower in problem.title.lower():
                suggestions.add(problem.title)
            
            # Search in tags
            for tag in problem.tags:
                if partial_lower in tag.lower():
                    suggestions.add(tag)
            
            # Search in category
            if partial_lower in problem.category.lower():
                suggestions.add(problem.category)
        
        return list(suggestions)[:max_suggestions]
    
    def get_popular_tags(self, limit: int = 10) -> List[Tuple[str, int]]:
        """Get most popular tags"""
        tag_counts = {}
        
        for problem in self.problems:
            for tag in problem.tags:
                tag_counts[tag] = tag_counts.get(tag, 0) + 1
        
        # Sort by count (descending)
        popular_tags = sorted(tag_counts.items(), key=lambda x: x[1], reverse=True)
        
        return popular_tags[:limit]
    
    def refresh_index(self):
        """Refresh the search index"""
        self._build_index()
    
    def get_search_statistics(self) -> Dict:
        """Get search engine statistics"""
        return {
            'total_problems_indexed': len(self.problems),
            'vectorizer_features': self.vectorizer.get_feature_names_out().shape[0] if self.vectorizer else 0,
            'matrix_shape': self.tfidf_matrix.shape if self.tfidf_matrix is not None else (0, 0)
        }
