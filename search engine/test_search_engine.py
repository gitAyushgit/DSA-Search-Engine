#!/usr/bin/env python3
"""
Test suite for DSA Search Engine
"""

import unittest
import json
import os
import tempfile
from app.models import Problem, ProblemDatabase
from app.search_engine import DSASearchEngine
from scraper.data_processor import DataProcessor
from config import Config

class TestProblemModel(unittest.TestCase):
    """Test Problem model"""
    
    def setUp(self):
        self.problem_data = {
            "id": 1,
            "title": "Two Sum",
            "difficulty": "Easy",
            "category": "Array",
            "description": "Given an array of integers nums and an integer target, return indices of the two numbers such that they add up to target.",
            "tags": ["Array", "Hash Table"],
            "url": "https://leetcode.com/problems/two-sum/",
            "acceptance_rate": 45.5
        }
    
    def test_problem_creation(self):
        """Test problem creation"""
        problem = Problem(**self.problem_data)
        
        self.assertEqual(problem.id, 1)
        self.assertEqual(problem.title, "Two Sum")
        self.assertEqual(problem.difficulty, "Easy")
        self.assertEqual(problem.category, "Array")
        self.assertEqual(len(problem.tags), 2)
        self.assertEqual(problem.acceptance_rate, 45.5)
    
    def test_problem_to_dict(self):
        """Test problem serialization"""
        problem = Problem(**self.problem_data)
        data = problem.to_dict()
        
        self.assertEqual(data["id"], 1)
        self.assertEqual(data["title"], "Two Sum")
        self.assertIn("created_at", data)
    
    def test_problem_from_dict(self):
        """Test problem deserialization"""
        problem = Problem.from_dict(self.problem_data)
        
        self.assertEqual(problem.id, 1)
        self.assertEqual(problem.title, "Two Sum")

class TestProblemDatabase(unittest.TestCase):
    """Test ProblemDatabase"""
    
    def setUp(self):
        self.temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json')
        self.temp_file.close()
        self.database = ProblemDatabase(self.temp_file.name)
    
    def tearDown(self):
        os.unlink(self.temp_file.name)
    
    def test_add_problem(self):
        """Test adding problems to database"""
        problem = Problem(
            id=1,
            title="Test Problem",
            difficulty="Easy",
            category="Array",
            description="Test description",
            tags=["Array"],
            url="https://example.com",
            acceptance_rate=50.0
        )
        
        self.database.add_problem(problem)
        problems = self.database.get_all_problems()
        
        self.assertEqual(len(problems), 1)
        self.assertEqual(problems[0].title, "Test Problem")
    
    def test_get_problem_by_id(self):
        """Test retrieving problem by ID"""
        problem = Problem(
            id=1,
            title="Test Problem",
            difficulty="Easy",
            category="Array",
            description="Test description",
            tags=["Array"],
            url="https://example.com",
            acceptance_rate=50.0
        )
        
        self.database.add_problem(problem)
        retrieved = self.database.get_problem_by_id(1)
        
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.title, "Test Problem")
    
    def test_get_problems_by_difficulty(self):
        """Test filtering by difficulty"""
        easy_problem = Problem(
            id=1,
            title="Easy Problem",
            difficulty="Easy",
            category="Array",
            description="Test",
            tags=["Array"],
            url="https://example.com",
            acceptance_rate=50.0
        )
        
        hard_problem = Problem(
            id=2,
            title="Hard Problem",
            difficulty="Hard",
            category="Array",
            description="Test",
            tags=["Array"],
            url="https://example.com",
            acceptance_rate=30.0
        )
        
        self.database.add_problem(easy_problem)
        self.database.add_problem(hard_problem)
        
        easy_problems = self.database.get_problems_by_difficulty("Easy")
        self.assertEqual(len(easy_problems), 1)
        self.assertEqual(easy_problems[0].title, "Easy Problem")

