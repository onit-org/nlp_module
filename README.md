# Requirement-to-Service-Provider Matching Platform

A scalable Python FastAPI platform that intelligently matches user requirements with relevant service providers using advanced algorithms and scoring mechanisms.

## 🚀 Features

- **FastAPI Backend**: High-performance async API with automatic documentation
- **Intelligent Matching Algorithm**: Rule-based scoring system with configurable weights
- **SQLAlchemy ORM**: Flexible database support (PostgreSQL, SQLite)
- **Pydantic Models**: Type-safe data validation and serialization
- **Comprehensive Testing**: pytest-based test suite
- **Interactive Documentation**: Swagger UI and ReDoc integration

## 🏗️ Architecture

### Backend Components
- **FastAPI Application**: Async RESTful API with middleware and error handling
- **SQLAlchemy ORM**: Database abstraction layer with migration support
- **Matching Engine**: Core algorithm service with configurable scoring weights
- **Analytics Service**: Platform performance metrics and insights
- **Pydantic Schemas**: Request/response validation and serialization

### Database Support
- **PostgreSQL**: Production-ready relational database
- **SQLite**: Development and testing database
- **Alembic**: Database migration management

## 📊 Matching Algorithm

### Rule-Based Scoring System
```
Total Score = (Skill Match % × 0.6) + (Location Match × 0.2) + (Budget Compatibility × 0.2)
```

#### Scoring Components:
- **Skill Match (60%)**: Percentage of required skills matched + bonus for additional skills
- **Location Match (20%)**: Compatibility between required and provider location preferences
- **Budget Compatibility (20%)**: Alignment between project budget and provider rates

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- PostgreSQL (optional, SQLite works for development)

### Quick Start

1. **Clone and navigate to the project**:
   ```bash
   cd matching-platform
   ```

2. **Create virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**:
   ```bash
   cp env.example .env
   # Edit .env with your configuration (optional - defaults work for development)
   ```

5. **Seed the database with sample data**:
   ```bash
   python seed_database.py
   ```

6. **Run the application**:
   ```bash
   python run.py
   ```

7. **Access the platform**:
   - **API**: `http://localhost:8000`
   - **Interactive Documentation**: `http://localhost:8000/docs`
   - **Alternative Documentation**: `http://localhost:8000/redoc`

### Alternative: Automated Setup
```bash
# Run the setup script for automated installation
python setup.py
```

## 📚 API Documentation

### Interactive Documentation
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

### Key Endpoints

#### Requirements
- `GET /api/requirements` - List all requirements with pagination
- `POST /api/requirements` - Create a new requirement
- `GET /api/requirements/{id}` - Get specific requirement
- `PUT /api/requirements/{id}` - Update requirement
- `DELETE /api/requirements/{id}` - Delete requirement

#### Providers
- `GET /api/providers` - List all providers with filtering
- `POST /api/providers` - Create a new provider
- `GET /api/providers/{id}` - Get specific provider
- `PUT /api/providers/{id}` - Update provider
- `POST /api/providers/{id}/rate` - Rate a provider

#### Matching
- `GET /api/matching/{requirement_id}` - Get matches for a requirement
- `GET /api/matching/{requirement_id}/stats` - Get matching statistics
- `GET /api/analytics/overview` - Get platform analytics

## ✅ Current Status

The platform is **fully functional** and ready for use! Here's what's working:

- ✅ **API Server**: Running on `http://localhost:8000`
- ✅ **Database**: SQLite with sample data (8 providers, 7+ requirements)
- ✅ **Matching Algorithm**: Intelligent scoring system working perfectly
- ✅ **All Endpoints**: CRUD operations for requirements and providers
- ✅ **Interactive Documentation**: Swagger UI at `/docs`
- ✅ **Testing Suite**: Comprehensive tests passing (6/6)

### Recent Test Results
```
🎯 Test Results: 6/6 tests passed
🎉 All tests passed! The matching platform is working perfectly!
```

## 🎯 Usage Examples

### Creating a Requirement
```python
import requests

requirement_data = {
    "category": "Web Development",
    "skills_needed": ["React", "Node.js", "MongoDB"],
    "budget": 5000.0,
    "location": "Remote",
    "deadline": "2024-02-15T00:00:00Z",
    "description": "Build a full-stack web application",
    "priority": "High",
    "experience_level": "Senior",
    "created_by": "user123"
}

response = requests.post("http://localhost:8000/api/requirements", json=requirement_data)
requirement = response.json()
```

