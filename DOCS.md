# Payment Webhook Receiver - Technical Documentation

## Overview

This project implements a secure webhook receiver for payment providers.

The primary objective is to safely receive payment events, verify authenticity, avoid duplicate processing, and persist webhook events for later retrieval.

---

# Workflow

```
Payment Provider
        │
        ▼
POST /webhooks/
        │
        ▼
Receive Raw Payload
        │
        ▼
Extract Signature Header
        │
        ▼
Verify HMAC Signature
        │
        ├──────── Invalid
        │
        ▼
Return 403
        │
        ▼
Parse JSON
        │
        ├──────── Invalid JSON
        │
        ▼
Return 400
        │
        ▼
Validate Required Fields
        │
        ├──────── Missing Fields
        │
        ▼
Return 400
        │
        ▼
Check Duplicate Event
        │
        ├──────── Already Exists
        │
        ▼
Return Duplicate Response
        │
        ▼
Store Event
        │
        ▼
Return Success
```

---

# Signature Verification

The webhook uses HMAC SHA-256.

Formula

```
signature =
HMAC_SHA256(
    secret,
    raw_request_body
)
```

The received signature is compared using

```
hmac.compare_digest()
```

which prevents timing attacks.

---

# Payload Validation

The webhook expects a JSON object.

Required fields

- event_id
- payment_id
- provider
- event_type

Missing fields produce

```
400 Bad Request
```

---

# Duplicate Detection

Duplicate webhooks are prevented using

```
event_id
```

The application uses

```
PaymentEvent.objects.get_or_create()
```

which ensures idempotent processing.

If the event already exists

```
{
    "status":"duplicate"
}
```

is returned.

---

# Data Persistence

Each accepted webhook is stored with

- Event ID
- Payment ID
- Event Type
- Provider
- Complete Raw Payload
- Timestamp

This enables

- auditing
- debugging
- analytics
- replaying events if required

---

# Error Handling

The application handles

## Invalid Signature

Returns

```
403
```

---

## Invalid JSON

Returns

```
400
```

---

## Missing Required Fields

Returns

```
400
```

---

## Unexpected Exceptions

Returns

```
500 Internal Server Error
```

while logging the stack trace.

---

# API Endpoints

## Receive Webhook

```
POST /webhooks/
```

---

## Retrieve Events

```
GET /events/
```

Retrieve all stored events.

---

## Retrieve by Payment ID

```
GET /events/?payment_id=pay_123
```

Returns all events associated with the payment.

---

# Security Measures

- HMAC SHA-256 signature verification
- Constant-time signature comparison
- Input validation
- Duplicate detection
- Structured logging
- HTTP method restriction
- CSRF exemption only for webhook endpoint

---

# Design Decisions

## Why HMAC?

Ensures only trusted payment providers can invoke the webhook.

---

## Why get_or_create()?

Prevents duplicate event processing.

This makes the webhook idempotent.

---

## Why Store Raw Payload?

Useful for

- auditing
- debugging
- compliance
- replaying events

---

# Logging Strategy

Information logs

- Incoming payload
- Duplicate events

Warning logs

- Invalid signature

Error logs

- Invalid JSON
- Missing fields

Exception logs

- Unexpected server failures

---

# Scalability Improvements

Future production enhancements include

- Celery workers
- RabbitMQ/Kafka
- Redis caching
- PostgreSQL
- Docker
- Kubernetes
- Rate limiting
- Secret management through environment variables
- Monitoring using Prometheus & Grafana

---

# Conclusion

This webhook receiver follows common backend engineering practices by validating incoming requests, ensuring secure communication using HMAC signatures, preventing duplicate event processing, persisting webhook data, and exposing APIs for querying processed events. The implementation is modular, maintainable, and can be extended for production-scale payment integrations.