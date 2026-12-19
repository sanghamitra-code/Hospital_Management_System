from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.paginator import Paginator

from config.decorators import group_required

from .models import Appointment
from patients.models import Patient
from doctors.models import Doctor


@login_required
@group_required("Staff", "Doctor")
def appointment_list(request):

    search = request.GET.get("search", "")

    appointments = Appointment.objects.all().order_by("-id")

    # Doctor can see only their own appointments
    if request.user.groups.filter(name="Doctor").exists():

        appointments = appointments.filter(
            doctor__user=request.user
        )

    # Search
    if search:

        appointments = appointments.filter(
            patient__first_name__icontains=search
        ) | appointments.filter(
            patient__last_name__icontains=search
        ) | appointments.filter(
            doctor__name__icontains=search
        ) | appointments.filter(
            reason__icontains=search
        ) | appointments.filter(
            status__icontains=search
        )

    # Pagination
    paginator = Paginator(appointments, 6)

    page_number = request.GET.get("page")

    appointments = paginator.get_page(page_number)

    return render(
        request,
        "appointments/appointment_list.html",
        {
            "appointments": appointments,
            "search": search
        }
    )


@login_required
@group_required("Staff")
def add_appointment(request):

    patients = Patient.objects.all()
    doctors = Doctor.objects.all()

    if request.method == "POST":

        patient_id = request.POST.get("patient")
        doctor_id = request.POST.get("doctor")
        appointment_date = request.POST.get("appointment_date")
        appointment_time = request.POST.get("appointment_time")
        reason = request.POST.get("reason")

        Appointment.objects.create(
            patient_id=patient_id,
            doctor_id=doctor_id,
            appointment_date=appointment_date,
            appointment_time=appointment_time,
            reason=reason
        )

        messages.success(
            request,
            "Appointment added successfully!"
        )

        return redirect("appointment_list")

    return render(
        request,
        "appointments/add_appointment.html",
        {
            "patients": patients,
            "doctors": doctors
        }
    )


@login_required
@group_required("Staff")
def edit_appointment(request, id):

    appointment = get_object_or_404(
        Appointment,
        id=id
    )

    if request.method == "POST":

        patient_id = request.POST.get("patient")
        doctor_id = request.POST.get("doctor")
        appointment_date = request.POST.get("appointment_date")
        appointment_time = request.POST.get("appointment_time")
        reason = request.POST.get("reason")
        status = request.POST.get("status")

        appointment.patient_id = patient_id
        appointment.doctor_id = doctor_id
        appointment.appointment_date = appointment_date
        appointment.appointment_time = appointment_time
        appointment.reason = reason
        appointment.status = status

        appointment.save()

        messages.success(
            request,
            "Appointment updated successfully!"
        )

        return redirect("appointment_list")

    patients = Patient.objects.all()
    doctors = Doctor.objects.all()

    return render(
        request,
        "appointments/edit_appointment.html",
        {
            "appointment": appointment,
            "patients": patients,
            "doctors": doctors
        }
    )

# ==========================================
# Doctor Update Appointment Status
# Doctor can update ONLY their own appointment
# ==========================================

@login_required
@group_required("Doctor")
def update_appointment_status(request, id):

    appointment = get_object_or_404(
        Appointment,
        id=id
    )

    # Make sure this appointment belongs
    # to the logged-in doctor

    if appointment.doctor.user != request.user:
        messages.error(
            request,
            "You are not allowed to update this appointment."
        )

        return redirect("appointment_list")


    if request.method == "POST":

        status = request.POST.get("status")

        # Only these statuses are allowed

        if status in ["Completed", "Cancelled"]:

            appointment.status = status

            appointment.save()

            messages.success(
                request,
                "Appointment status updated successfully!"
            )

        else:

            messages.error(
                request,
                "Invalid appointment status."
            )

        return redirect("appointment_list")


    return render(
        request,
        "appointments/update_status.html",
        {
            "appointment": appointment
        }
    )


@login_required
@group_required("Admin")
def delete_appointment(request, id):

    appointment = get_object_or_404(
        Appointment,
        id=id
    )

    if request.method == "POST":

        appointment.delete()

        messages.success(
            request,
            "Appointment deleted successfully!"
        )

        return redirect("appointment_list")

    return render(
        request,
        "appointments/delete_appointment.html",
        {
            "appointment": appointment
        }
    )

@login_required
@group_required("Doctor")
def doctor_dashboard(request):

    doctor = get_object_or_404(
        Doctor,
        user=request.user
    )

    appointments = Appointment.objects.filter(
        doctor=doctor
    ).order_by(
        "appointment_date",
        "appointment_time"
    )

    total_appointments = appointments.count()

    scheduled_appointments = appointments.filter(
        status="Scheduled"
    ).count()

    completed_appointments = appointments.filter(
        status="Completed"
    ).count()

    cancelled_appointments = appointments.filter(
        status="Cancelled"
    ).count()

    return render(
        request,
        "appointments/doctor_dashboard.html",
        {
            "doctor": doctor,
            "appointments": appointments,
            "total_appointments": total_appointments,
            "scheduled_appointments": scheduled_appointments,
            "completed_appointments": completed_appointments,
            "cancelled_appointments": cancelled_appointments,
        }
    )