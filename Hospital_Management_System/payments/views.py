from django.shortcuts import render, get_object_or_404
from appointments.models import Appointment
from .models import Payment


def payment_page(request, appointment_id):

    appointment = get_object_or_404(
        Appointment,
        id=appointment_id
    )

    payment, created = Payment.objects.get_or_create(
        appointment=appointment,
        defaults={
            "amount": 500
        }
    )

    return render(
        request,
        "payments/payment.html",
        {
            "appointment": appointment,
            "payment": payment,
        }
    )