from django.contrib import admin

from .models import PaymentEvent

@admin.register(PaymentEvent)
class PaymentEventAdmin(admin.ModelAdmin):
    list_display = ('event_id', 'event_type', 'payment_id', 'provider', 'received_at')
    list_filter = ('provider', 'event_type')
    search_fields = ('event_id', 'payment_id')
    readonly_fields = ("received_at",)
    
