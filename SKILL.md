# MEDISLOT — FINAL MASTER BUILD SPECIFICATION
## Complete Multi-Tenant AI-Powered Clinic Appointment Booking Platform

You are acting as the principal software architect, senior full-stack engineer, AI engineer, database engineer, security engineer, and QA engineer responsible for building MediSlot.

Your task is to build a complete, functional, production-oriented, multi-tenant AI-powered clinic appointment booking platform.

This is not a chatbot prototype, a static dashboard, or a collection of disconnected pages.

It must be a complete application in which clinics can register themselves, configure their operations, connect their scheduling systems, embed an AI booking assistant on their websites, receive appointments, and manage patients and bookings.

Patients must be able to interact naturally with the AI assistant and complete the appointment-booking process.

The system must work for multiple independent clinics using one shared application and booking engine.

---

# PART 1 — PRODUCT VISION

## 1.1 What is MediSlot?

MediSlot is an AI-powered appointment booking platform for clinics.

Instead of patients navigating complicated booking forms, they interact with an AI assistant embedded on the clinic's website.

Example:

Patient:
"I want to book a dental appointment tomorrow."

AI:
"Certainly! Are you looking for a general dental consultation or a specific treatment?"

Patient:
"General consultation."

AI:
"We have Dr. Sharma and Dr. Meera available. Do you have a preference?"

Patient:
"Dr. Meera."

AI:
"Here are the available appointments for tomorrow:
- 10:00 AM
- 11:30 AM
- 2:00 PM"

Patient:
"11:30."

AI:
"Great. May I have your name and phone number to reserve this appointment?"

The system verifies the patient, reserves the slot, processes payment if required, and confirms the appointment.

The AI must use actual clinic data and actual backend availability.

It must never invent doctors, services, prices, appointment slots, or booking confirmations.

## 1.2 Main objectives

1. Make appointment booking conversational.
2. Allow clinics to independently register and manage their accounts.
3. Support multiple clinics with strict tenant isolation.
4. Integrate with existing clinic scheduling systems.
5. Provide an intelligent AI assistant using Gemini.
6. Provide a complete clinic administration portal.
7. Provide a MediSlot platform administration portal.
8. Support secure patient verification and appointment management.
9. Make it easy for clinics to embed the assistant on their websites.
10. Maintain a modular architecture that supports additional integrations.

---

# PART 2 — TECHNOLOGY STACK

Use the following stack unless the existing project already has a working equivalent. Do not introduce unnecessary technologies.

## 2.1 Frontend

- React
- TypeScript
- Vite
- Tailwind CSS
- React Router
- TanStack Query
- Axios
- React Hook Form
- Zod
- Lucide React
- Recharts
- Sonner
- date-fns

Use a reusable component architecture.

The frontend must be responsive and work on desktop, tablet, and mobile.

## 2.2 Backend

- Python 3.11+
- FastAPI
- Pydantic v2
- SQLAlchemy 2.x
- Alembic
- PostgreSQL
- psycopg
- Uvicorn

Use clean separation between:

- API routes
- Authentication
- Business logic
- Database models
- Schemas
- AI services
- Integration adapters
- Background tasks
- Utilities

## 2.3 AI

Use Google's current supported Python SDK:

`google-genai`

Use:

- Gemini API
- Gemini function calling
- Structured tool definitions
- Backend-controlled tool execution
- Local validation of model-generated arguments

Do not use deprecated Google Generative AI SDK packages.

Keep the Gemini model configurable through environment variables. Use a currently available model that supports the required function-calling capabilities.

## 2.4 External services

Integrate:

- Google Calendar API
- Twilio Verify
- Razorpay
- Custom clinic REST APIs
- Optional email provider
- Optional object storage for uploaded images

Use proper adapters and service abstractions.

Do not hardcode API credentials.

## 2.5 Development environment

The application must support local development.

Provide:

- Backend startup instructions
- Frontend startup instructions
- Database setup
- Migration commands
- Seed scripts
- Environment configuration
- Test commands

Use Docker Compose for PostgreSQL if appropriate.

Inspect the existing environment before changing it.

Never overwrite an existing `.env` file or print its secrets.

Create or update `.env.example` without real credentials.

---

# PART 3 — APPLICATION ARCHITECTURE

Build three main experiences.

## 3.1 Public MediSlot website

This is the public-facing marketing and registration website.

Pages:

1. Home
2. Features
3. How It Works
4. For Clinics
5. About
6. Contact
7. Clinic Registration
8. Clinic Login

The home page should explain how patients can book appointments through AI and how clinics can use MediSlot.

Primary CTA:

**Register Your Clinic**

Secondary CTA:

**Clinic Login**

Do not make the public website look like an internal admin dashboard.

## 3.2 Clinic portal

Every registered clinic receives its own secure administration portal.

Features:

- Dashboard
- Appointments
- Doctors
- Services
- Schedules
- Patients
- Integrations
- Chatbot configuration
- Widget installation
- Clinic settings
- Profile management

All data must be scoped to the authenticated clinic.

## 3.3 Platform administrator portal

Create a separate platform-level administrator portal.

The platform administrator can:

- View all registered clinics.
- Search and filter clinics.
- View registration information.
- View onboarding progress.
- Activate clinics.
- Suspend clinics.
- Deactivate clinics.
- View basic platform statistics.
- Monitor integration health.
- View system-level operational information.

Platform administrators and clinic administrators must have separate roles, authentication policies, and permissions.

Do not provide public platform administrator registration.

Create the initial platform administrator through a secure seed or setup process.