class TestSearchEngine(unittest.TestCase):
    """Test DSASearchEngine"""
    
    def setUp(self):
        self.temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json')
        self.temp_file.close()
        self.database = ProblemDatabase(self.temp_file.name)
        
        # Add sample problems
        problems = [
            Problem(
                id=1,
                title="Two Sum",
                difficulty="Easy",
                category="Array",
                description="Given an array of integers nums and an integer target, return indices of the two numbers such that they add up to target.",
                tags=["Array", "Hash Table"],
                url="https://leetcode.com/problems/two-sum/",
                acceptance_rate=45.5
            ),
            Problem(
                id=2,
                title="Binary Tree Inorder Traversal",
                difficulty="Medium",
                category="Tree",
                description="Given the root of a binary tree, return the inorder traversal of its nodes' values.",
                tags=["Tree", "Binary Tree", "Traversal"],
                url="https://leetcode.com/problems/binary-tree-inorder-traversal/",
                acceptance_rate=65.2
            ),
            Problem(
                id=3,
                title="Dynamic Programming Problem",
                difficulty="Hard",
                category="Dynamic Programming",
                description="A complex dynamic programming problem involving optimal substructure.",
                tags=["Dynamic Programming", "DP", "Optimization"],
                url="https://leetcode.com/problems/dp-example/",
                acceptance_rate=25.0
            )
        ]
        
        for problem in problems:
            self.database.add_problem(problem)
        
        self.search_engine = DSASearchEngine(self.database)
    
    def tearDown(self):
        os.unlink(self.temp_file.name)
    
    def test_search_basic(self):
        """Test basic search functionality"""
        results = self.search_engine.search("array")
        
        self.assertGreater(len(results), 0)
        self.assertTrue(any("Two Sum" in result[0].title for result in results))
    
    def test_search_by_difficulty(self):
        """Test search with difficulty filter"""
        results = self.search_engine.search_by_difficulty("array", "Easy")
        
        self.assertGreater(len(results), 0)
        for problem, score in results:
            self.assertEqual(problem.difficulty, "Easy")
    
    def test_search_by_category(self):
        """Test search with category filter"""
        results = self.search_engine.search_by_category("tree", "Tree")
        
        self.assertGreater(len(results), 0)
        for problem, score in results:
            self.assertEqual(problem.category, "Tree")
    
    def test_get_suggestions(self):
        """Test search suggestions"""
        suggestions = self.search_engine.get_suggestions("bin")
        
        self.assertGreater(len(suggestions), 0)
        self.assertTrue(any("Binary" in suggestion for suggestion in suggestions))
    
    def test_get_popular_tags(self):
        """Test popular tags retrieval"""
        popular_tags = self.search_engine.get_popular_tags(5)
        
        self.assertGreater(len(popular_tags), 0)
        self.assertLessEqual(len(popular_tags), 5)

class TestDataProcessor(unittest.TestCase):
    """Test DataProcessor"""
    
    def setUp(self):
        self.temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json')
        self.temp_file.close()
        self.database = ProblemDatabase(self.temp_file.name)
        self.processor = DataProcessor(self.database)
    
    def tearDown(self):
        os.unlink(self.temp_file.name)
    
    def test_clean_text(self):
        """Test text cleaning"""
        dirty_text = "  Hello   World!  @#$%^&*()  "
        clean_text = self.processor._clean_text(dirty_text)
        
        self.assertEqual(clean_text, "Hello World")
    
    def test_clean_description(self):
        """Test description cleaning"""
        html_description = "<p>This is a <strong>test</strong> description</p>"
        clean_description = self.processor._clean_description(html_description)
        
        self.assertEqual(clean_description, "This is a test description")
    
    def test_validate_difficulty(self):
        """Test difficulty validation"""
        self.assertEqual(self.processor._validate_difficulty("easy"), "Easy")
        self.assertEqual(self.processor._validate_difficulty("MEDIUM"), "Medium")
        self.assertEqual(self.processor._validate_difficulty("hard"), "Hard")
        self.assertEqual(self.processor._validate_difficulty("unknown"), "Unknown")
    
    def test_clean_category(self):
        """Test category cleaning"""
        self.assertEqual(self.processor._clean_category("array"), "Array")
        self.assertEqual(self.processor._clean_category("dynamic programming"), "Dynamic Programming")
        self.assertEqual(self.processor._clean_category("unknown"), "Unknown")
    
    def test_generate_sample_data(self):
        """Test sample data generation"""
        sample_problems = self.processor.generate_sample_data(10)
        
        self.assertEqual(len(sample_problems), 10)
        self.assertTrue(all(isinstance(p, Problem) for p in sample_problems))

def run_performance_tests():
    """Run performance tests"""
    print("Running performance tests...")
    
    # Create test database with more problems
    temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json')
    temp_file.close()
    
    database = ProblemDatabase(temp_file.name)
    processor = DataProcessor(database)
    
    # Generate 1000 sample problems
    sample_problems = processor.generate_sample_data(1000)
    for problem in sample_problems:
        database.add_problem(problem)
    
    search_engine = DSASearchEngine(database)
    
    import time
    
    # Test search performance
    start_time = time.time()
    results = search_engine.search("array", max_results=20)
    search_time = time.time() - start_time
    
    print(f"Search time: {search_time:.3f}s")
    print(f"Results found: {len(results)}")
    
    # Cleanup
    os.unlink(temp_file.name)

if __name__ == '__main__':
    # Run unit tests
    unittest.main(verbosity=2, exit=False)
    
    # Run performance tests
    print("\n" + "="*50)
    run_performance_tests()
