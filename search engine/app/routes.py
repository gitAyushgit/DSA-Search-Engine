from flask import Blueprint, render_template, request, jsonify, current_app
from app.models import ProblemDatabase
from app.search_engine import DSASearchEngine
from config import Config
import time

main_bp = Blueprint('main', __name__)

# Initialize database and search engine
database = ProblemDatabase(Config.DATABASE_PATH)
search_engine = DSASearchEngine(database)

@main_bp.route('/')
def index():
    """Main search interface"""
    return render_template('index.html')

@main_bp.route('/api/search', methods=['POST'])
def search():
    """Search API endpoint"""
    try:
        data = request.get_json()
        query = data.get('query', '').strip()
        
        if not query:
            return jsonify({'error': 'Query is required'}), 400
        
        # Get optional parameters
        difficulty = data.get('difficulty')
        category = data.get('category')
        max_results = data.get('max_results', Config.MAX_RESULTS)
        
        start_time = time.time()
        
        # Perform search
        if difficulty:
            results = search_engine.search_by_difficulty(query, difficulty, max_results)
        elif category:
            results = search_engine.search_by_category(query, category, max_results)
        else:
            results = search_engine.search(query, max_results)
        
        search_time = time.time() - start_time
        
        # Format results
        formatted_results = []
        for problem, score in results:
            formatted_results.append({
                'id': problem.id,
                'title': problem.title,
                'difficulty': problem.difficulty,
                'category': problem.category,
                'tags': problem.tags,
                'url': problem.url,
                'acceptance_rate': problem.acceptance_rate,
                'score': round(score, 4)
            })
        
        return jsonify({
            'results': formatted_results,
            'total_results': len(formatted_results),
            'search_time': round(search_time, 3),
            'query': query
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@main_bp.route('/api/suggestions', methods=['GET'])
def get_suggestions():
    """Get search suggestions"""
    try:
        query = request.args.get('q', '').strip()
        if not query:
            return jsonify({'suggestions': []})
        
        suggestions = search_engine.get_suggestions(query, 5)
        return jsonify({'suggestions': suggestions})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@main_bp.route('/api/problems', methods=['GET'])
def get_problems():
    """Get all problems"""
    try:
        problems = database.get_all_problems()
        formatted_problems = [problem.to_dict() for problem in problems]
        
        return jsonify({
            'problems': formatted_problems,
            'total': len(formatted_problems)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@main_bp.route('/api/problems/<int:problem_id>', methods=['GET'])
def get_problem(problem_id):
    """Get specific problem by ID"""
    try:
        problem = database.get_problem_by_id(problem_id)
        if not problem:
            return jsonify({'error': 'Problem not found'}), 404
        
        return jsonify(problem.to_dict())
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@main_bp.route('/api/statistics', methods=['GET'])
def get_statistics():
    """Get database and search engine statistics"""
    try:
        db_stats = database.get_statistics()
        search_stats = search_engine.get_search_statistics()
        popular_tags = search_engine.get_popular_tags(10)
        
        return jsonify({
            'database': db_stats,
            'search_engine': search_stats,
            'popular_tags': [{'tag': tag, 'count': count} for tag, count in popular_tags]
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@main_bp.route('/api/difficulties', methods=['GET'])
def get_difficulties():
    """Get available difficulties"""
    try:
        difficulties = ['Easy', 'Medium', 'Hard']
        return jsonify({'difficulties': difficulties})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@main_bp.route('/api/categories', methods=['GET'])
def get_categories():
    """Get available categories"""
    try:
        problems = database.get_all_problems()
        categories = list(set(problem.category for problem in problems))
        categories.sort()
        
        return jsonify({'categories': categories})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@main_bp.route('/api/refresh', methods=['POST'])
def refresh_index():
    """Refresh search index"""
    try:
        search_engine.refresh_index()
        return jsonify({'message': 'Search index refreshed successfully'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@main_bp.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@main_bp.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500