### Getting Matches
```python
# Get matches for a requirement
response = requests.get(f"http://localhost:8000/api/matching/{requirement_id}")
matches = response.json()

# Each match includes:
# - provider: Complete provider profile
# - score: Overall match score (0-1)
# - breakdown: Detailed scoring breakdown
```

### Using the Python Client
```python
from services.matching_engine import MatchingEngine
from database import get_db

# Initialize matching engine
matching_engine = MatchingEngine()

# Get database session
db = next(get_db())

# Find matches
matches = await matching_engine.find_matches(requirement, db, limit=10)
```

## 🧪 Testing

### Run Tests
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=services --cov-report=html

# Run specific test file
pytest tests/test_matching_engine.py -v
```

### Test Structure
- `tests/test_matching_engine.py` - Matching algorithm tests
- `test_api.py` - Comprehensive API endpoint tests
- `tests/test_models.py` - Database model tests (to be added)

### Quick Testing
```bash
# Run comprehensive API tests
python test_api.py

# Test specific functionality
python -c "
import requests
response = requests.get('http://localhost:8000/api/health')
print('API Status:', response.json())
"
```

## 🔧 Configuration

### Environment Variables
```env
# Server Configuration
HOST=0.0.0.0
PORT=8000
RELOAD=true
LOG_LEVEL=info

# Database Configuration
DATABASE_URL=sqlite:///./matching_platform.db
# For PostgreSQL: postgresql://user:pass@localhost/dbname

# Matching Engine Weights
DEFAULT_SKILL_MATCH_WEIGHT=0.6
DEFAULT_LOCATION_MATCH_WEIGHT=0.2
DEFAULT_BUDGET_COMPATIBILITY_WEIGHT=0.2
```

### Matching Weights Configuration
```python
# Update matching weights via API
import requests

weights = {
    "skill_match": 0.7,
    "location_match": 0.2,
    "budget_compatibility": 0.1
}

response = requests.put(
    "http://localhost:8000/api/matching/engine/weights",
    json=weights
)
```

## 📈 Performance & Scalability

### Database Optimization
- **Indexes**: Optimized for common query patterns
- **Connection Pooling**: Efficient database connection management
- **Query Optimization**: SQLAlchemy query optimization

### API Performance
- **Async Support**: FastAPI's async capabilities
- **Pagination**: All list endpoints support pagination
- **Caching**: Ready for Redis integration
- **Rate Limiting**: Configurable rate limiting

## 🚀 Deployment

### Production Setup
```bash
# Install production dependencies
pip install -r requirements.txt

# Set production environment
export NODE_ENV=production
export DATABASE_URL=postgresql://user:pass@localhost/dbname

# Run with Gunicorn
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### Docker Deployment
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["python", "run.py"]
```

## 🔮 Future Enhancements

### Phase 2: Enhanced Matching
- **TF-IDF Similarity**: Text-based skill matching
- **Machine Learning**: Historical success prediction
- **Advanced Filtering**: Multi-criteria optimization

### Phase 3: Advanced Features
- **Real-time Notifications**: WebSocket support
- **Advanced Analytics**: ML-powered insights
- **Integration APIs**: Third-party service integration

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes and add tests
4. Run tests: `pytest`
5. Commit your changes: `git commit -m "Add feature"`
6. Push to the branch: `git push origin feature-name`
7. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👥 Author

**Sricharan Reddy** - Initial implementation and architecture design

## 🔧 Troubleshooting

### Common Issues

**1. Port already in use**
```bash
# Kill process using port 8000
netstat -ano | findstr :8000
taskkill /PID <PID_NUMBER> /F
```

**2. Database connection issues**
```bash
# Delete and recreate database
rm matching_platform.db
python seed_database.py
```

**3. Dependencies not installing**
```bash
# Install without problematic packages
pip install fastapi uvicorn sqlalchemy pydantic python-multipart python-dotenv pytest httpx
```

**4. Test the API manually**
```bash
# Quick health check
curl http://localhost:8000/api/health
# Or in PowerShell:
Invoke-WebRequest -Uri "http://localhost:8000/api/health"
```

### Getting Help

1. **Check the logs**: Look at the terminal output when running `python run.py`
2. **Test the API**: Use `python test_api.py` for comprehensive testing
3. **Interactive docs**: Visit `http://localhost:8000/docs` for API exploration
4. **Review examples**: Check the usage examples in this README

## 📞 Support

For questions or support:
- Open an issue in the repository
- Check the API documentation at `/docs`
- Review the test cases for usage examples
- Run `python test_api.py` to verify everything is working

---

**Status**: Ready for Production | **Version**: 1.0 | **Last Updated**: October 2024
