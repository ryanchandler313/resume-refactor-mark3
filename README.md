# Resume Refactor Mark 3

A comprehensive resume analysis tool that intelligently matches resumes against job descriptions, providing detailed scoring, skill gap analysis, and personalized recommendations. Built with modern web technologies and designed for scalability.

## 🏗️ Architecture

- **Backend**: Flask (Python) API server on port **2132**
- **Frontend**: SvelteKit application on port **3023**  
- **Database**: Neo4j Community Edition with APOC libraries (ports 7474/7687)
- **AI Integration**: Designed for Claude Sonnet 3.5 (currently using keyword matching)
- **File Processing**: PyPDF2 for PDF extraction, supports TXT files

## ✨ Features

### Current Implementation
- ✅ **File Upload**: Resume and job description upload (PDF, TXT formats)
- ✅ **Text Extraction**: PDF parsing with PyPDF2, UTF-8 text file support
- ✅ **Data Storage**: In-memory storage for development (ready for Neo4j integration)
- ✅ **Smart Comparison**: Keyword-based skills matching algorithm
- ✅ **Visual Analytics**: Match scores, skill gaps, and recommendations
- ✅ **Responsive UI**: Clean, professional interface with real-time updates

### Planned Features  
- 🔄 **AI Processing**: Claude API integration for advanced resume parsing
- 🔄 **Neo4j Integration**: Graph database for relationship mapping
- 🔄 **DOCX Support**: Microsoft Word document processing
- 🔄 **User Authentication**: Multi-user support with data persistence
- 🔄 **Advanced Analytics**: Detailed gap analysis and improvement suggestions

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+
- Docker (for Neo4j)
- Modern web browser

### Installation

1. **Clone and Setup**
   ```bash
   git clone <repository>
   cd resume-refactor-mark3
   ```

2. **Backend Setup**
   ```bash
   cd backend
   pip install flask flask-cors PyPDF2
   python flask_main.py
   ```

3. **Frontend Setup** (in new terminal)
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

4. **Database Setup** (optional, for Neo4j features)
   ```bash
   docker-compose up -d
   ```

### Access Points
- **Frontend UI**: http://localhost:3023
- **Backend API**: http://localhost:2132
- **Neo4j Browser**: http://localhost:7474 (when running)

## 📁 Project Structure

```
resume-refactor-mark3/
├── backend/
│   ├── flask_main.py          # Main Flask application
│   ├── main.py               # Original FastAPI version (archived)
│   ├── simple_main.py        # Simplified version
│   ├── models.py             # Pydantic data models
│   ├── database.py           # Neo4j integration
│   ├── llm_service.py        # Claude API service
│   └── requirements.txt      # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── routes/
│   │   │   ├── +layout.svelte    # Main layout component
│   │   │   ├── +page.svelte      # Home/upload page
│   │   │   ├── compare/          # Comparison functionality
│   │   │   ├── resumes/          # Resume management
│   │   │   └── jobs/             # Job description management
│   │   ├── app.html              # HTML template
│   │   └── app.css               # Global styles
│   ├── package.json              # Node.js dependencies
│   └── vite.config.ts            # Vite configuration
├── config/
│   └── config.json               # Environment configuration
├── json_structures/
│   ├── resume_template.json      # Resume data schema
│   └── job_description_template.json # Job schema
├── prompts/
│   ├── resume_parsing.txt        # LLM prompt for resume processing
│   ├── job_parsing.txt          # LLM prompt for job processing
│   └── comparison.txt           # LLM prompt for comparison
├── docker-compose.yml            # Neo4j container setup
└── README.md                     # This file
```

## 🔧 API Endpoints

### File Upload
- `POST /upload/resume` - Upload resume file (PDF/TXT)
- `POST /upload/job` - Upload job description file (PDF/TXT)

### Data Retrieval
- `GET /resumes` - List all uploaded resumes
- `GET /jobs` - List all uploaded job descriptions
- `GET /health` - Health check endpoint

### Analysis
- `POST /compare/{resume_id}/{job_id}` - Compare resume against job description

### Request/Response Examples

**Upload Resume:**
```bash
curl -X POST -F "file=@resume.pdf" http://localhost:2132/upload/resume
```

