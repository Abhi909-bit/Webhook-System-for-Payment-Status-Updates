from inspect import signature
import json
import logging
import hashlib
import hmac

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .models import PaymentEvent

logger = logging.getLogger(__name__)

SECRET = b"test_secret"

def extract_signature_header(request):
    return (
        request.META.get("HTTP_X_WEBHOOK_SIGNATURE")
        or request.META.get("HTTP_X_SIGNATURE")
        or request.headers.get("X-Signature", "")
    )


def is_valid_signature(raw_payload, signature_header):
    expected = hmac.new(
        SECRET,
        raw_payload,
        hashlib.sha256
    ).hexdigest()

    return hmac.compare_digest(expected, signature_header)


def parse_webhook_payload(data):
    if not isinstance(data, dict):
        raise ValueError("Webhook payload must be a JSON object")

    required_fields = ["event_id", "event_type", "payment_id", "provider"]
    missing_fields = [field for field in required_fields if not data.get(field)]
    if missing_fields:
        raise ValueError(f"Missing required fields: {', '.join(missing_fields)}")

    return {
        "event_id": data["event_id"],
        "event_type": data["event_type"],
        "payment_id": data["payment_id"],
        "provider": data["provider"],
    }


@csrf_exempt
@require_http_methods(["POST"])
def receive_payment_webhook(request):
    try:
        raw_payload = request.body
        logger.info("Received webhook payload: %s", raw_payload.decode("utf-8", errors="replace"))

        signature_header = extract_signature_header(request)
        if not is_valid_signature(raw_payload, signature_header):
            logger.warning("Invalid signature for webhook payload")
            return JsonResponse({"error": "Invalid signature"}, status=403)

        try:
            data = json.loads(raw_payload)
        except json.JSONDecodeError:
            logger.error("Invalid JSON payload")
            return JsonResponse({"error": "Invalid JSON payload"}, status=400)

        try:
            parsed_data = parse_webhook_payload(data)
        except ValueError as exc:
            logger.error("Error parsing webhook payload: %s", exc)
            return JsonResponse({"error": str(exc)}, status=400)

        event, created = PaymentEvent.objects.get_or_create(
            event_id=parsed_data["event_id"],
            defaults={
                "event_type": parsed_data["event_type"],
                "payment_id": parsed_data["payment_id"],
                "provider": parsed_data["provider"],
                "raw_payload": data,
            },
        )

        if not created:
            logger.info("Duplicate event received: %s", parsed_data["event_id"])
            return JsonResponse(
                {
                    "status": "duplicate",
                    "message": "Event already processed",
                    "event_id": parsed_data["event_id"],
                },
                status=200,
            )

        return JsonResponse(
            {
                "status": "accepted",
                "event_type": parsed_data["event_type"],
                "event_id": parsed_data["event_id"],
                "payment_id": parsed_data["payment_id"],
            },
            status=200,
        )
    except Exception:
        logger.exception("Unexpected error while processing webhook")
        return JsonResponse({"error": "Internal server error"}, status=500)


@require_http_methods(["GET"])
def list_payment_events(request):
    payment_id = request.GET.get("payment_id")
    events = (
        PaymentEvent.objects.filter(payment_id=payment_id).order_by("-received_at")
        if payment_id
        else PaymentEvent.objects.all().order_by("-received_at")
    )

    data = [
        {
            "event_id": event.event_id,
            "event_type": event.event_type,
            "payment_id": event.payment_id,
            "provider": event.provider,
            "received_at": event.received_at.isoformat(),
        }
        for event in events
    ]
    return JsonResponse(data, safe=False, status=200)