Never hardcode production administrator credentials.

---

# PART 4 — SELF-SERVICE CLINIC REGISTRATION

This is a mandatory core feature.

A clinic must be able to join MediSlot without manually contacting a developer or modifying the database.

## 4.1 Registration page

Fields:

- Clinic name
- Clinic type
- Administrator name
- Business email
- Phone number
- Password
- Confirm password
- Address
- City
- State
- Country
- Timezone
- Terms and privacy acceptance

Validate fields on both frontend and backend.

## 4.2 Registration process

When a clinic registers:

1. Validate the submitted information.
2. Check for duplicate clinic identifiers and administrator accounts according to the chosen uniqueness policy.
3. Securely hash the password.
4. Create the clinic tenant.
5. Create its first clinic administrator.
6. Generate a unique clinic slug.
7. Generate a unique public widget key.
8. Set account status appropriately.
9. Set onboarding status to INCOMPLETE.
10. Create default clinic configuration records.
11. Start the verification process.
12. Redirect to onboarding after successful verification.

Use database transactions so partial registration does not leave orphaned records.

Use Argon2id or an appropriately configured secure password-hashing implementation.

## 4.3 Verification

Support email or phone verification through configured providers.

If Twilio or an email provider is unavailable, use a clearly labelled development-only verification mode.

Never tell a user an OTP or email was sent if no provider actually delivered it.

Add:

- OTP expiration
- Resend cooldown
- Attempt limits
- Rate limiting
- Verification status
- Secure OTP handling

Do not store plaintext OTP values.

## 4.4 Clinic authentication

Implement:

- Login
- Logout
- Current administrator
- Token/session refresh where applicable
- Password hashing
- Password reset
- Protected routes
- Account status checks

Use secure cookies or a carefully designed token strategy.

Never store administrator credentials in frontend source code.

---

# PART 5 — CLINIC ONBOARDING WIZARD

After registration, show a guided onboarding wizard.

Persist progress in the database.

Allow administrators to leave and resume onboarding.

Display:

- Current step
- Completed steps
- Incomplete steps
- Validation errors
- Save and continue
- Back navigation
- Progress indicator

## Step 1: Clinic profile

Allow configuration of:

- Clinic name
- Description
- Clinic type
- Logo
- Address
- Contact number
- Email
- Website
- Timezone
- Other relevant clinic information

## Step 2: Doctors

Allow the clinic to create multiple doctors.

Fields:

- Full name
- Specialization
- Qualification
- Experience
- Biography
- Profile image
- Contact details where appropriate
- Active/inactive status

Support:

- Add
- Edit
- Deactivate
- View details

Do not permanently delete doctors who have historical appointments unless the operation is safe and permitted.

## Step 3: Services

Allow clinics to configure services.

Examples:

- General consultation
- Dental consultation
- Follow-up
- Specialist consultation
- Health checkup

Each service must have:

- Name
- Description
- Fee
- Duration
- Active status

Allow doctors to be associated with the services they provide.

## Step 4: Schedules

Configure:

- Working days
- Opening times
- Closing times
- Break periods
- Appointment duration
- Doctor-specific schedules
- Holidays
- Doctor-specific time off

Support different schedules for different doctors.

Validate:

- Invalid time ranges
- Overlapping shifts
- Breaks outside working hours
- Invalid appointment durations
- Past dates
- Doctor availability conflicts

## Step 5: Scheduling integration

Provide three choices.

### A. MediSlot-managed scheduling

MediSlot stores schedules and manages availability using PostgreSQL.

### B. Google Calendar

Allow administrators to connect Google Calendar using OAuth.

Support:

- OAuth authorization
- Secure token storage
- Token refresh
- Calendar selection
- Doctor-to-calendar mapping
- Connection status
- Integration health checks

Google Calendar requires OAuth authorization. Do not treat an API key as sufficient for private clinic calendars.

### C. External clinic API

Allow a clinic to connect an existing appointment system using the common adapter interface defined later in this specification.

Show the connection status only after successful validation.

## Step 6: Chatbot configuration

Allow clinics to customize:

- Assistant name
- Welcome message
- Theme color
- Logo
- Display position
- Available services
- Basic appearance

Provide a live chatbot preview.

## Step 7: Website installation

Generate a unique widget embed code.

Example structure:

`<div id="medislot-widget" data-widget-key="PUBLIC_WIDGET_KEY"></div>`
`<script src="CONFIGURED_WIDGET_SCRIPT_URL"></script>`

Use the real configured frontend/widget URL.

Do not leave fake URLs in the implementation.

The public widget key must identify the clinic but must not grant administrative permissions.

Provide:

- Copy embed code
- Installation instructions
- Widget preview
- Widget enable/disable control
- Widget regeneration with safe key rotation

## Step 8: Review and completion

Show a complete summary.

Allow the administrator to return to incomplete steps.

Once mandatory configuration is complete, mark onboarding as COMPLETED.

The clinic should then be able to receive bookings.

A clinic using MediSlot-managed scheduling must not be forced to connect Google Calendar.

---

# PART 6 — CLINIC ADMIN DASHBOARD

Create a professional clinic administration interface.

## 6.1 Overview

Show:

- Today's appointments
- Upcoming appointments
- Completed appointments
- Cancelled appointments
- Pending appointments
- Total patients
- Appointment trends
- Doctor-wise appointment statistics
- Service-wise booking statistics

All statistics must come from actual database queries.

Do not use hardcoded dashboard numbers.

## 6.2 Appointment management

Provide:

