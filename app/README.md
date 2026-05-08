# CropSense

A Flask-based web application for crop disease prediction using machine learning models.

## Setup

```bash
# Navigate to app directory
cd /media/hamza/Study/Work/FYPs/Arwindpal_Singh_FYP/CropSense/app

# Create virtual environment (optional but recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the app
python run.py
```

The app will start at `http://127.0.0.1:5000`

## Initialization

On first run, the app automatically:

- Creates SQLite database at `instance/cropsense.db`
- Seeds a default admin account: `admin` / `admin123`
- Registers all blueprints (auth, main, prediction, admin)

**Important:** Change the default admin password in production.

## Features

| Blueprint | Route | Purpose |
|-----------|-------|---------|
| `auth` | `/auth/*` | Login, signup |
| `main` | `/` | Landing page |
| `prediction` | `/predict` | ML model predictions |
| `admin` | `/admin/*` | User/model/prediction management |

## Tech Stack

- **Backend:** Flask, Flask-SQLAlchemy, Flask-Login, Flask-WTF
- **ML:** TensorFlow, Keras, OpenCV
- **Data:** NumPy, Pandas, scikit-learn, Matplotlib, Seaborn

## Project Structure

```
app/
├── app/
│   ├── static/          # CSS, JS, uploads
│   ├── templates/       # HTML templates
│   ├── auth/            # Authentication routes
│   ├── main/            # Main routes (landing)
│   ├── prediction/      # ML prediction routes
│   ├── admin/           # Admin panel routes
│   ├── models/          # Database models
│   └── extensions.py    # Flask extensions
├── config.py            # Configuration
├── run.py               # Entry point
└── requirements.txt     # Dependencies
```