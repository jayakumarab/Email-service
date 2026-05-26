import httpx
import time
import json
import asyncio
import uuid

BASE_URL = "http://127.0.0.1:8000"
EMAIL = "abjayak32@gmail.com"

# The payloads for every endpoint we built
ENDPOINTS_TO_TEST = [
    {
        "name": "1. Health Check",
        "method": "GET",
        "url": "/health",
        "payload": None
    },
    {
        "name": "2. Demo Booking",
        "method": "POST",
        "url": "/demo/booking",
        "payload": {
            "customer_name": "John Doe",
            "customer_email": EMAIL,
            "demo_date": "2026-06-01",
            "demo_time": "10:00 AM (EST)",
            "meeting_link": "https://zoom.us/j/test-demo"
        }
    },
    {
        "name": "3. Demo Reschedule",
        "method": "POST",
        "url": "/demo/reschedule",
        "payload": {
            "customer_name": "John Doe",
            "customer_email": EMAIL,
            "old_date": "2026-06-01",
            "old_time": "10:00 AM (EST)",
            "new_date": "2026-06-05",
            "new_time": "02:00 PM (EST)",
            "meeting_link": "https://zoom.us/j/test-demo-new"
        }
    },
    {
        "name": "4. Demo Cancel",
        "method": "POST",
        "url": "/demo/cancel",
        "payload": {
            "customer_name": "John Doe",
            "customer_email": EMAIL,
            "demo_date": "2026-06-05",
            "demo_time": "02:00 PM (EST)",
            "rebooking_link": "https://syncrivo.ai/book"
        }
    },
    {
        "name": "5. Marketing Newsletter",
        "method": "POST",
        "url": "/marketing/newsletter",
        "payload": {
            "subject": "SyncRivo May Update - Big News!",
            "to": [EMAIL],
            "body_html": "<h2 style='color:#2563EB'>The May Update is Here!</h2><p>Check out our amazing new features.</p>",
            "body_text": "The May Update is Here! Check out our amazing new features.",
            "video_url": "https://youtube.com/watch?v=syncrivo",
            "video_thumb_url": "https://images.unsplash.com/photo-1611162617474-5b21e879e113?w=600&q=80"
        }
    },
    {
        "name": "6. Marketing Promotion",
        "method": "POST",
        "url": "/marketing/promotion",
        "payload": {
            "subject": "50% Off SyncRivo Enterprise!",
            "to": [EMAIL],
            "discount_code": "SUMMER50",
            "promo_title": "Upgrade to Enterprise",
            "promo_body": "Upgrade to Enterprise today and get half off for your first 6 months.",
            "cta_url": "https://syncrivo.ai/upgrade"
        }
    },
    {
        "name": "7. Marketing Invoice",
        "method": "POST",
        "url": "/marketing/invoice",
        "payload": {
            "customer_name": "Acme Corp",
            "customer_email": EMAIL,
            "invoice_number": "INV-2026-001",
            "invoice_date": "2026-06-01",
            "amount": "4500.00",
            "due_date": "2026-06-15",
            "gateway_type": "phonepe",
            "auto_remind": "True",
            "items": '[{"description": "SyncRivo Enterprise License", "qty": 1, "unit_price": 4000.00, "total": 4000.00}, {"description": "Premium Support Add-on", "qty": 1, "unit_price": 500.00, "total": 500.00}]'
        },
        "is_form": True
    },
    {
        "name": "7b. Marketing Receipt",
        "method": "POST",
        "url": "/marketing/receipt",
        "payload": {
            "customer_name": "Acme Corp",
            "customer_email": EMAIL,
            "receipt_number": "REC-2026-099",
            "payment_date": "2026-06-14",
            "payment_method": "PhonePe",
            "amount": "4500.00",
            "items": '[{"description": "SyncRivo Enterprise License", "qty": 1, "unit_price": 4000.00, "total": 4000.00}, {"description": "Premium Support Add-on", "qty": 1, "unit_price": 500.00, "total": 500.00}]'
        },
        "is_form": True
    },
    {
        "name": "8. Marketing Auto Reply",
        "method": "POST",
        "url": "/marketing/auto-reply",
        "payload": {
            "customer_name": "Jane Smith",
            "to": EMAIL,
            "priority": "urgent",
            "original_subject": "System Outage - Need Help",
            "ticket_id": "SRV-9999"
        }
    },
    {
        "name": "9. Support Incident",
        "method": "POST",
        "url": "/support/incident",
        "payload": {
            "incident_title": "Database Latency Spike",
            "to": [EMAIL],
            "incident_id": "INC-1002",
            "started_at": "2026-05-25 10:00 AM",
            "severity": "P1",
            "affected_service": "Main Dashboard",
            "description": "We are observing increased latency. Our engineers are investigating.",
            "status": "investigating",
            "eta": "1 Hour"
        }
    },
    {
        "name": "10. Support Service Request",
        "method": "POST",
        "url": "/support/service-request",
        "payload": {
            "to": [EMAIL],
            "customer_name": "Jane Smith",
            "ticket_id": "REQ-5555",
            "request_type": "Data Migration",
            "description": "Please migrate our data.",
            "status": "In Progress",
            "update_message": "Our tech team is currently migrating your data to the new cluster."
        }
    },
    {
        "name": "11. Support Form ACK",
        "method": "POST",
        "url": "/support/form-ack",
        "payload": {
            "customer_name": "Mike Jones",
            "customer_email": EMAIL,
            "form_name": "Enterprise Contact Form",
            "reference_id": "REF-777",
            "next_steps": "A sales representative will call you within 24 hours."
        }
    },
    {
        "name": "12. Contacts API (Add User)",
        "method": "POST",
        "url": "/contacts/",
        "payload": {
            "email": f"newuser_{uuid.uuid4().hex[:6]}@syncrivo.ai",
            "name": "New User",
            "company": "SyncRivo",
            "tags": "vip, customer"
        }
    },
    {
        "name": "13. Scheduled Emails API",
        "method": "POST",
        "url": "/scheduler/",
        "payload": {
            "module": "marketing",
            "to_addresses": [EMAIL],
            "subject": "Scheduled Reminder",
            "body_html": "<p>This was scheduled using the API!</p>",
            "body_text": "This was scheduled using the API!",
            "send_at": "2026-12-31T23:59:59Z"
        }
    },
    {
        "name": "14. Analytics Summary",
        "method": "GET",
        "url": "/tracking/analytics/summary",
        "payload": None
    },
    {
        "name": "15. Bulk Send",
        "method": "POST",
        "url": "/bulk/send",
        "payload": {
            "recipients": [EMAIL],
            "subject": "Huge Product Launch!",
            "body_html": "<h1>We are launching today!</h1>",
            "campaign_name": "Launch2026"
        }
    },
    {
        "name": "15. Auth Signup",
        "method": "POST",
        "url": "/auth/signup",
        "payload": {
            "to": EMAIL,
            "user_name": "Test User",
            "verification_url": "https://syncrivo.ai/verify?t=123"
        }
    },
    {
        "name": "16. Auth Login",
        "method": "POST",
        "url": "/auth/login",
        "payload": {
            "to": EMAIL,
            "user_name": "Test User",
            "otp_code": "845921",
            "magic_link": "https://syncrivo.ai/magic?t=abc"
        }
    },
    {
        "name": "17. Auth Security Alert",
        "method": "POST",
        "url": "/auth/security-alert",
        "payload": {
            "to": EMAIL,
            "user_name": "Test User",
            "device_name": "Windows PC",
            "browser": "Chrome 114",
            "ip_address": "192.168.1.100",
            "location": "New York, USA",
            "secure_account_url": "https://syncrivo.ai/secure"
        }
    },
    {
        "name": "18. Event Invite",
        "method": "POST",
        "url": "/events/invite",
        "payload": {
            "to": EMAIL,
            "user_name": "Test User",
            "event_name": "SyncRivo Masterclass",
            "description": "Learn how to master SyncRivo.",
            "location": "Zoom / Online",
            "start_time_iso": "2026-10-15T14:00:00Z",
            "end_time_iso": "2026-10-15T15:00:00Z",
            "join_url": "https://zoom.us/j/123"
        }
    },
    {
        "name": "19. Event Countdown",
        "method": "POST",
        "url": "/events/countdown",
        "payload": {
            "to": EMAIL,
            "user_name": "Test User",
            "event_name": "SyncRivo Masterclass",
            "time_left": "24 Hours",
            "join_url": "https://zoom.us/j/123"
        }
    },
    {
        "name": "20. Feedback NPS",
        "method": "POST",
        "url": "/feedback/nps",
        "payload": {
            "to": EMAIL,
            "user_name": "Test User",
            "user_id": "USR_898",
            "webhook_url": "http://127.0.0.1:8000/feedback/submit"
        }
    },
    {
        "name": "21. Feedback Review",
        "method": "POST",
        "url": "/feedback/review",
        "payload": {
            "to": EMAIL,
            "user_name": "Test User",
            "user_id": "USR_898",
            "webhook_url": "http://127.0.0.1:8000/feedback/submit"
        }
    }
]