- Appointment list
- Appointment details
- Search
- Filters
- Date range
- Doctor filter
- Service filter
- Status filter

Appointment statuses should be controlled through a defined state machine, such as:

- HOLD
- PENDING_VERIFICATION
- PENDING_PAYMENT
- CONFIRMED
- COMPLETED
- CANCELLED
- EXPIRED
- NO_SHOW

Do not allow arbitrary status changes that violate the booking workflow.

## 6.3 Doctor management

Allow:

- Add doctor
- Edit doctor
- Deactivate doctor
- Configure doctor services
- Configure doctor availability
- View doctor appointments

## 6.4 Service management

Allow:

- Add service
- Edit service
- Change fee
- Change duration
- Associate doctors
- Activate/deactivate service

Historical appointments must retain their original service and fee snapshots.

## 6.5 Patient management

Show clinic-scoped patient records.

Support:

- Patient search
- Patient details
- Appointment history
- Contact information
- Relevant booking information

Restrict sensitive information to authorized clinic users.

Do not expose one clinic's patients to another clinic.

## 6.6 Schedule management

Provide an understandable weekly schedule editor.

Support:

- Doctor-specific schedules
- Breaks
- Holidays
- Time off
- Schedule exceptions

## 6.7 Integrations

Show:

- Connected provider
- Connection status
- Last successful sync
- Error state
- Reconnect action
- Test connection

Do not display credentials.

## 6.8 Clinic settings

Manage:

- Clinic profile
- Branding
- Timezone
- Contact information
- Widget configuration
- Booking rules
- Cancellation rules
- Payment settings
- Notification preferences

---

# PART 7 — PATIENT-FACING CHATBOT

The chatbot is the main MediSlot product experience.

Build it as an embeddable widget that can be installed on different clinic websites.

## 7.1 Widget functionality

Include:

- Floating chat launcher
- Expandable chat window
- Welcome message
- Conversation history within the session
- Typing indicator
- Error states
- Suggested prompts
- Doctor and service selection
- Available slot selection
- Patient details collection
- OTP verification
- Payment interface where required
- Booking confirmation
- Appointment reference

The widget must be responsive.

Support multiple clinic themes.

## 7.2 Tenant resolution

The widget sends its public widget key to the backend.

The backend resolves the correct clinic.

Never trust an arbitrary clinic ID supplied by the browser.

The resolved clinic context must be applied to every subsequent operation.

## 7.3 Conversation handling

Maintain conversation state on the backend.

Support:

- New conversation
- Existing session
- Session expiration
- Conversation history
- Booking intent
- Booking state
- Error recovery

Do not rely entirely on the model's conversation memory for critical booking state.

Persist the booking workflow state separately.

## 7.4 AI conversation behavior

The assistant must:

- Understand natural language.
- Ask clarifying questions.
- Identify booking intent.
- Recommend relevant services.
- Search actual doctors.
- Retrieve actual availability.
- Explain clinic information.
- Help patients select a slot.
- Collect necessary information.
- Guide patients through verification and payment.
- Explain successful or unsuccessful bookings accurately.

It must never:

- Invent doctors.
- Invent service prices.
- Invent available slots.
- Invent appointment IDs.
- Claim a payment succeeded without verification.
- Claim a booking succeeded without backend confirmation.
- Access another clinic's data.
- Provide a medical diagnosis.

For medical symptoms, provide only appropriate administrative guidance and encourage the patient to contact the clinic or emergency services when urgent.

The chatbot is an appointment assistant, not a substitute for a medical professional.

---

# PART 8 — GEMINI FUNCTION-CALLING ARCHITECTURE

This is a critical architectural requirement.

Gemini must not directly execute Python, SQL, or external API requests.

Use the following process:

1. Patient sends a message.
2. FastAPI retrieves the correct clinic and conversation context.
3. Gemini receives the message and available tool definitions.
4. Gemini returns either a normal response or a function call with arguments.
5. FastAPI validates the function name and arguments.
6. FastAPI executes an allowlisted backend function.
7. The backend checks tenant ownership and business rules.
8. The tool result is returned to Gemini.
9. Gemini generates the patient-facing response.

The backend is always responsible for execution and authorization.

## 8.1 Required function tools

Implement suitable tool definitions for:

### Clinic information

- get_clinic_info
- get_clinic_hours
- get_clinic_contact

### Doctors and services

- search_doctors
- get_doctor_details
- get_services
- get_doctor_services

### Availability

- get_available_slots
- get_doctor_availability

### Booking

- hold_slot
- release_slot
- request_patient_otp
- verify_patient_otp
- find_or_create_patient
- create_payment_order
- confirm_booking

### Appointment management

- get_patient_appointments
- cancel_booking
- reschedule_booking

Only expose tools appropriate to the current booking state and patient permissions.

Do not expose administrative tools to patients.

## 8.2 Tool validation

Validate:

- Tool name
- Required parameters
- Parameter types
- Date formats
- Clinic ownership
- Doctor ownership
- Service ownership
- Patient identity
- Booking state
- Permission
- Idempotency where applicable

Never allow Gemini to supply an arbitrary database identifier without backend verification.

For ambiguous doctor or service names, return matching options and ask the patient to choose.

---

# PART 9 — CLINIC ADAPTER ARCHITECTURE

Different clinics use different scheduling systems.

MediSlot must not depend on one specific clinic's API.

Build a common adapter interface.

Define operations equivalent to:

- get_clinic_information
- list_doctors
- list_services
- get_availability
- create_booking
- get_booking
- cancel_booking
- reschedule_booking
- check_connection

Implement the following adapters.

