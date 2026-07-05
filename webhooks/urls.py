from django.urls import path

from . import views

urlpatterns = [
    path('', views.receive_payment_webhook, name='receive_payment_webhook'),
    path("payments/<str:payment_id>/events/",views.list_payment_events),
]
