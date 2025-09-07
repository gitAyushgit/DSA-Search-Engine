# DSA Search Engine

A scalable and efficient search engine for Data Structures and Algorithms problems, delivering precise coding problem recommendations with sub-second response times.

## Features

- **2500+ LeetCode Problems**: Curated dataset with comprehensive problem information
- **TF-IDF Search Engine**: Optimized query relevance with sub-0.5 second response times
- **Full-Stack Platform**: Flask backend with modern web interface
- **Dynamic Scraping**: Automated data collection using Playwright and BeautifulSoup
- **Smart Ranking**: Intelligent problem recommendations based on user queries

## Project Structure

```
dsa-search-engine/
├── app/
│   ├── __init__.py
│   ├── routes.py
│   ├── models.py
│   └── search_engine.py
├── scraper/
│   ├── __init__.py
│   ├── leetcode_scraper.py
│   └── data_processor.py
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── main.js
├── templates/
│   ├── index.html
│   └── results.html
├── data/
│   └── problems.json
├── requirements.txt
├── config.py
├── run.py
└── README.md
```

## Installation

1. Clone the repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Install Playwright browsers:
   ```bash
   playwright install
   ```
4. Run the application:
   ```bash
   python run.py
   ```

## Usage

1. Start the application
2. Navigate to `http://localhost:5000`
3. Enter your search query (e.g., "binary tree", "dynamic programming", "array")
4. Get instant, relevant problem recommendations

## API Endpoints

- `GET /`: Main search interface
- `POST /api/search`: Search API endpoint
- `GET /api/problems`: Get all problems
- `GET /api/problems/<id>`: Get specific problem

## Performance

- **Response Time**: < 0.5 seconds for search queries
- **Dataset Size**: 2500+ LeetCode problems
- **Search Accuracy**: TF-IDF optimized relevance scoring

## Technologies Used

- **Backend**: Flask, Python
- **Web Scraping**: Playwright, BeautifulSoup
- **Search Engine**: TF-IDF, scikit-learn
- **Frontend**: HTML5, CSS3, JavaScript
- **Data Storage**: JSON, SQLite
