
# Memora Backend

The Memora backend is a FastAPI application providing authenticated APIs for AI companion conversations, personal memory management, and everyday reminders.

## Technology

- Python 3.12+
- FastAPI
- Uvicorn
- Firebase Authentication
- Cloud Firestore REST API
- Google Gemini API
- pytest

## Requirements

- Python 3.12 or newer
- pip
- Firebase project for authentication
- Google Gemini API key for AI companion functionality
- Firebase service-account credentials for Firestore storage

## Setup (Windows PowerShell)

Run these commands from the repository root:

```powershell
py -3.12 -m venv .venv

.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip

python -m pip install -r backend/requirements.txt
```

Create your local environment file:

```powershell
Copy-Item backend/.env.example backend/.env

notepad backend/.env
```

Configure the required Firebase and Gemini settings in `backend/.env`.

Keep actual credentials and service-account JSON files outside Git.

## Storage configuration

The backend supports two storage modes:

- `memory`: Uses in-memory repositories. Data is not persistent across application restarts.
- `firestore`: Uses Cloud Firestore for persistent application data.

For Firestore, configure:

```dotenv
MEMORA_STORAGE_BACKEND=firestore
FIREBASE_PROJECT_ID=your-firebase-project-id
GOOGLE_APPLICATION_CREDENTIALS=absolute-path-to-service-account.json
```

The service-account JSON must remain outside the repository.

## Run the API

From the repository root:

```powershell
$env:PYTHONPATH = "backend"

.\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --reload
```

The API is normally available at:

- API: http://127.0.0.1:8000
- Interactive API documentation: http://127.0.0.1:8000/docs
- Health endpoint: http://127.0.0.1:8000/health

## Run tests

From the repository root:

```powershell
.\.venv\Scripts\python.exe -m pytest backend/tests -v
```

## Security notes

- Firebase ID tokens are verified by the backend.
- User data is scoped to authenticated Firebase user IDs.
- Development identity must not be enabled in production.
- Do not commit API keys, service-account credentials, personal information, or real user data.
- Memora is not a medical device or emergency-response service.
