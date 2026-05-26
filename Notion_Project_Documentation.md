# 📧 SyncRivo Email Microservice – Project Documentation

## 📌 Executive Summary
The **SyncRivo Email Service** is a centralized, high-performance microservice built to handle all outbound email communications for the SyncRivo ecosystem. It abstracts away the complexity of SMTP pooling, background scheduling, template rendering, and tracking analytics, allowing frontend applications and other backend services to simply hit REST API endpoints to send beautiful, responsive emails.

---

## 🏗️ Architecture & Tech Stack
- **Framework:** [FastAPI](https://fastapi.tiangolo.com/) (High-performance asynchronous Python framework)
- **Database:** SQLite with **SQLAlchemy 2.0** ORM (Easily upgradable to PostgreSQL/MySQL)
- **Background Tasks:** `APScheduler` for CRON jobs and background email scheduling.
- **Templating:** `Jinja2` with carefully crafted, responsive HTML/CSS designs optimized for desktop and mobile clients.
- **Network Protocol:** Resilient SMTP Connection Pooling for fast, concurrent delivery.

---

## 🚀 Core Features & Capabilities

### 1. 💰 Billing & Invoicing Automation
A complete suite of transactional billing endpoints.
*   **Dynamic Checkout Invoices:** Generate beautiful HTML invoices. Accepts `gateway_type` to dynamically render **PhonePe**, **GPay**, or standard checkout buttons directly in the email.
*   **Automated Reminders:** Passing `auto_remind=True` when generating an invoice automatically schedules a 3-day and 1-day reminder email before the due date.
*   **Payment Receipts:** Dedicated endpoints to fire off a branded "PAID" receipt template once a transaction settles.

### 2. 📅 Demo & Appointment Management
Automated confirmations and updates for sales demos.
*   **Demo Booking:** Sends a professional confirmation with Google Meet/Zoom `join_url`s.
*   **Reschedule/Cancel:** Beautiful templates to inform users of time changes or cancellations, along with a "Re-book" CTA button.

### 3. 📣 Marketing & Bulk Automation
Designed to handle bulk newsletters, product updates, and promotions seamlessly.
*   **High-Volume Bulk Sending:** The `POST /bulk/send` endpoint accepts a massive array of emails. It immediately responds with a `job_id`, then fires off a highly-concurrent background task that splits the recipients into chunks and distributes them across the 10-account SMTP pool for rapid delivery. (You can check progress via `GET /bulk/status/{job_id}`).
*   **Newsletters & Articles:** Send rich HTML layouts, YouTube video thumbnails, and hero images seamlessly.
*   **Promotions:** Send time-sensitive discount codes with massive CTA buttons.
*   **Contact CRM:** Built-in `Contacts` database to manage user emails, names, companies, and segmentation tags (e.g., `vip`, `enterprise`).

### 4. 🛠️ Customer Support Infrastructure
Priority-based templates to keep users informed during outages or service requests.
*   **Priority Auto-Replies:** Visually distinct automated replies based on priority (`low`, `normal`, `high`, `urgent` 🚨).
*   **Incidents & Outages:** Broadcast system downtime or maintenance windows with clear ETAs and status indicators.
*   **Service Requests:** Keep users updated on the status of their ongoing IT tickets.

### 5. ⏰ Asynchronous Scheduling Engine
*   **Delayed Delivery:** An API endpoint (`/scheduler/`) that allows you to pass a `send_at` timestamp. The service stores the email in the database and a background worker wakes up to send it at the exact specified time.

### 6. 📊 Tracking & Analytics
*   **Open Tracking:** Automatically injects a 1x1 tracking pixel into HTML emails.
*   **Click Tracking:** Rewrites URLs to route through the `/tracking/click/{id}` endpoint before redirecting the user.
*   **Analytics Dashboard:** `GET /tracking/analytics/summary` provides a real-time JSON breakdown of `sent`, `opened`, and `clicked` metrics across all campaigns.

---

## 📂 Codebase Structure

```text
email_service/
├── main.py                  # FastAPI Application Entry Point
├── config.py                # Environment Variables & Configuration
├── requirements.txt         # Python Dependencies
├── .env                     # Secrets (SMTP passwords, etc.)
│
├── database/                # Database Layer
│   ├── db.py                # SQLAlchemy Session & Engine setup
│   └── models.py            # SQLite Table Schemas (Contacts, Analytics, Schedules)
│
├── modules/                 # Modular API Routes (The Brains)
│   ├── smtp_pool.py         # SMTP Connection Pooling
│   ├── email_builder.py     # HTML Rendering & MIME construction
│   ├── models.py            # Global Pydantic Models & Enums
│   ├── scheduler/           # APScheduler Background Tasks
│   ├── tracking/            # Pixels & Link Rewriting Logic
│   ├── marketing/           # Marketing Routes
│   ├── demo/                # Demo Routes
│   ├── support/             # Support Routes
│   └── alerts/              # Inbox Monitoring (IMAP)
│
└── templates/               # HTML/CSS Jinja2 Templates
    ├── marketing_invoice.html
    ├── marketing_receipt.html
    ├── marketing_newsletter.html
    ├── demo_booking.html
    ├── auto_reply.html
    └── ... (10+ Templates)
```

---

## 🔗 Integration Guide (How to use it)

If you are a frontend developer (React/Next.js) or a backend service wanting to send an email, you do **not** need to configure SMTP. You simply make a POST request to this microservice.

### Example: Sending a Newsletter
```javascript
fetch("http://email-service-url.com/marketing/newsletter", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    subject: "May Update!",
    to: ["user1@example.com", "user2@example.com"],
    body_html: "<h1>Hello!</h1>"
  })
});
```

### Resources Available
1. **Interactive Docs (Swagger UI):** Available at `http://127.0.0.1:8000/docs`
2. **Postman Collection:** Import the `SyncRivo_Postman_Collection.json` file found in the project root to instantly test all 15 endpoints.
3. **Automated Test Suite:** Run `python test_all_apis.py` to fire test emails to your inbox for visual validation.
