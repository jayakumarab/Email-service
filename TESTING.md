# 🧪 SyncRivo Email Service — Testing Guide

This guide provides ready-to-use JSON payloads for testing your new endpoints. You can use these payloads directly in the **[Swagger UI (http://localhost:8000/docs)](http://localhost:8000/docs)** or via `curl`/Postman.

---

## 1. 🗓️ Demo Booking Confirmation
**Endpoint:** `POST /demo/booking`

```json
{
  "customer_name": "John Doe",
  "customer_email": "abjayak32@gmail.com",
  "demo_date": "2026-05-30",
  "demo_time": "14:00 (EST)",
  "join_url": "https://zoom.us/j/123456789"
}
```

---

## 7b. ✅ Payment Receipt
**Endpoint:** `POST /marketing/receipt`  
*(Note: Uses Form Data)*

**Form Fields:**
- `customer_name`: "Acme Corp"
- `customer_email`: "abjayak32@gmail.com"
- `receipt_number`: "REC-2026-099"
- `payment_date`: "2026-06-14"
- `payment_method`: "PhonePe"
- `amount`: "4500.00"
- `items`: `[{"description": "SyncRivo Enterprise", "qty": 1, "unit_price": 4000, "total": 4000}]`

---

## 8. 🤖 Auto-Reply
**Endpoint:** `POST /marketing/auto-reply`

```json
{
  "to": "abjayak32@gmail.com",
  "customer_name": "Sarah Smith",
  "priority": "high",
  "original_subject": "Issue with my account login",
  "ticket_id": "SRV-99812"
}
```

---

## 7. 💵 Marketing Invoice with Reminders & PhonePe/GPay
**Endpoint:** `POST /marketing/invoice`  
*(Note: This uses Form Data instead of JSON so you can upload PDFs)*

**Form Fields:**
- `customer_name`: "Acme Corp"
- `customer_email`: "abjayak32@gmail.com"
- `invoice_number`: "INV-2026-001"
- `invoice_date`: "2026-06-01"
- `amount`: "4500.00"
- `due_date`: "2026-06-15"
- `payment_link`: "https://buy.stripe.com/test_123"
- `gateway_type`: "phonepe" *(Options: default, phonepe, gpay)*
- `auto_remind`: "True" *(Will automatically schedule 3-day & 1-day reminders)*
- `items`: `[{"description": "SyncRivo Enterprise", "qty": 1, "unit_price": 4000, "total": 4000}]`

---

## 4. 🛠️ Support — Incident Alert
**Endpoint:** `POST /support/incident`

```json
{
  "incident_title": "Database Latency Spike",
  "severity": "P2",
  "affected_service": "Main Dashboard",
  "description": "We are observing increased latency on read queries. Our engineers are investigating.",
  "status": "investigating",
  "eta": "1 Hour"
}
```

---

## 5. 📇 Contacts — Add a New Contact
**Endpoint:** `POST /contacts/`

```json
{
  "email": "abjayak32@gmail.com",
  "name": "Abjay",
  "company": "SyncRivo",
  "tags": "vip, customer"
}
```

---

## 6. 📊 Tracking — View Analytics
**Endpoint:** `GET /tracking/analytics/summary`

*(No payload required. Just hit Execute in Swagger UI to see your email stats!)*

---

## How to Test
1. Open **[http://localhost:8000/docs](http://localhost:8000/docs)** in your browser.
2. Click on any endpoint (e.g., `POST /demo/booking`).
3. Click the **"Try it out"** button in the top right corner.
4. Paste the JSON payload from above into the Request body.
5. Click **"Execute"**.
6. Check your `abjayak32@gmail.com` inbox to see the beautifully formatted email!