**Response:**
```json
{
  "resume_id": "uuid-string",
  "structured_data": {
    "id": "uuid-string",
    "filename": "resume.pdf",
    "text_content": "extracted text preview...",
    "created_at": "2025-09-20T13:00:00Z",
    "status": "processed"
  }
}
```

**Compare Documents:**
```bash
curl -X POST http://localhost:2132/compare/resume-id/job-id
```

**Response:**
```json
{
  "comparison": {
    "comparison_id": "uuid-string",
    "match_score": {
      "overall_score": 85.5,
      "technical_skills_score": 90.0,
      "experience_score": 80.0
    },
    "matching_skills": ["Python", "JavaScript"],
    "missing_skills": ["AWS", "Docker"],
    "recommendations": ["Highlight Python experience..."]
  }
}
```

## 🛠️ Development Guide

### Adding New File Types

1. **Update Backend Parser** (`flask_main.py`):
   ```python
   def extract_text_from_file(file_content, filename):
       if filename.lower().endswith('.docx'):
           # Add DOCX processing logic
           return process_docx(file_content)
   ```

2. **Update Frontend** (`+page.svelte`):
   ```html
   <input type="file" accept=".pdf,.docx,.txt,.your-format" />
   ```

### Integrating Claude API

1. **Update Configuration** (`config/config.json`):
   ```json
   {
     "anthropic": {
       "api_key": "your-api-key"
     }
   }
   ```

2. **Implement LLM Service** (`llm_service.py`):
   ```python
   async def process_resume(self, text):
       # Use prompts/resume_parsing.txt
       # Call Claude API
       # Return structured data
   ```

### Database Integration

1. **Start Neo4j**:
   ```bash
   docker-compose up -d
   ```

2. **Update Storage** (`flask_main.py`):
   ```python
   # Replace in-memory storage with Neo4j calls
   from database import Neo4jConnection
   ```

### Frontend Component Development

**File Structure:**
- `src/routes/` - Page components
- `src/lib/` - Reusable components  
- `src/routes/+layout.svelte` - Global layout

**Adding New Pages:**
```bash
mkdir src/routes/new-page
touch src/routes/new-page/+page.svelte
```

## 🔍 Debugging

### Backend Issues
```bash
# Check server status
curl http://localhost:2132/health

# View logs
python flask_main.py  # Check console output

# Test specific endpoints
curl -X GET http://localhost:2132/resumes
```

### Frontend Issues
```bash
# Check development server
curl http://localhost:3023

# View browser console
# Open DevTools → Console tab

# Check network requests
# Open DevTools → Network tab
```

### Common Issues

1. **CORS Errors**: Ensure Flask-CORS is properly configured
2. **File Upload Fails**: Check file size limits and supported formats
3. **Port Conflicts**: Verify ports 2132 and 3023 are available
4. **PDF Processing**: Ensure PyPDF2 is installed correctly

## 🔒 Security Considerations

- **File Validation**: Only accept specified file types
- **Size Limits**: Implement file size restrictions
- **Input Sanitization**: Validate all user inputs
- **API Keys**: Store securely, never commit to version control
- **CORS**: Configure appropriately for production

## 📊 Performance

- **File Processing**: ~100-500ms for typical resume PDFs
- **Memory Usage**: Stores documents in memory (implement persistence for production)
- **Concurrency**: Flask development server (use Gunicorn for production)

## 🚀 Production Deployment

1. **Backend**: Use Gunicorn WSGI server
2. **Frontend**: Build with `npm run build`
3. **Database**: Persistent Neo4j installation
4. **Reverse Proxy**: Nginx for serving static files
5. **SSL**: Configure HTTPS certificates
6. **Environment**: Use environment variables for configuration

## 🤝 Contributing

1. Fork the repository
2. Create feature branch: `git checkout -b feature-name`
3. Make changes and test thoroughly
4. Commit: `git commit -m "Add feature description"`
5. Push: `git push origin feature-name`
6. Create pull request

## 📝 License

This project is available for educational and development purposes.

---

**Development Status**: Active development, ready for extension and enhancement.

**Last Updated**: September 2025