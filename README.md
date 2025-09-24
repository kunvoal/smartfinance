# Financial Portfolio Manager

A full-stack financial portfolio management application built with Django and React.

## Tech Stack

### Backend
- Django
- Django REST Framework
- Celery
- Redis
- SQLite (development)

### Frontend
- React
- TypeScript
- Material-UI (MUI)
- Redux Toolkit
- Chart.js

## Setup

### Backend Setup
1. Create and activate virtual environment:
```bash
python -m venv venv
source venv/Scripts/activate  # Windows
source venv/bin/activate      # Unix/macOS
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run migrations:
```bash
python manage.py migrate
```

4. Create superuser:
```bash
python manage.py createsuperuser
```

5. Start development server:
```bash
python manage.py runserver
```

### Frontend Setup
1. Install dependencies:
```bash
cd frontend
npm install
```

2. Start development server:
```bash
npm start
```

### Additional Services
1. Redis (required for Celery):
- Install Redis Server
- Start Redis Server

2. Celery Worker:
```bash
celery -A portfolio_manager worker --pool=solo -l info
```

## Features
- Real-time portfolio tracking
- Asset allocation visualization
- Performance charts
- Transaction history
- Market data integration