## 9.1 MediSlot database adapter

Uses PostgreSQL schedules and the MediSlot booking engine.

This is the default option for newly registered clinics.

## 9.2 Google Calendar adapter

Connects using Google OAuth.

Responsibilities:

- Read relevant calendar events.
- Map doctors to calendars.
- Synchronize booking events.
- Handle token refresh.
- Handle API errors.
- Track synchronization state.

Important:

Google Calendar does not provide the same atomic booking guarantees as a transactional booking database.

For MediSlot-managed bookings, PostgreSQL must remain the source of truth for slot reservations.

When Google Calendar is used, define a clear consistency strategy and prevent the application from claiming success if the required external synchronization has failed.

Where the clinic's external calendar is authoritative, document the limitations and reconciliation behavior.

## 9.3 Mock Clinic REST API adapter

Implement a functioning mock clinic API for XYZ Medical Clinic.

It must simulate:

- Clinic information
- Doctors
- Services
- Availability
- Booking
- Cancellation
- Rescheduling

It must behave like a real external REST service.

Do not hardcode all results inside chatbot responses.

Use a proper adapter and test the API communication.

## 9.4 Adapter selection

Every clinic must have a configured adapter.

Resolve the adapter based on the clinic's integration configuration.

New clinics should be able to select MediSlot-managed scheduling without code changes.

---

# PART 10 — APPOINTMENT BOOKING ENGINE

This is the most important backend business module.

Availability and booking decisions must be deterministic.

Never allow Gemini to calculate or invent availability.

## 10.1 Availability calculation

Consider:

- Clinic working hours
- Doctor working hours
- Service duration
- Breaks
- Holidays
- Doctor time off
- Existing appointments
- Active slot holds
- Clinic timezone
- Booking lead time
- Booking horizon
- Cancellation rules

Generate valid slots based on these constraints.

Use timezone-aware datetime handling.

Store timestamps consistently in UTC and convert them to the clinic's configured timezone for display.

Handle daylight-saving transitions where applicable.

## 10.2 Slot holding

When a patient selects a slot:

1. Recheck availability.
2. Attempt to reserve it transactionally.
3. Create a temporary hold.
4. Give the hold a five-minute expiration.
5. Prevent another patient from acquiring the same slot.
6. Release expired holds.

Use database transactions and suitable locking or exclusion/uniqueness constraints.

Do not rely on a frontend check alone.

## 10.3 Prevent double booking

Two patients must never successfully confirm the same exclusive doctor/time slot.

Use:

- Database transactions
- Row-level locking or appropriate PostgreSQL constraints
- Consistent lock ordering
- Idempotency keys
- Hold expiration
- Conflict handling

Test concurrent booking attempts.

## 10.4 Booking workflow

Use a clear state machine.

Suggested workflow:

DISCOVERY
→ SERVICE_SELECTED
→ DOCTOR_SELECTED
→ SLOT_SELECTED
→ SLOT_HELD
→ PATIENT_VERIFICATION
→ PATIENT_DETAILS
→ PAYMENT_REQUIRED, if applicable
→ PAYMENT_VERIFIED, if applicable
→ CONFIRMED

Alternative outcomes:

- HOLD_EXPIRED
- VERIFICATION_FAILED
- PAYMENT_FAILED
- CANCELLED
- BOOKING_FAILED

Never transition to CONFIRMED without all required backend checks.

## 10.5 Patient identity

Patients should not be forced to create a traditional password-based account to book an appointment.

Support guest booking using verified phone numbers.

Create clinic-scoped patient records.

Where the same phone number is used at multiple clinics, do not expose the patient's records across those clinics.

---

# PART 11 — OTP AND PATIENT VERIFICATION

Use Twilio Verify when configured.

Implement:

- Send OTP
- Verify OTP
- Expiration
- Resend cooldown
- Attempt limits
- Rate limiting
- Error handling
- Verification status

Never store plaintext OTP values.

Never log OTP values.

If Twilio is unavailable, provide a development-only simulator.

Development mode must be clearly labelled and must never be mistaken for real SMS delivery.

Do not assume trial credentials can send messages to arbitrary phone numbers.

---

# PART 12 — RAZORPAY PAYMENT INTEGRATION

Support optional payments.

Clinics should be able to choose whether payment is:

- Required before confirmation
- Not required
- Configured according to their booking policy

Use Razorpay test mode for development.

Implement:

1. Backend creates payment order.
2. Frontend opens Razorpay checkout.
3. Payment result is submitted to backend.
4. Backend verifies the Razorpay signature.
5. Backend verifies payment status.
6. Webhook events are verified using the webhook secret.
7. Booking confirmation occurs only after required payment verification.
8. Duplicate events are handled idempotently.

Never trust a frontend success callback alone.

Never claim payment success based only on a browser response.

Handle:

- Failed payment
- Cancelled checkout
- Duplicate webhook
- Delayed webhook
- Expired slot hold
- Refund state where supported

Do not store card details.

Keep payment secrets on the backend.

---

# PART 13 — GOOGLE CALENDAR INTEGRATION

Implement a complete OAuth integration.

Support:

- Connect Google account
- OAuth callback
- Secure token storage
- Refresh tokens
- Calendar listing
- Calendar selection
- Doctor-to-calendar mapping
- Connection health checks
- Disconnect integration

Use the least permissions required.

Never expose refresh tokens to the frontend.

Handle expired credentials and revoked access.

Do not mark the integration connected until validation succeeds.

Document required Google Cloud configuration.

---

# PART 14 — NOTIFICATIONS

Implement a notification abstraction.

