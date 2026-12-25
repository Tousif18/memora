# Memora

### An AI-Powered Daily Companion for Older Adults

Memora is an AI-powered daily companion designed to help older adults manage everyday routines, preserve personal memories, and access conversational support through a simple and accessible digital experience.

The platform combines AI-powered conversations, personal memory management, everyday reminders, and secure authentication. Its long-term vision also includes consent-based family involvement and multilingual, voice-first interactions.

> **Development status:** Functional MVP in progress. Firebase authentication, AI companion chat, personal memory management, reminder management, and Firestore persistence have been implemented. Additional features and production-readiness improvements are under development.

---

## About Memora

Memora aims to make everyday digital assistance more approachable for older adults.

The platform focuses on five core principles:

- **Simplicity:** An interface designed around everyday tasks and straightforward interactions.
- **Personalisation:** AI conversations and user-controlled personal memory.
- **Independence:** Helping users organise their daily routines.
- **Privacy:** Authenticated access and user-scoped data storage.
- **Family support:** A future consent-based approach to family and caregiver involvement.

## Core Features

| Feature | Description | Status |
|---|---|---|
| Firebase Authentication | Secure user registration and sign-in | Implemented |
| AI Companion | Conversational support powered by Google Gemini | Implemented |
| Personal Memories | Create, view, update, and delete personal notes | Implemented |
| Reminder Management | Create, complete, dismiss, and delete reminders | Implemented |
| Firestore Persistence | Persistent, user-scoped application data | Implemented |
| Mood Check-ins | Record and reflect on daily moods | Planned |
| Caregiver Access | Consent-based family invitations and permissions | Planned |
| Notifications | Browser and mobile reminder notifications | Not implemented |
| Voice Companion | Voice-based interaction | Planned |
| Multilingual Support | English, Bengali, Hindi, and more | Planned |

**Current limitation:** Reminders are managed within the application. External notification delivery is not currently implemented or guaranteed.

## Application Preview

Explore the main areas of Memora through screenshots of the running application.

### 1. Overview Dashboard

The overview brings reminders and saved memories together, giving users a simple starting point for their day.

<p align="center">
  <img src="docs/images/overview.webp" alt="Memora overview dashboard" width="100%">
</p>

### 2. Personal Memory Library

Users can keep meaningful details and personal notes in one place, then browse and revisit their saved memories.

<p align="center">
  <img src="docs/images/memories.webp" alt="Memora personal memory library" width="100%">
</p>

### 3. Reminder Management

The reminders area helps users organise their schedule and review pending, overdue, completed, and dismissed reminders.

<p align="center">
  <img src="docs/images/reminders.webp" alt="Memora reminder management" width="100%">
</p>

### 4. AI Companion

The companion supports ongoing conversations and can use relevant saved personal memories to make responses more contextual.

<p align="center">
  <img src="docs/images/ai-companion.webp" alt="Memora AI companion conversation" width="100%">
</p>

## Technology Stack

### Frontend
- React 18
- TypeScript
- Vite
- Tailwind CSS
- Firebase Authentication
- Lucide React
- Vitest
- React Testing Library

### Backend
- Python 3.12+
- FastAPI
- Uvicorn
- Firebase Authentication
- Cloud Firestore REST integration
- Google Gemini API
- pytest

### Infrastructure
- Firebase Authentication
- Cloud Firestore
- Git and GitHub

**Deployment status:** Local setup is documented. A hosted production deployment has not yet been verified.

## Architecture Overview

Memora follows a frontend-backend architecture.

```text
                 MEMORA PLATFORM

        +---------------------------+
        |       React Frontend      |
        |                           |
        | Authentication            |
        | AI Companion Interface    |
        | Personal Memories         |
        | Reminder Management       |
        +-------------+-------------+
                      |
                      | HTTP / REST API
                      |
        +-------------v-------------+
        |       FastAPI Backend     |
        |                           |
        | Authentication Validation |
        | Chat Services             |
        | Memory Services           |
        | Reminder Services         |
        +------+------+-------------+
               |      |
        +------v--+  +v----------------+
        | Firebase|  | Google Gemini   |
        | Auth    |  | AI API          |
        +---------+  +-----------------+
               |
        +------v----------------------+
        |       Cloud Firestore       |
        |                             |
        | User-scoped Application Data|
        +-----------------------------+
```

## Repository Structure

```text
memora/
|
|-- backend/
|   |-- app/
|   |   |-- api/
|   |   |-- core/
|   |   |-- repositories/
|   |   |-- schemas/
|   |   `-- services/
|   |
|   |-- tests/
|   |-- requirements.txt
|   `-- .env.example
|
|-- frontend/
|   |-- src/
|   |   |-- components/
|   |   |-- contexts/
|   |   `-- lib/
|   |
|   |-- package.json
|   `-- package-lock.json
|
|-- docs/
|   `-- architecture.md
|
`-- README.md
```

## Getting Started

Follow these instructions to run Memora locally.

### Prerequisites

- Python 3.12 or newer
- Node.js and npm
- A Firebase project
- Google Gemini API key
- Firebase service-account credentials when using Firestore storage

