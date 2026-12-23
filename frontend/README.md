
# Memora Frontend

The Memora frontend is a React and TypeScript application built with Vite. It provides the user interface for Firebase authentication, AI companion conversations, personal memory management, and everyday reminders.

## Technology

- React 18
- TypeScript
- Vite
- Tailwind CSS
- Firebase Authentication
- Lucide React
- Vitest
- React Testing Library

## Requirements

- Node.js
- npm

## Setup

Run these commands from the frontend directory:

```powershell
npm ci
```

## Environment configuration

Create a `.env.local` file inside the `frontend` directory.

```powershell
New-Item -Path .env.local -ItemType File -Force
notepad .env.local
```

Add the following variables using your Firebase project's web application configuration:

```dotenv
VITE_FIREBASE_API_KEY=your-firebase-api-key
VITE_FIREBASE_AUTH_DOMAIN=your-project.firebaseapp.com
VITE_FIREBASE_PROJECT_ID=your-firebase-project-id
VITE_FIREBASE_STORAGE_BUCKET=your-project.firebasestorage.app
VITE_FIREBASE_MESSAGING_SENDER_ID=your-messaging-sender-id
VITE_FIREBASE_APP_ID=your-firebase-app-id

VITE_API_BASE_URL=http://127.0.0.1:8000
```

Replace the placeholder values with your own Firebase configuration.

Never commit `.env.local` or expose credentials unnecessarily.

## Run the development server

From the frontend directory:

```powershell
npm run dev
```

Vite normally serves the application at:

http://localhost:5173

Make sure the backend API is running as well.

## Run tests

```powershell
npm test
```

## Create a production build

```powershell
npm run build
```

## Security notes

- Firebase Authentication handles user sign-in.
- Authenticated API requests use Firebase ID tokens.
- Frontend environment files are excluded from Git.
- Never store service-account credentials or backend API secrets in frontend code.
- Memora is not a medical device or emergency-response service.