async def run_tests():
    print(f"[*] Starting full API integration test against {BASE_URL}")
    print("---------------------------------------------------------")
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        # Check if server is up
        try:
            await client.get(f"{BASE_URL}/health")
        except httpx.ConnectError:
            print("[-] ERROR: Cannot connect to server. Is Uvicorn running on port 8000?")
            return

        success_count = 0

        for idx, test in enumerate(ENDPOINTS_TO_TEST):
            print(f"\n[{idx+1}/{len(ENDPOINTS_TO_TEST)}] Testing {test['name']}...")
            try:
                if test["method"] == "GET":
                    response = await client.get(f"{BASE_URL}{test['url']}")
                else:
                    if test.get("is_form"):
                        response = await client.post(f"{BASE_URL}{test['url']}", data=test["payload"])
                    else:
                        response = await client.post(f"{BASE_URL}{test['url']}", json=test["payload"])
                
                if response.status_code in (200, 201):
                    print(f"   [OK] SUCCESS ({response.status_code})")
                    # print(f"   Response: {response.json()}")
                    success_count += 1
                else:
                    print(f"   [FAIL] FAILED ({response.status_code})")
                    print(f"   Error: {response.text}")
            except Exception as e:
                print(f"   [-] ERROR: {type(e).__name__} - {e}")
            
            # Tiny sleep so we don't bombard Gmail too fast
            await asyncio.sleep(0.5)

        print("\n=========================================================")
        print(f"[*] Test Suite Finished! ({success_count}/{len(ENDPOINTS_TO_TEST)} passed)")
        print(f"[*] Check your inbox at {EMAIL} to see the formatted emails!")

if __name__ == "__main__":
    asyncio.run(run_tests())