### 1. Clone the Repository

```powershell
git clone https://github.com/Tousif18/memora.git
cd memora
```

### 2. Backend Setup

Create a Python virtual environment:

```powershell
py -3.12 -m venv .venv
```

Activate it:

```powershell
.\\.venv\\Scripts\\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install --upgrade pip
python -m pip install -r backend/requirements.txt
```

Create the backend environment file:

```powershell
Copy-Item backend/.env.example backend/.env
notepad backend/.env
```

Configure the required application settings.

Important environment variables:

| Variable | Purpose |
|---|---|
| `MEMORA_ENVIRONMENT` | Application environment |
| `MEMORA_ALLOW_DEV_IDENTITY` | Development-only identity option |
| `FIREBASE_PROJECT_ID` | Firebase project identifier |
| `MEMORA_STORAGE_BACKEND` | `memory` or `firestore` |
| `GOOGLE_APPLICATION_CREDENTIALS` | Service-account JSON path for Firestore |
| `GEMINI_API_KEY` | Google Gemini API key |
| `GEMINI_MODEL` | Gemini model identifier |
| `MEMORA_CORS_ORIGINS` | Allowed frontend origins |

Keep actual credentials outside Git.

### 3. Start the Backend

From the repository root:

```powershell
$env:PYTHONPATH = "backend"

.\\.venv\\Scripts\\python.exe -m uvicorn app.main:app --app-dir backend --reload
```

Backend endpoints:

- API: http://127.0.0.1:8000
- API documentation: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

### 4. Frontend Setup

Open a separate terminal and navigate to the frontend directory:

```powershell
cd frontend
```

Install dependencies:

```powershell
npm ci
```

Create the frontend environment file:

```powershell
New-Item -Path .env.local -ItemType File -Force
notepad .env.local
```

Add your Firebase web application configuration:

```dotenv
VITE_FIREBASE_API_KEY=your-firebase-api-key
VITE_FIREBASE_AUTH_DOMAIN=your-project.firebaseapp.com
VITE_FIREBASE_PROJECT_ID=your-firebase-project-id
VITE_FIREBASE_STORAGE_BUCKET=your-project.firebasestorage.app
VITE_FIREBASE_MESSAGING_SENDER_ID=your-messaging-sender-id
VITE_FIREBASE_APP_ID=your-firebase-app-id

VITE_API_BASE_URL=http://127.0.0.1:8000
```

Replace the placeholder values with your actual Firebase configuration.

### 5. Start the Frontend

```powershell
npm run dev
```

Open:

http://localhost:5173

Ensure the backend is running in the other terminal.

---

## Testing

Memora includes automated backend and frontend tests.

### Backend Tests

Run from the repository root:

```powershell
.\\.venv\\Scripts\\python.exe -m pytest backend/tests -v
```

### Frontend Tests

Run from the frontend directory:

```powershell
npm test
```

### Production Build

```powershell
npm run build
```

---

## Security and Privacy

Security and user privacy are important parts of Memora's architecture.

- Firebase ID tokens are verified by the backend.
- Application data is scoped to authenticated Firebase user IDs.
- Caregiver access is intended to require explicit user consent.
- Service-account credentials and API keys must remain outside the repository.
- Environment files and generated files are excluded from Git.
- Sensitive personal information and real user data must never be committed.

### Important Scope Limitation

Memora is a daily companion and organisation platform, not a medical device.

It does not diagnose or treat medical conditions, replace professional care, or guarantee emergency assistance.

---

## Development Roadmap

### Phase 1 — Functional MVP
- [x] Firebase authentication
- [x] AI companion chat
- [x] Personal memory management
- [x] Reminder management
- [x] Firestore persistence
- [x] Core backend and frontend automated tests
- [ ] Mood check-ins
- [ ] Caregiver and family access
- [ ] Accessibility improvements
- [ ] Production-readiness review

### Phase 2 — Real-World Pilot
- [ ] Voice-based companion
- [ ] Multilingual experience
- [ ] Reminder notification delivery
- [ ] Daily companion experience
- [ ] Pilot deployment and user feedback

### Phase 3 — Scalable Platform
- [ ] Multi-tenant architecture
- [ ] Infrastructure and database scaling
- [ ] Advanced AI memory and agent workflows
- [ ] Production monitoring and reliability
- [ ] Business model and organisation partnerships

*Roadmap items are planned development goals, not claims of existing functionality.*

---

## Contributing

Memora is under active development.

Contributions, suggestions, and feedback are welcome. Please ensure that changes are tested and do not introduce privacy or security regressions.

## Documentation

- [Backend Documentation](backend/README.md)
- [Frontend Documentation](frontend/README.md)
- [Architecture Documentation](docs/architecture.md)

## Project Links

- **GitHub Repository:** https://github.com/Tousif18/memora

---

## Author

**Tousif Azim**

BSc Data Science | AI & Machine Learning Enthusiast

- GitHub: [@Tousif18](https://github.com/Tousif18)
- LinkedIn: [Tousif Azim](https://www.linkedin.com/in/tousifazim/)

---

<p align="center">
  Built with care to make everyday digital assistance more accessible.
</p>
