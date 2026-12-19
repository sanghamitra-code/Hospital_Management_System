from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.utils import timezone

from patients.models import Patient
from doctors.models import Doctor
from appointments.models import Appointment


@login_required
def dashboard(request):

    total_patients = Patient.objects.count()

    total_doctors = Doctor.objects.count()

    total_appointments = Appointment.objects.count()


    # ----------------------------------
    # Check if logged-in user is Doctor
    # ----------------------------------

    is_doctor = request.user.groups.filter(
        name="Doctor"
    ).exists()


    # ----------------------------------
    # Appointments Query
    # ----------------------------------

    appointments = Appointment.objects.all()


    # Doctor can see only their appointments

    if is_doctor:

        appointments = appointments.filter(
            doctor__user=request.user
        )


    # ----------------------------------
    # Appointment Statistics
    # ----------------------------------

    scheduled_appointments = appointments.filter(
        status="Scheduled"
    ).count()

    completed_appointments = appointments.filter(
        status="Completed"
    ).count()

    cancelled_appointments = appointments.filter(
        status="Cancelled"
    ).count()


    # ----------------------------------
    # Today's Appointments
    # ----------------------------------

    today = timezone.localdate()

    today_appointments = appointments.filter(
        appointment_date=today
    ).order_by(
        "appointment_time"
    )


    # ----------------------------------
    # Recent Appointments
    # ----------------------------------

    recent_appointments = appointments.order_by(
        "-appointment_date",
        "-appointment_time"
    )[:5]


    # ----------------------------------
    # Send Data to Template
    # ----------------------------------

    return render(
        request,
        "dashboard/dashboard.html",
        {
            "total_patients": total_patients,
            "total_doctors": total_doctors,
            "total_appointments": total_appointments,

            "scheduled_appointments": scheduled_appointments,
            "completed_appointments": completed_appointments,
            "cancelled_appointments": cancelled_appointments,

            "today_appointments": today_appointments,

            "recent_appointments": recent_appointments,

            "is_doctor": is_doctor,
        }
    )