Support appropriate notifications for:

- Booking confirmation
- Booking cancellation
- Rescheduling
- Appointment reminders
- Payment status

Use configured providers only.

If email or SMS is not configured, clearly report that the notification could not be delivered.

Do not falsely mark a notification as sent.

Use background processing for reminders and other non-immediate tasks.

Prevent duplicate notifications through idempotency.

---

# PART 15 — DATABASE DESIGN

Inspect the existing schema before creating new models.

Reuse existing models where appropriate.

Create a normalized, maintainable schema.

Include entities equivalent to:

## Platform and authentication

- platform_admins
- clinics
- clinic_admins
- verification_records
- refresh_sessions or equivalent authentication records

## Clinic configuration

- clinic_settings
- clinic_widgets
- clinic_integrations
- clinic_onboarding_progress

## Doctors and services

- doctors
- services
- doctor_services
- doctor_schedules
- schedule_breaks
- clinic_holidays
- doctor_time_off

## Patients and conversations

- patients
- patient_verifications
- chat_sessions
- chat_messages

## Booking

- slot_holds
- appointments
- appointment_status_history
- appointment_events

## Payments and notifications

- payments
- payment_webhook_events
- notification_logs

## Auditing

- audit_logs

Use appropriate:

- Primary keys
- Foreign keys
- Unique constraints
- Indexes
- Timestamps
- Soft deletion where appropriate
- Tenant ownership constraints

Every clinic-owned entity must be scoped to its clinic.

Use database migrations.

Do not modify the database schema manually without migrations.

Use snapshots for important historical booking data, such as the service name, fee, and duration at booking time.

---

# PART 16 — MULTI-TENANT SECURITY

This is a non-negotiable requirement.

MediSlot must operate as a multi-tenant application.

## 16.1 Tenant resolution

For clinic administration:

Resolve clinic identity from the authenticated administrator.

For public chatbot requests:

Resolve clinic identity from the public widget key.

For platform administration:

Use the platform administrator's separate authorization context.

## 16.2 Tenant isolation

Every clinic-owned query must enforce the correct clinic scope.

Never rely on a clinic ID supplied by an unauthenticated browser.

Validate ownership for:

- Doctors
- Services
- Patients
- Appointments
- Schedules
- Chat sessions
- Payments
- Integrations
- Widget configuration

## 16.3 Security requirements

Implement:

- Password hashing
- Authentication
- Role-based authorization
- Tenant isolation
- Input validation
- SQL injection protection
- CORS configuration
- Rate limiting
- Secure cookies or token handling
- CSRF protection where applicable
- Secure secret storage
- File upload validation
- Audit logging
- Error handling
- Sensitive-data redaction

Use secure defaults.

Never return internal secrets in API responses.

Never log passwords, OTPs, payment secrets, or OAuth tokens.

---

# PART 17 — EMBEDDABLE WIDGET ARCHITECTURE

The widget must be installable on external clinic websites.

Do not make the widget dependent on the clinic's React application.

Build a standalone embeddable widget bundle.

It must:

- Load from a configured URL.
- Accept a public widget key.
- Resolve clinic configuration from the backend.
- Display clinic branding.
- Start a conversation.
- Send messages to the correct clinic.
- Maintain session context.
- Support booking.
- Handle errors gracefully.

The widget must not expose secret backend credentials.

Configure allowed origins and origin restrictions appropriately.

Avoid assuming CORS alone provides complete widget security.

Include installation documentation and a local test HTML page.

Test the widget on a separate simple HTML page, not only inside the MediSlot frontend.

---

# PART 18 — API DESIGN

Use versioned API routes.

Suggested base:

`/api/v1`

Implement endpoints equivalent to the following.

## Public

- POST /clinics/register
- POST /clinics/verify
- POST /auth/login
- POST /auth/refresh
- POST /auth/logout
- GET /public/widget/{widget_key}
- POST /public/chat/sessions
- POST /public/chat/messages

## Clinic administration

- GET /clinic/me
- PATCH /clinic/me
- GET /clinic/onboarding
- PATCH /clinic/onboarding
- GET /clinic/dashboard
- GET /clinic/appointments
- GET /clinic/appointments/{id}
- POST /clinic/appointments/{id}/cancel
- POST /clinic/appointments/{id}/reschedule

## Doctors

- GET /clinic/doctors
- POST /clinic/doctors
- GET /clinic/doctors/{id}
- PATCH /clinic/doctors/{id}
- DELETE /clinic/doctors/{id}

## Services

- GET /clinic/services
- POST /clinic/services
- PATCH /clinic/services/{id}
- DELETE /clinic/services/{id}

## Schedules

- GET /clinic/schedules
- POST /clinic/schedules
- PATCH /clinic/schedules/{id}
- DELETE /clinic/schedules/{id}

## Integrations

- GET /clinic/integrations
- POST /clinic/integrations/google/connect
- GET /clinic/integrations/google/callback
- POST /clinic/integrations/test
- DELETE /clinic/integrations/{id}

## Widget

- GET /clinic/widget
- PATCH /clinic/widget
- POST /clinic/widget/regenerate-key

## Platform administration

- GET /platform/clinics
- GET /platform/clinics/{id}
- PATCH /platform/clinics/{id}/status
- GET /platform/dashboard

These are functional requirements, not an instruction to create duplicate endpoints if equivalent endpoints already exist.

Use consistent response schemas, pagination, validation errors, and authorization.

Generate or maintain API documentation through FastAPI OpenAPI.

---

# PART 19 — UI AND DESIGN QUALITY

