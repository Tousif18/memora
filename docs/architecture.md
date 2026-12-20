# Memora — Architecture Proposal

**Status:** Initial proposal for the rebuild branch  
**Product category:** Assistive-care companion prototype  
**Primary goal:** Help an older adult maintain a simple daily routine and let an explicitly authorised caregiver view selected updates.

## 1. Product principles

1. Dignity and independence: the older adult remains the primary user.
2. Consent and transparency: explain what is stored and what a caregiver can see.
3. Least privilege: each user can access only their own records; caregiver access must be explicitly granted and revocable.
4. Honest capabilities: do not claim that an emergency service or caregiver has been contacted unless a real, tested delivery integration confirms it.
5. Safe AI: AI may help with conversation and organising notes, but must not diagnose, prescribe, or make high-stakes care decisions.
6. Reliability before features: reminders, permissions, error handling, and tests take priority over decorative features.

## 2. Proposed technology

- Frontend: React + TypeScript + Vite + Tailwind CSS.
- API: Python + FastAPI.
- Identity: Firebase Authentication.
- Data: Cloud Firestore, with security rules and server-side authorisation.
- AI: Gemini called from the backend; API credentials must never be shipped to the browser.
- Testing: pytest for the API and Vitest/React Testing Library for the frontend.
- Deployment: choose providers after the local MVP and security model are validated.

This is a proposed baseline, not a claim that any cloud service or notification integration is already configured.

## 3. MVP scope

### Included in the first usable version

- Sign-in and sign-out.
- Personal profile and basic preferences.
- Companion chat with clear AI limitations.
- Memory notes: create, view, edit, and delete.
- Reminders: create, list, complete, and dismiss.
- Mood check-ins: user-entered, optional, and private by default.
- Caregiver invitation and consent-based access to specifically selected information.
- Accessible, responsive interface with clear text, large controls, and keyboard support.

### Deferred until the foundation is proven

- Voice input and spoken responses.
- Push, email, or SMS notifications.
- Emergency-contact workflows.
- Automated daily summaries.
- Advanced analytics and integrations.

These features require separate privacy, reliability, and failure-mode reviews before implementation.

## 4. Initial service boundaries

- auth: verifies Firebase ID tokens and identifies the signed-in user.
- profiles: manages the user's own profile and preferences.
- memories: CRUD operations for personal memory notes.
- reminders: CRUD and completion state; delivery scheduling is a later, separately tested capability.
- mood: stores optional self-reported check-ins.
- caregivers: invitation, consent, access scope, revocation, and audit events.
- assistant: calls the AI provider from the server and applies safety boundaries.

The browser must not be trusted to decide which user's records can be accessed. The API must derive identity from a verified token and enforce ownership on every relevant operation.

## 5. Data ownership and access model

Every personal record must include an owner identifier. Caregiver access must be represented as an explicit relationship with:
- the older adult's user ID;
- the caregiver's user ID;
- the granted data scopes;
- invitation/acceptance state;
- creation and revocation timestamps.

Default caregiver access is **none**. Revocation must take effect on subsequent API requests. Do not expose private chat content or memory notes to caregivers by default.

## 6. Safety and privacy requirements

- Never commit databases, recordings, credentials, tokens, or real user data.
- Keep secrets in environment variables or a managed secret store.
- Validate and limit user input; handle provider timeouts and errors.
- Do not store voice recordings by default. If voice is added, obtain clear consent and document retention/deletion.
- Do not present mood trends as clinical assessments.
- An SOS screen must clearly distinguish a local record from a successfully delivered alert.
- Provide deletion paths for user-created data.
- Log security-relevant events without logging sensitive message or health content.

## 7. Delivery sequence

1. Repository hygiene and history cleanup.
2. Agree on requirements, data model, and API contracts.
3. Create backend and frontend skeletons with automated tests.
4. Implement authentication and ownership enforcement.
5. Implement memories, reminders, and mood check-ins.
6. Implement the assistant behind the API.
7. Add caregiver consent and scoped access.
8. Accessibility, security, and failure-mode testing.
9. Add optional voice and notification integrations only after review.
10. Document deployment and verify the live system before describing it as deployed.

## 8. Definition of done

A feature is not complete merely because its screen exists. It must have:
- a documented user flow;
- server-side validation and authorisation where applicable;
- loading, empty, success, and error states;
- automated tests for normal and unauthorised access;
- no secrets or real personal data in the repository;
- accurate documentation of what works and what does not.
