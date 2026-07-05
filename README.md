# Payment Webhook Receiver (Django)

A secure Django-based webhook receiver that validates incoming payment webhook requests using HMAC SHA-256 signatures, prevents duplicate event processing, stores events in the database, and exposes an API to retrieve processed events.

## Features

- Secure webhook endpoint
- HMAC SHA-256 signature verification
- JSON payload validation
- Required field validation
- Duplicate webhook detection (Idempotency)
- Stores webhook events in database
- REST API to retrieve processed events
- Structured logging
- Proper HTTP status codes
- Exception handling

---

## Tech Stack

- Python 3.x
- Django
- SQLite (default)
- Django ORM

---

## Project Structure

```
project/
│
├── webhooks/
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── migrations/
│
├── project/
│   ├── settings.py
│   ├── urls.py
│
├── manage.py
├── README.md
└── DOC.md
```

---

## Webhook Endpoint

```
POST /webhooks/
```

### Required Headers

```
Content-Type: application/json

X-Webhook-Signature: <HMAC_SHA256_SIGNATURE>
```

Supported header names:

- X-Webhook-Signature
- X-Signature

---

## Sample Request

```json
{
    "event_id": "evt_12345",
    "event_type": "payment.success",
    "payment_id": "pay_98765",
    "provider": "stripe"
}
```

---

## Signature Generation

The application verifies every webhook using HMAC SHA-256.

Secret used:

```
test_secret
```

Python example:

```python
import hmac
import hashlib

secret = b"test_secret"

payload = b'{"event_id":"evt_12345","event_type":"payment.success","payment_id":"pay_98765","provider":"stripe"}'

signature = hmac.new(
    secret,
    payload,
    hashlib.sha256
).hexdigest()

print(signature)
```

Pass this signature in:

```
X-Webhook-Signature
```

---

## Successful Response

```json
{
    "status": "accepted",
    "event_type": "payment.success",
    "event_id": "evt_12345",
    "payment_id": "pay_98765"
}
```

---

## Duplicate Event Response

```json
{
    "status": "duplicate",
    "message": "Event already processed",
    "event_id": "evt_12345"
}
```

---

## Invalid Signature

HTTP Status

```
403 Forbidden
```

Response

```json
{
    "error": "Invalid signature"
}
```

---

## Invalid JSON

```
400 Bad Request
```

```json
{
    "error": "Invalid JSON payload"
}
```

---

## Missing Fields

```
400 Bad Request
```

```json
{
    "error": "Missing required fields: payment_id"
}
```

---

## Retrieve Stored Events

```
GET /events/
```

Retrieve all events.

Filter by payment id

```
GET /events/?payment_id=pay_98765
```

---

## Database Model

Each webhook event stores

- event_id
- payment_id
- event_type
- provider
- raw_payload
- received_at

---

## Logging

Application logs

- Incoming webhook payload
- Invalid signatures
- Invalid JSON
- Missing fields
- Duplicate events
- Unexpected exceptions

---

## Installation

Clone repository

```bash
git clone <repo_url>
cd webhook-project
```

Create virtual environment

```bash
python -m venv venv
```

Activate

Windows

```bash
venv\Scripts\activate
```

Linux/Mac

```bash
source venv/bin/activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

Run migrations

```bash
python manage.py migrate
```

Start server

```bash
python manage.py runserver
```

---

## Future Improvements

- Celery for asynchronous webhook processing
- Retry mechanism
- Rate limiting
- JWT authentication
- Secret management through environment variables
- Multiple payment providers
- Unit tests
- Docker support
- PostgreSQL support

---

## Author

##Abhishek Kumar