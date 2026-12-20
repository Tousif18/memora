# Memora

**Memora is being rebuilt** as an assistive-care companion prototype focused on helping older adults manage everyday routines while keeping caregivers involved only with the user's permission.

> **Development status:** Architecture and repository foundation. The new application is not yet implemented. The original Streamlit prototype is retained on the main branch while the rebuild is developed separately.

## Product direction

The planned experience brings together:
- Personal memory notes.
- Everyday reminders.
- Optional mood check-ins.
- An AI companion for general conversation and organising information.
- Consent-based caregiver access to selected updates.

Memora is not a medical device and is not intended to diagnose, treat, or replace professional care. Emergency-response functionality is not available unless a real notification workflow is implemented and verified.

## Proposed stack

- React, TypeScript, Vite, and Tailwind CSS.
- Python and FastAPI.
- Firebase Authentication and Cloud Firestore.
- Gemini through a backend service, never directly from browser code.
- pytest and Vitest/React Testing Library.

See [the architecture proposal](docs/architecture.md) for the initial design, privacy requirements, and delivery sequence.

## Repository branches

- main: original prototype, retained as a reference during the rebuild.
- rebuild/modern-architecture: new architecture and implementation work.

## Local development

Setup instructions will be added after the frontend and backend foundations are committed. Do not use the original prototype's startup instructions for the new application.

## Privacy and security

Memora may handle sensitive personal information. The rebuild is being designed around data minimisation, explicit consent, per-user ownership checks, scoped caregiver access, and clear deletion paths.

Do not add real personal data, voice recordings, local databases, API keys, or other secrets to this repository. The project is a prototype and must not be used as a substitute for clinical care or a dependable emergency service.
