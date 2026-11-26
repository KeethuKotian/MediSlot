# MediSlot: Multi-Tenant AI Clinic Appointment Booking Platform

MediSlot is an enterprise-grade, multi-tenant clinic appointment booking platform designed for healthcare practices. It combines a deterministic availability engine, 5-minute atomic slot holding, multi-tenant administrative portals, pluggable scheduling adapters, and an autonomous conversational AI booking assistant powered by Google GenAI.

---

## Key Highlights

- **Multi-Tenant Isolation**: Complete logical data partitioning by `clinic_id` with strict RBAC.
- **Deterministic Availability Engine**: Accurately computes availability across complex weekly shifts, lunch breaks, public holidays, doctor leaves, buffer times, and existing bookings.
- **5-Minute Atomic Slot Holds**: Transactional row-level locking (`SELECT ... FOR UPDATE`) prevents double bookings under high concurrency.
- **Pluggable Scheduling Adapters**:
  - MediSlot PostgreSQL Engine
  - Google Calendar OAuth 2.0 Adapter
  - Mock Clinic REST API Adapter (for existing EHR/practice management software)
- **Conversational AI Booking Assistant**: Powered by the official Google GenAI SDK (`google-genai`) with 16 strictly typed, backend-enforced function tools.
- **Phone OTP Verification**: Integrated with Twilio Verify, featuring an automatic Development Simulator fallback (`123456`).
- **Payments**: Razorpay integration with cryptographic HMAC-SHA256 signature verification.
- **Embeddable Chat Widget**: Lightweight, zero-dependency vanilla JS widget (`widget.js`) with isolated CSS for embedding on any third-party website.
- **Comprehensive Administration**:
  - Public marketing site (Home, Features, How It Works, For Clinics, About, Contact).
  - Clinic Admin Portal with an 8-step guided Onboarding Wizard.
  - Platform Admin Portal for global system oversight and clinic management.

---

## Architecture Overview

```text
                               ┌────────────────────────────────┐
                               │   External Patient Website     │
                               │  (Embeds widget.js via key)    │
                               └───────────────┬────────────────┘
                                               │
                                               ▼
┌───────────────────────────┐      ┌────────────────────────────┐
│   Public Marketing Site   │      │   Conversational AI Widget │
│    & Admin Web Portals    │◄────►│   (Slot Search, Holds, OTP)│
│  (React 18 + TS + Vite)   │      └───────────┬────────────────┘
└─────────────┬─────────────┘                  │
              │                                │
              ▼                                ▼
┌───────────────────────────────────────────────────────────────┐
│                    FastAPI Backend (v1 API)                   │
│   ├── Tenant Isolation Middleware & RBAC                      │
│   ├── Deterministic Availability & 5-Min Hold Engine         │
│   ├── Google GenAI Tool Dispatcher (16 Allowlisted Tools)     │
│   └── Pluggable Scheduling Adapters                           │
└───────────────────────────────┬───────────────────────────────┘
                                │
                                ▼
┌───────────────────────────────────────────────────────────────┐
│               PostgreSQL Database (Docker Engine)             │
│   ├── Clinics, Admins, Doctors, Schedules, Services           │
│   ├── Atomic Slot Holds (Row-Locked) & Confirmed Bookings     │
│   └── Audit Logs, Chat Sessions & Payment Transactions        │
└───────────────────────────────────────────────────────────────┘
```

---

## Quick Start Guide

### Prerequisites
- Docker Desktop (running)
- Python 3.12+
- Node.js v18+ & npm

### 1. Database Setup
The PostgreSQL database runs in Docker on port `5432`:
```bash
docker run -d --name medislot-postgres -e POSTGRES_USER=medislot -e POSTGRES_PASSWORD=medislot_secret_pwd -e POSTGRES_DB=medislot -p 5432:5432 postgres:16-alpine
```

Run database migrations and seed data:
```bash
cd backend
alembic upgrade head
python -m app.seed
```

### 2. Start the Backend API
```bash
cd backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
API Documentation will be available at: `http://localhost:8000/docs`

### 3. Start the Frontend Application
```bash
cd frontend
npm install
npm run dev
```
The web portal will open at: `http://localhost:5173`

### 4. Test the Embeddable Widget
Open `test-widget.html` in your browser, or start a local HTTP server:
```bash
python -m http.server 8080
```
Visit `http://localhost:8080/test-widget.html` to interact with the live AI booking widget.

---

## Seed Accounts & Demo Credentials

| Role | Email | Password | Portal URL |
| :--- | :--- | :--- | :--- |
| **Platform Admin** | `admin@medislot.com` | `AdminPassword123!` | `http://localhost:5173/platform/login` |
| **Clinic Admin (ABC Dental)** | `admin@abcdental.com` | `ClinicAdmin123!` | `http://localhost:5173/login` |
| **Clinic Admin (XYZ Medical)**| `admin@xyzmedical.com` | `ClinicAdmin123!` | `http://localhost:5173/login` |

### Demo Widget Keys
- **ABC Dental Clinic**: `mwk_abcdentaldemo1234567890abcdef`
- **XYZ Medical Clinic**: `mwk_xyzmedicaldemo9876543210fedcba`

---

## Automated Verification

Run the full automated test suite (8 tests covering auth, tenant isolation, concurrency holds, and the 26-step master lifecycle):

```bash
cd backend
python -m pytest -v
```

---

## Documentation Index

- [Architecture Guide](file:///d:/projects/MediSlot/docs/ARCHITECTURE.md) - System architecture, multi-tenant boundaries, and data flow.
- [Database Schema Reference](file:///d:/projects/MediSlot/docs/DATABASE.md) - Entity models, tables, indexes, and relationships.
- [REST API Reference](file:///d:/projects/MediSlot/docs/API.md) - Full endpoint catalog, request/response formats, error codes.
- [Setup & Deployment Guide](file:///d:/projects/MediSlot/docs/SETUP.md) - Step-by-step installation and production configuration.
- [Environment Variables Guide](file:///d:/projects/MediSlot/docs/ENVIRONMENT.md) - Complete documentation of every env var and key.
- [Integrations Guide](file:///d:/projects/MediSlot/docs/INTEGRATIONS.md) - Google Calendar, Twilio, Razorpay, and Mock Clinic specs.
- [Security & Tenant Isolation](file:///d:/projects/MediSlot/docs/SECURITY.md) - Argon2id, PyJWT, row-level locking, and injection defense.
- [Testing & Verification](file:///d:/projects/MediSlot/docs/TESTING.md) - Test suite structure and verification commands.
- [Implementation Status](file:///d:/projects/MediSlot/docs/IMPLEMENTATION_STATUS.md) - Feature-by-feature completion checklist.
