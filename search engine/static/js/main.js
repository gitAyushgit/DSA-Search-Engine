// DSA Search Engine - Main JavaScript
class DSASearchEngine {
    constructor() {
        this.searchInput = document.getElementById('searchInput');
        this.searchBtn = document.getElementById('searchBtn');
        this.difficultyFilter = document.getElementById('difficultyFilter');
        this.categoryFilter = document.getElementById('categoryFilter');
        this.suggestions = document.getElementById('suggestions');
        this.resultsSection = document.getElementById('resultsSection');
        this.resultsContainer = document.getElementById('resultsContainer');
        this.loadingSpinner = document.getElementById('loadingSpinner');
        this.emptyState = document.getElementById('emptyState');
        this.modal = document.getElementById('problemModal');
        
        this.suggestionTimeout = null;
        this.categories = [];
        
        this.init();
    }
    
    init() {
        this.bindEvents();
        this.loadCategories();
        this.loadStatistics();
        this.setupExampleTags();
    }
    
    bindEvents() {
        // Search input events
        this.searchInput.addEventListener('input', (e) => {
            this.handleSearchInput(e.target.value);
        });
        
        this.searchInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.performSearch();
            }
        });
        
        // Search button
        this.searchBtn.addEventListener('click', () => {
            this.performSearch();
        });
        
        // Filter changes
        this.difficultyFilter.addEventListener('change', () => {
            this.performSearch();
        });
        
        this.categoryFilter.addEventListener('change', () => {
            this.performSearch();
        });
        
        // Modal events
        const closeBtn = document.querySelector('.close');
        closeBtn.addEventListener('click', () => {
            this.closeModal();
        });
        
        window.addEventListener('click', (e) => {
            if (e.target === this.modal) {
                this.closeModal();
            }
        });
    }
    
    handleSearchInput(query) {
        // Clear previous timeout
        if (this.suggestionTimeout) {
            clearTimeout(this.suggestionTimeout);
        }
        
        // Hide suggestions if query is empty
        if (!query.trim()) {
            this.hideSuggestions();
            return;
        }
        
        // Set timeout for suggestions
        this.suggestionTimeout = setTimeout(() => {
            this.loadSuggestions(query);
        }, 300);
    }
    
    async loadSuggestions(query) {
        try {
            const response = await fetch(`/api/suggestions?q=${encodeURIComponent(query)}`);
            const data = await response.json();
            
            if (data.suggestions && data.suggestions.length > 0) {
                this.showSuggestions(data.suggestions);
            } else {
                this.hideSuggestions();
            }
        } catch (error) {
            console.error('Error loading suggestions:', error);
            this.hideSuggestions();
        }
    }
    
    showSuggestions(suggestions) {
        this.suggestions.innerHTML = '';
        
        suggestions.forEach(suggestion => {
            const item = document.createElement('div');
            item.className = 'suggestion-item';
            item.textContent = suggestion;
            item.addEventListener('click', () => {
                this.searchInput.value = suggestion;
                this.hideSuggestions();
                this.performSearch();
            });
            this.suggestions.appendChild(item);
        });
        
        this.suggestions.style.display = 'block';
    }
    
    hideSuggestions() {
        this.suggestions.style.display = 'none';
    }
    
    async performSearch() {
        const query = this.searchInput.value.trim();
        const difficulty = this.difficultyFilter.value;
        const category = this.categoryFilter.value;
        
        if (!query) {
            this.showEmptyState();
            return;
        }
        
        this.showLoading();
        this.hideSuggestions();
        
        try {
            const searchData = {
                query: query,
                difficulty: difficulty || null,
                category: category || null,
                max_results: 20
            };
            
            const response = await fetch('/api/search', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(searchData)
            });
            
            const data = await response.json();
            
            if (data.error) {
                this.showError(data.error);
            } else {
                this.displayResults(data);
            }
        } catch (error) {
            console.error('Search error:', error);
            this.showError('An error occurred while searching. Please try again.');
        }
    }
    
    displayResults(data) {
        this.hideLoading();
        this.hideEmptyState();
        
        // Update results header
        document.getElementById('resultsTitle').textContent = `Results for "${data.query}"`;
        document.getElementById('resultsCount').textContent = `${data.total_results} results`;
        document.getElementById('searchTime').textContent = `in ${data.search_time}s`;
        
        // Clear previous results
        this.resultsContainer.innerHTML = '';
        
        if (data.results && data.results.length > 0) {
            data.results.forEach(problem => {
                const problemCard = this.createProblemCard(problem);
                this.resultsContainer.appendChild(problemCard);
            });
        } else {
            this.showNoResults(data.query);
        }
        
        this.resultsSection.style.display = 'block';
    }
    
    createProblemCard(problem) {
        const card = document.createElement('div');
        card.className = 'problem-card';
        card.addEventListener('click', () => {
            this.showProblemModal(problem);
        });
        
        const difficultyClass = problem.difficulty.toLowerCase();
        
        card.innerHTML = `
            <div class="problem-header">
                <div>
                    <div class="problem-title">${problem.title}</div>
                    <div class="problem-meta">
                        <span class="difficulty-badge ${difficultyClass}">${problem.difficulty}</span>
                        <span class="category-badge">${problem.category}</span>
                        <span class="acceptance-badge">${problem.acceptance_rate}%</span>
                    </div>
                </div>
                <div class="problem-score">Score: ${problem.score}</div>
            </div>
            <div class="problem-description">${problem.description}</div>
            <div class="problem-tags">
                ${problem.tags.map(tag => `<span class="tag">${tag}</span>`).join('')}
            </div>
        `;
        
        return card;
    }
    
    showProblemModal(problem) {
        const modal = this.modal;
        const difficultyClass = problem.difficulty.toLowerCase();
        
        // Set modal content
        document.getElementById('modalTitle').textContent = problem.title;
        document.getElementById('modalDifficulty').textContent = problem.difficulty;
        document.getElementById('modalDifficulty').className = `difficulty-badge ${difficultyClass}`;
        document.getElementById('modalCategory').textContent = problem.category;
        document.getElementById('modalCategory').className = 'category-badge';
        document.getElementById('modalAcceptance').textContent = `${problem.acceptance_rate}%`;
        document.getElementById('modalAcceptance').className = 'acceptance-badge';
        document.getElementById('modalDescription').textContent = problem.description;
        document.getElementById('modalLink').href = problem.url;
        
        // Set tags
        const tagsContainer = document.getElementById('modalTags');
        tagsContainer.innerHTML = '';
        problem.tags.forEach(tag => {
            const tagSpan = document.createElement('span');
            tagSpan.className = 'tag';
            tagSpan.textContent = tag;
            tagsContainer.appendChild(tagSpan);
        });
        
        // Show modal
        modal.style.display = 'block';
    }
    
    closeModal() {
        this.modal.style.display = 'none';
    }
    
    showLoading() {
        this.loadingSpinner.style.display = 'block';
        this.resultsSection.style.display = 'none';
        this.emptyState.style.display = 'none';
    }
    
    hideLoading() {
        this.loadingSpinner.style.display = 'none';
    }
    
    showEmptyState() {
        this.resultsSection.style.display = 'none';
        this.emptyState.style.display = 'block';
    }
    
    hideEmptyState() {
        this.emptyState.style.display = 'none';
    }
    
    showNoResults(query) {
        this.resultsContainer.innerHTML = `
            <div class="empty-state">
                <div class="empty-icon">
                    <i class="fas fa-search"></i>
                </div>
                <h3>No Results Found</h3>
                <p>No problems found for "${query}". Try different keywords or check your spelling.</p>
            </div>
        `;
    }
    
    showError(message) {
        this.hideLoading();
        this.resultsContainer.innerHTML = `
            <div class="empty-state">
                <div class="empty-icon">
                    <i class="fas fa-exclamation-triangle"></i>
                </div>
                <h3>Error</h3>
                <p>${message}</p>
            </div>
        `;
        this.resultsSection.style.display = 'block';
    }
    
    async loadCategories() {
        try {
            const response = await fetch('/api/categories');
            const data = await response.json();
            
            if (data.categories) {
                this.categories = data.categories;
                this.populateCategoryFilter();
            }
        } catch (error) {
            console.error('Error loading categories:', error);
        }
    }
    
    populateCategoryFilter() {
        this.categoryFilter.innerHTML = '<option value="">All Categories</option>';
        
        this.categories.forEach(category => {
            const option = document.createElement('option');
            option.value = category;
            option.textContent = category;
            this.categoryFilter.appendChild(option);
        });
    }
    
    async loadStatistics() {
        try {
            const response = await fetch('/api/statistics');
            const data = await response.json();
            
            if (data.database && data.database.total_problems) {
                document.getElementById('totalProblems').textContent = data.database.total_problems;
            }
        } catch (error) {
            console.error('Error loading statistics:', error);
        }
    }
    
    setupExampleTags() {
        const exampleTags = document.querySelectorAll('.example-tag');
        exampleTags.forEach(tag => {
            tag.addEventListener('click', () => {
                this.searchInput.value = tag.textContent;
                this.performSearch();
            });
        });
    }
}

// Initialize the search engine when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new DSASearchEngine();
});

// Add some utility functions
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

function formatTime(seconds) {
    if (seconds < 1) {
        return `${Math.round(seconds * 1000)}ms`;
    }
    return `${seconds.toFixed(3)}s`;
}

// Add keyboard shortcuts
document.addEventListener('keydown', (e) => {
    // Ctrl/Cmd + K to focus search
    if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
        e.preventDefault();
        document.getElementById('searchInput').focus();
    }
    
    // Escape to close modal
    if (e.key === 'Escape') {
        const modal = document.getElementById('problemModal');
        if (modal.style.display === 'block') {
            modal.style.display = 'none';
        }
    }
});
