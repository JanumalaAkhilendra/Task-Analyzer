# 🎯 Smart Task Analyzer

A intelligent task prioritization system that helps you organize and prioritize your tasks based on multiple factors including urgency, importance, effort, and dependencies. Built with Django REST Framework backend and vanilla JavaScript frontend.

## 📋 Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Installation](#installation)
- [Usage](#usage)
- [API Documentation](#api-documentation)
- [Scoring Strategies](#scoring-strategies)
- [Project Structure](#project-structure)
- [Technologies Used](#technologies-used)
- [License](#license)

## ✨ Features

- **Smart Task Prioritization**: Automatically scores and ranks tasks based on multiple factors
- **Multiple Scoring Strategies**: Choose from 4 different prioritization strategies
- **Dependency Tracking**: Handles task dependencies and detects circular dependencies
- **Interactive Web Interface**: User-friendly frontend for adding and analyzing tasks
- **Bulk Task Import**: Support for JSON input to load multiple tasks at once
- **Top Suggestions**: Get personalized recommendations for the top 3 tasks to focus on
- **Detailed Explanations**: Understand why each task is prioritized the way it is
- **Real-time Analysis**: Instant task scoring and sorting

## 🏗️ Architecture

This project follows a **client-server architecture**:

- **Backend**: Django REST Framework API that handles task analysis and scoring
- **Frontend**: Vanilla JavaScript, HTML, and CSS for the user interface
- **Database**: SQLite (default Django database)

```
┌─────────────┐         HTTP/REST         ┌─────────────┐
│   Frontend  │ ────────────────────────> │   Backend   │
│  (Browser)  │ <──────────────────────── │   (Django)  │
└─────────────┘                            └─────────────┘
```

## 🚀 Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- A modern web browser

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd task-analyzer
```

### Step 2: Set Up Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### Step 3: Install Backend Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### Step 4: Run Database Migrations

```bash
python manage.py migrate
```

### Step 5: Start the Development Server

```bash
python manage.py runserver
```

The backend API will be available at `http://localhost:8000`

### Step 6: Open the Frontend

Open `frontend/index.html` in your web browser, or serve it using a local web server:

```bash
# Using Python's built-in server
cd frontend
python -m http.server 8080
```

Then navigate to `http://localhost:8080` in your browser.

**Note**: Make sure to update the `API_BASE_URL` in `frontend/scripts.js` if your backend is running on a different port.

## 📖 Usage

### Adding Tasks

1. **Single Task Form**: Fill in the form with:
   - Task Title
   - Due Date
   - Estimated Hours
   - Importance (1-10 scale)
   - Dependencies (optional, comma-separated task IDs)

2. **Bulk JSON Input**: Switch to the JSON tab and paste an array of tasks:
   ```json
   [
     {
       "id": 1,
       "title": "Fix login bug",
       "due_date": "2025-11-30",
       "estimated_hours": 3,
       "importance": 8,
       "dependencies": []
     }
   ]
   ```

### Analyzing Tasks

1. Add one or more tasks using either method
2. Select a scoring strategy from the dropdown
3. Click **"🚀 Analyze Tasks"** to get all tasks sorted by priority
4. Or click **"💡 Get Top 3 Suggestions"** for personalized recommendations

### Understanding Results

Each task card displays:
- **Priority Score**: Overall score (0-100)
- **Priority Level**: High, Medium, or Low
- **Explanation**: Human-readable reason for the priority
- **Factor Scores**: Breakdown of urgency, importance, effort, and dependency scores

## 🔌 API Documentation

### Base URL

```
http://localhost:8000/api
```

### Endpoints

#### 1. Analyze Tasks

Analyze and score a list of tasks, returning them sorted by priority.

**Endpoint**: `POST /api/tasks/analyze/`

**Request Body**:
```json
{
  "tasks": [
    {
      "id": 1,
      "title": "Fix login bug",
      "due_date": "2025-11-30",
      "estimated_hours": 3,
      "importance": 8,
      "dependencies": []
    }
  ],
  "strategy": "smart_balance"
}
```

**Response**:
```json
{
  "strategy": "smart_balance",
  "total_tasks": 1,
  "tasks": [
    {
      "id": 1,
      "title": "Fix login bug",
      "due_date": "2025-11-30",
      "estimated_hours": 3,
      "importance": 8,
      "dependencies": [],
      "priority_score": 75.5,
      "priority_level": "High",
      "explanation": "📅 Due in 5 days | ⭐ High importance (8/10) | ⚡ Quick win (3h)",
      "factor_scores": {
        "urgency": 7.5,
        "importance": 8,
        "effort": 7.5,
        "dependency": 3.0
      }
    }
  ]
}
```

#### 2. Get Task Suggestions

Get top N task suggestions with detailed explanations.

**Endpoint**: `POST /api/tasks/suggest/`

**Request Body**:
```json
{
  "tasks": [...],
  "strategy": "smart_balance",
  "limit": 3
}
```

**Response**:
```json
{
  "strategy": "smart_balance",
  "suggestion_count": 3,
  "message": "Here are your top 3 tasks to focus on today:",
  "suggestions": [...]
}
```

#### 3. Health Check

Check if the API is running.

**Endpoint**: `GET /api/health/`

**Response**:
```json
{
  "status": "healthy",
  "message": "Task Analyzer API is running"
}
```

## 🎯 Scoring Strategies

The system supports 4 different prioritization strategies:

### 1. Smart Balance (Default)
Balances all factors equally:
- **Urgency**: 35%
- **Importance**: 30%
- **Effort**: 20%
- **Dependency**: 15%

Best for: General task management

### 2. Fastest Wins
Prioritizes quick, low-effort tasks:
- **Urgency**: 20%
- **Importance**: 20%
- **Effort**: 50%
- **Dependency**: 10%

Best for: Building momentum with quick completions

### 3. High Impact
Focuses on high-importance tasks:
- **Urgency**: 15%
- **Importance**: 60%
- **Effort**: 10%
- **Dependency**: 15%

Best for: Strategic, high-value work

### 4. Deadline Driven
Prioritizes based on due dates:
- **Urgency**: 60%
- **Importance**: 20%
- **Effort**: 5%
- **Dependency**: 15%

Best for: Time-sensitive projects

## 📁 Project Structure

```
task-analyzer/
├── backend/
│   ├── manage.py
│   ├── requirements.txt
│   ├── db.sqlite3
│   ├── task_analyzer/          # Django project settings
│   │   ├── __init__.py
│   │   ├── settings.py
│   │   ├── urls.py
│   │   ├── wsgi.py
│   │   └── asgi.py
│   └── tasks/                   # Tasks app
│       ├── __init__.py
│       ├── models.py           # Task model
│       ├── views.py            # API views
│       ├── urls.py             # URL routing
│       ├── serializers.py      # Data serialization
│       ├── scoring.py          # Task scoring algorithm
│       ├── admin.py
│       ├── apps.py
│       └── migrations/         # Database migrations
├── frontend/
│   ├── index.html              # Main HTML file
│   ├── scripts.js              # Frontend JavaScript
│   └── styles.css              # Styling
├── venv/                       # Virtual environment
├── LICENSE                     # MIT License
└── README.md                   # This file
```

## 🛠️ Technologies Used

### Backend
- **Django 4.2.7**: Web framework
- **Django REST Framework 3.14.0**: API framework
- **django-cors-headers 4.3.0**: CORS handling
- **SQLite**: Database

### Frontend
- **HTML5**: Structure
- **CSS3**: Styling with modern design
- **Vanilla JavaScript**: No frameworks, pure JS

### Key Features
- RESTful API design
- JSON data exchange
- Responsive web design
- Dependency graph analysis
- Circular dependency detection

## 🔧 Development

### Running Tests

```bash
cd backend
python manage.py test
```

### Creating Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### Accessing Django Admin

```bash
python manage.py createsuperuser
python manage.py runserver
```

Then visit `http://localhost:8000/admin`

## 📝 Task Data Model

Each task requires:
- **title** (string): Task name/description
- **due_date** (date): When the task is due (YYYY-MM-DD format)
- **estimated_hours** (float): Estimated time to complete
- **importance** (integer): Importance rating (1-10 scale)
- **dependencies** (array of integers): List of task IDs this task depends on
- **id** (integer, optional): Unique identifier for the task

## 🐛 Troubleshooting

### CORS Errors
If you encounter CORS errors, ensure:
- `django-cors-headers` is installed
- `CORS_ALLOW_ALL_ORIGINS = True` in `settings.py` (for development)
- The frontend is accessing the correct API URL

### Database Issues
```bash
# Reset database (WARNING: Deletes all data)
rm backend/db.sqlite3
python manage.py migrate
```

### Port Already in Use
```bash
# Use a different port
python manage.py runserver 8001
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

Copyright (c) 2025 Janumala Akhilendra

## 👤 Author

**Janumala Akhilendra**

---

## 🤝 Contributing

Contributions, issues, and feature requests are welcome! Feel free to check the issues page.

## 📧 Support

For support, please open an issue in the repository or contact the maintainer.

---

**Made with ❤️ using Django and Vanilla JavaScript**