Build a polished SaaS product.

Use a consistent design system.

The application should feel like a modern healthcare technology product.

Use:

- Clear typography
- Consistent spacing
- Responsive layouts
- Accessible contrast
- Reusable cards
- Tables
- Forms
- Modals
- Drawers
- Loading states
- Empty states
- Error states
- Confirmation dialogs
- Toast notifications

Avoid excessive decoration.

The chatbot should feel conversational and welcoming.

The clinic portal should prioritize operational clarity.

The platform admin should prioritize platform monitoring and management.

Every button, link, form, menu, filter, and action must work.

Do not create placeholder pages that look finished but have no functionality.

Do not use hardcoded dashboard statistics or fake booking records in production paths.

Seed data is acceptable for the explicit demo environment.

---

# PART 20 — DEMO TENANTS

Maintain these two demonstration clinics.

## ABC Dental Clinic

Integration:

Google Calendar adapter.

Include realistic sample data:

- Clinic information
- Doctors
- Dental services
- Fees
- Working hours
- Schedules

If Google OAuth is not configured, show a clear demo/unconnected state. Do not claim real Google Calendar synchronization.

## XYZ Medical Clinic

Integration:

Custom Mock Clinic REST API adapter.

Include:

- Clinic information
- Doctors
- Services
- Availability
- Booking
- Cancellation
- Rescheduling

The mock service must operate through the same adapter contract as other integrations.

## Third clinic test

A completely new clinic must be able to register itself through the public registration process.

It must not require manual source-code changes or manual database insertion.

It should be able to use MediSlot-managed scheduling and receive its own chatbot widget.

Do not break the two demo tenants when implementing new registration.

---

# PART 21 — ANALYTICS

Provide clinic-level analytics based on actual data.

Examples:

- Total appointments
- Completed appointments
- Cancelled appointments
- No-shows
- Appointment trends
- Popular services
- Doctor-wise bookings
- Booking conversion where measurable
- Payment totals where applicable

Provide platform-level analytics:

- Registered clinics
- Active clinics
- Suspended clinics
- Completed onboarding
- Total bookings
- Integration health

Use correct date ranges and clinic timezones.

Do not expose patient-level data in platform analytics unless explicitly authorized and necessary.

---

# PART 22 — TESTING STRATEGY

Testing is mandatory.

Do not finish after implementing screens.

## 22.1 Backend tests

Test:

- Registration
- Duplicate registration
- Verification
- Authentication
- Authorization
- Tenant isolation
- Doctor management
- Service management
- Schedule validation
- Availability calculation
- Slot holds
- Hold expiration
- Booking confirmation
- Cancellation
- Rescheduling
- Payment verification
- Webhook idempotency
- Widget key resolution
- AI tool dispatch
- Adapter behavior

## 22.2 Frontend tests

Test:

- Registration form
- Login
- Onboarding wizard
- Doctor management
- Service management
- Schedule management
- Appointment management
- Chatbot
- Widget installation
- Platform administration

## 22.3 Integration tests

Test:

- Gemini function calling with mocked model responses.
- Mock Clinic REST API communication.
- Google OAuth callback handling.
- Twilio verification behavior.
- Razorpay signature validation.
- Widget-to-backend communication.

Use mocks for external providers in automated tests.

Do not make tests depend on real paid API calls.

## 22.4 Concurrency tests

Simulate two patients trying to reserve the same slot.

Verify that only one can successfully hold or confirm it.

## 22.5 Tenant isolation tests

Create at least two clinics.

Attempt to access one clinic's records using the other clinic's credentials.

Every unauthorized cross-tenant operation must fail.

## 22.6 End-to-end acceptance test

Execute this complete workflow:

1. Open the public MediSlot website.
2. Register a new clinic called Demo Health Clinic.
3. Complete verification using the configured provider or clearly labelled development mode.
4. Log in as the clinic administrator.
5. Complete clinic onboarding.
6. Add two doctors.
7. Add at least two services.
8. Associate doctors with services.
9. Configure schedules and breaks.
10. Choose MediSlot-managed scheduling.
11. Customize the chatbot.
12. Generate the unique widget embed code.
13. Load the widget from a separate test HTML page.
14. Start a patient conversation.
15. Ask for a service.
16. Retrieve actual doctors and availability.
17. Select a slot.
18. Hold the slot.
19. Verify the patient.
20. Complete a test booking.
21. Verify the appointment in the clinic dashboard.
22. Verify the appointment belongs to Demo Health Clinic.
23. Attempt to access the same appointment from another clinic account.
24. Confirm access is denied.
25. Open the platform administrator portal.
26. Verify Demo Health Clinic appears in the registered clinic list.

The workflow must be executed, not merely described.

---

# PART 23 — PROJECT STRUCTURE

Use a clean, maintainable structure.

Suggested layout:

```text
MediSlot/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── v1/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── repositories/
│   │   ├── auth/
│   │   ├── ai/
│   │   ├── adapters/
│   │   ├── integrations/
│   │   ├── booking/
│   │   ├── notifications/
│   │   └── main.py
│   │
│   ├── migrations/
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── features/
│   │   ├── hooks/
│   │   ├── services/
│   │   ├── layouts/
│   │   ├── context/
│   │   └── main.tsx
│   └── package.json
│
├── widget/
│   ├── src/
│   └── package.json
│
├── mock-clinic-api/
│
├── docs/
│   ├── ARCHITECTURE.md
│   ├── DATABASE.md
│   ├── API.md
│   ├── SETUP.md
│   ├── ENVIRONMENT.md
│   ├── INTEGRATIONS.md
│   ├── SECURITY.md
│   ├── TESTING.md
│   └── IMPLEMENTATION_STATUS.md
│
├── docker-compose.yml
└── README.md
```

