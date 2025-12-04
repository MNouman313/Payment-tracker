# Payment Tracker - Educational Institute Payment Management System

A comprehensive web application for managing student records, payment tracking, and receipt generation for educational institutes.

## Features

- 📊 **Dashboard** - Overview of students, payments, and analytics
- 👨‍🎓 **Student Management** - Add, edit, delete students with class assignment
- 👨‍🏫 **Teacher Management** - Manage teachers with photo upload
- 📖 **Subject Management** - Configure subjects with automatic fee calculation
  - 9th & 10th Class: PKR 10,000 per subject
  - 11th & 12th Class: PKR 15,000 per subject
- 💳 **Payment Recording** - Record payments with unique receipt numbers
- 🧾 **Receipt Generation** - Professional receipts with teacher photo
- 👥 **Employee Tracking** - Track employee payments and extras
- 📈 **Reports** - Teacher and class-wise collection summaries

## Tech Stack

- **Backend**: FastAPI (Python)
- **Database**: SQLite with SQLAlchemy ORM
- **Frontend**: Jinja2 Templates, Vanilla CSS, JavaScript
- **PDF Generation**: ReportLab

## Local Development

### Prerequisites

- Python 3.10 or higher
- pip

### Installation

```bash
# Navigate to project directory
cd "Payment tracker"

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the application
uvicorn app.main:app --reload --port 8000
```

Visit `http://localhost:8000` in your browser.

## Deployment to Render

1. **Push to GitHub**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin YOUR_GITHUB_REPO_URL
   git push -u origin main
   ```

2. **Deploy on Render**
   - Go to [render.com](https://render.com)
   - Click "New" → "Web Service"
   - Connect your GitHub repository
   - Render will auto-detect the `render.yaml` configuration
   - Click "Create Web Service"

3. **Access Your App**
   - Your app will be available at `https://your-app-name.onrender.com`

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/students/` | GET, POST | List/Create students |
| `/api/teachers/` | GET, POST | List/Create teachers |
| `/api/subjects/` | GET, POST | List/Create subjects |
| `/api/payments/` | GET, POST | List/Create payments |
| `/api/employees/` | GET, POST | List/Create employees |
| `/api/dashboard/stats` | GET | Dashboard statistics |

## Project Structure

```
Payment tracker/
├── app/
│   ├── main.py              # FastAPI application
│   ├── database.py          # Database configuration
│   ├── models.py            # SQLAlchemy models
│   ├── schemas.py           # Pydantic schemas
│   ├── routes/              # API endpoints
│   ├── services/            # Business logic
│   ├── static/              # CSS, JS, uploads
│   └── templates/           # HTML templates
├── requirements.txt
├── render.yaml              # Render deployment config
└── README.md
```

## License

MIT License
