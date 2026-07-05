from django.db import models

class PaymentEvent(models.Model):

    #Provider Choices
    PROVIDER_CHOICES = [
        ('razorpay', 'Razorpay'),
        ('paypal', 'PayPal'),
    ]

    event_id = models.CharField(max_length=255, unique=True)
    event_type = models.CharField(max_length=255)
    payment_id = models.CharField(max_length=255)
    provider = models.CharField(max_length=255, choices=PROVIDER_CHOICES)
    raw_payload = models.JSONField()
    received_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-received_at']
        indexes = [
            models.Index(fields=['event_id']),
            models.Index(fields=['payment_id']),
            models.Index(fields=['provider']),
        ]

    def __str__(self):
        return f"PaymentEvent {self.event_id} - {self.event_type}"