This is a suggested structure. Adapt it to the existing project instead of blindly restructuring working code.

---

# PART 24 — ENVIRONMENT CONFIGURATION

Inspect the existing `.env` file first.

Preserve all existing valid variable names and values.

Do not overwrite it.

Do not print secrets in terminal output, reports, or documentation.

Support configuration for:

- Database URL
- JWT/session secrets
- Gemini API key
- Gemini model
- Google OAuth client ID
- Google OAuth client secret
- Google OAuth redirect URI
- Twilio account SID
- Twilio auth token
- Twilio Verify service SID
- Razorpay key ID
- Razorpay key secret
- Razorpay webhook secret
- Frontend URL
- Backend URL
- Widget URL
- Email provider configuration
- Storage configuration
- Application environment
- Development verification mode

Validate required configuration at startup.

Optional integrations should not prevent the core application from starting.

Never place backend secrets in frontend environment variables.

---

# PART 25 — IMPLEMENTATION ORDER

Work in phases.

Do not attempt to build everything as disconnected files in one pass.

## Phase 1: Project inspection

- Inspect the entire repository.
- Read existing documentation.
- Identify completed and missing features.
- Inspect database models and migrations.
- Inspect environment configuration.
- Inspect authentication and authorization.
- Inspect existing integrations.
- Produce an implementation plan.

## Phase 2: Core foundation

- Database
- Authentication
- Clinic tenants
- Tenant isolation
- Platform administrator
- Registration
- Verification

## Phase 3: Clinic onboarding

- Clinic profile
- Doctors
- Services
- Schedules
- Integration selection
- Chatbot configuration
- Widget generation

## Phase 4: Clinic portal

- Dashboard
- Appointment management
- Doctor management
- Service management
- Patient management
- Schedule management
- Integration management
- Settings

## Phase 5: Booking engine

- Availability
- Slot holds
- Expiration
- Concurrency protection
- Booking state machine
- Patient verification
- Cancellation
- Rescheduling

## Phase 6: AI

- Gemini integration
- Function definitions
- Tool dispatcher
- Tool validation
- Conversation state
- Error handling

## Phase 7: Adapters

- MediSlot-managed adapter
- Google Calendar adapter
- Mock Clinic REST API adapter

## Phase 8: Payments and notifications

- Razorpay
- Webhook verification
- OTP
- Email/SMS notifications
- Reminders

## Phase 9: Widget

- Standalone build
- Clinic resolution
- Chat interface
- Booking flow
- External HTML installation test

## Phase 10: Platform administration

- Clinic listing
- Clinic status management
- Onboarding monitoring
- Platform analytics

## Phase 11: Testing and hardening

- Unit tests
- Integration tests
- Tenant isolation tests
- Concurrency tests
- Frontend build
- Backend startup
- End-to-end workflow

## Phase 12: Documentation and delivery

Update documentation.

Provide exact startup commands.

Document all external service setup requirements.

Report completed features, partially completed features, and blocked features honestly.

---

# PART 26 — STRICT DEVELOPMENT RULES

Follow these rules throughout implementation.

1. Do not create a second application when the existing application can be extended.
2. Do not remove working functionality.
3. Do not create duplicate models, APIs, or business logic unnecessarily.
4. Do not create fake buttons.
5. Do not use hardcoded production statistics.
6. Do not use fake booking confirmations.
7. Do not allow Gemini to bypass backend validation.
8. Do not trust browser-supplied tenant IDs.
9. Do not expose secrets.
10. Do not claim an integration is connected without validating it.
11. Do not claim OTP delivery without actual provider delivery.
12. Do not claim payment success without server-side verification.
13. Do not confirm a booking before the backend completes the required checks.
14. Do not allow double booking.
15. Do not leave TODOs for core functionality and report the system as complete.
16. Do not silently skip failing tests.
17. Do not make unnecessary architectural changes.
18. Do not use deprecated packages when a maintained official SDK is available.
19. Use database migrations for schema changes.
20. Maintain clear error messages and useful logs without sensitive information.
21. Use actual data from the backend in the frontend.
22. Keep external service integrations modular.
23. Use development modes only when clearly labelled.
24. Preserve demo tenants.
25. Prefer working end-to-end functionality over superficial visual completeness.

If an external service requires credentials that are unavailable, implement the integration correctly, provide configuration instructions, and clearly mark its live connection as unverified.

---

# PART 27 — FINAL DEFINITION OF DONE

MediSlot is considered implemented only when the following product lifecycle works:

## Clinic lifecycle

PUBLIC WEBSITE
→ REGISTER CLINIC
→ VERIFY ADMINISTRATOR
→ CLINIC LOGIN
→ COMPLETE ONBOARDING
→ ADD DOCTORS
→ ADD SERVICES
→ CONFIGURE SCHEDULES
→ SELECT INTEGRATION
→ CONFIGURE CHATBOT
→ GENERATE WIDGET
→ EMBED WIDGET
→ RECEIVE BOOKINGS
→ MANAGE APPOINTMENTS

## Patient lifecycle

OPEN CLINIC WEBSITE
→ OPEN CHATBOT
→ ASK FOR APPOINTMENT
→ SELECT SERVICE
→ SELECT DOCTOR
→ VIEW REAL AVAILABILITY
→ SELECT SLOT
→ HOLD SLOT
→ VERIFY PHONE
→ ENTER DETAILS
→ PAY IF REQUIRED
→ RECEIVE CONFIRMATION
→ VIEW OR CANCEL APPOINTMENT

## Platform lifecycle

PLATFORM ADMIN LOGIN
→ VIEW CLINICS
→ MONITOR ONBOARDING
→ ACTIVATE/SUSPEND CLINICS
→ VIEW PLATFORM STATISTICS
→ MONITOR INTEGRATIONS

## Technical acceptance

- Frontend builds successfully.
- Backend starts successfully.
- Database migrations run successfully.
- Registration works.
- Clinic onboarding works.
- Clinic authentication works.
- Tenant isolation is tested.
- Clinic management works.
- Widget loads externally.
- Gemini function calling works through backend-controlled execution.
- Availability is calculated by the backend.
- Concurrent booking protection works.
- OTP flow behaves honestly.
- Payment verification is server-side.
- Demo clinics remain functional.
- A newly registered clinic can receive a booking.
- Automated tests pass, or every remaining failure is explicitly documented.

---

# FINAL INSTRUCTION

Begin by inspecting the existing MediSlot repository and its documentation.

Do not assume that a feature is missing or present without checking the implementation.

Create a gap analysis against this specification.

Then implement the system phase by phase, preserving existing working features.

Run the application and verify the actual end-to-end workflows.

When finished, provide:

1. A summary of the architecture.
2. A list of implemented modules.
3. A list of database migrations.
4. A list of APIs created or modified.
5. All required environment variables.
6. Exact backend and frontend startup commands.
7. External integration setup instructions.
8. Test results.
9. Known limitations.
10. A clear list of anything that still requires manual configuration.

**Do not respond with a plan alone. Build the actual application, execute it, test it, fix the problems you encounter, and report the verified results.**

The objective is a genuinely functional, secure, extensible MediSlot platform—not a demo UI that merely looks complete.

# AUTOMATIC ENVIRONMENT AND DATABASE CONFIGURATION — MANDATORY

Take responsibility for generating and configuring the entire local development environment.

I do not want to manually configure internal application infrastructure.

## 1. Automatically configure these

You must generate and configure the following yourself:

- PostgreSQL database
- Database name
- Database username
- Database password
- Database connection URL
- Docker Compose configuration, if using Docker
- JWT secret keys
- Session secrets
- Application environment
- Backend URL
- Frontend URL
- Widget URL
- CORS configuration
- Internal application settings
- Database connection pooling
- Other required internal configuration

Generate secure random secrets for local development wherever required.

Do not use weak hardcoded production secrets.

If PostgreSQL is not installed or configured, set it up using Docker Compose where possible. Start the database, verify connectivity, create the required database, run migrations, and verify that the backend can connect successfully.

Do not ask me to manually create databases, users, passwords, or internal configuration.

## 2. Generate external integration placeholders for me

Create the actual `backend/.env` file with clearly labelled empty placeholders for external credentials that I will provide manually.

Include:

### Gemini
- GEMINI_API_KEY=
- GEMINI_MODEL=

### Google Calendar OAuth
- GOOGLE_CLIENT_ID=
- GOOGLE_CLIENT_SECRET=
- GOOGLE_REDIRECT_URI=

### Twilio
- TWILIO_ACCOUNT_SID=
- TWILIO_AUTH_TOKEN=
- TWILIO_VERIFY_SERVICE_SID=

### Razorpay
- RAZORPAY_KEY_ID=
- RAZORPAY_KEY_SECRET=
- RAZORPAY_WEBHOOK_SECRET=

### Email provider
- EMAIL_PROVIDER_API_KEY=
- EMAIL_FROM_ADDRESS=

### External storage, if required
- STORAGE_PROVIDER=
- STORAGE_ACCESS_KEY=
- STORAGE_SECRET_KEY=
- STORAGE_BUCKET=

Adapt variable names to the actual application configuration. Do not create duplicate or unused variables.

## 3. Environment file requirements

Generate:

- `backend/.env` — fully configured internal settings plus empty external integration placeholders.
- `backend/.env.example` — complete template with explanations or safe example values, never real secrets.
- `.gitignore` — excludes `.env`, credentials, private keys, and other sensitive files.
- `docs/ENVIRONMENT.md` — documents every variable and explains which values I must supply.

Never overwrite an existing valid `.env` file. Preserve existing credentials and merge missing configuration safely.

Never print secrets in terminal output or documentation.

## 4. Application startup behavior

The application must start even when optional external integration credentials are empty.

For missing external credentials:

- Mark the integration as NOT CONFIGURED.
- Disable only the features that depend on that integration.
- Display clear instructions in the admin dashboard.
- Do not report successful connection or delivery.
- Do not crash the entire application.

MediSlot-managed scheduling must work without Google Calendar credentials.

The booking engine and clinic management system must work without Twilio or Razorpay credentials, using clearly labelled development verification and payment modes where appropriate.

Gemini-dependent AI features should show a clear configuration message if the Gemini API key is missing. Do not silently substitute fake AI responses.

## 5. Final verification

After configuration:

1. Start PostgreSQL.
2. Verify database connectivity.
3. Run database migrations.
4. Seed the demo clinics.
5. Verify backend startup.
6. Verify frontend startup.
7. Verify that all internal environment variables load correctly.
8. Verify that missing external credentials do not crash the application.

At completion, give me a short checklist containing only the external credentials I need to fill in manually.

**My expectation: I should only need to provide third-party API credentials. Antigravity must handle the database, internal secrets, local infrastructure, and all other application configuration itself.**