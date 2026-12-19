from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.paginator import Paginator

from config.decorators import group_required

from .models import Patient
from appointments.models import Appointment
from .forms import PatientForm


# ==========================================
# Patient List
# ==========================================

@login_required
@group_required("Staff")
def patient_list(request):

    search = request.GET.get("search", "")

    patients = Patient.objects.all().order_by("-id")

    if search:

        patients = patients.filter(
            first_name__icontains=search
        ) | patients.filter(
            last_name__icontains=search
        ) | patients.filter(
            phone__icontains=search
        ) | patients.filter(
            email__icontains=search
        )

    paginator = Paginator(patients, 6)

    page_number = request.GET.get("page")

    patients = paginator.get_page(page_number)

    return render(
        request,
        "patients/patient_list.html",
        {
            "patients": patients,
            "search": search
        }
    )


# ==========================================
# Add Patient
# ==========================================

@login_required
@group_required("Staff")
def add_patient(request):

    if request.method == "POST":

        form = PatientForm(request.POST)

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "Patient added successfully!"
            )

            return redirect("patient_list")

    else:

        form = PatientForm()

    return render(
        request,
        "patients/add_patient.html",
        {
            "form": form
        }
    )


# ==========================================
# Edit Patient
# ==========================================

@login_required
@group_required("Staff")
def edit_patient(request, patient_id):

    patient = get_object_or_404(
        Patient,
        id=patient_id
    )

    if request.method == "POST":

        form = PatientForm(
            request.POST,
            instance=patient
        )

        if form.is_valid():

            form.save()

            messages.success(
                request,
                "Patient updated successfully!"
            )

            return redirect("patient_list")

    else:

        form = PatientForm(
            instance=patient
        )

    return render(
        request,
        "patients/edit_patient.html",
        {
            "patient": patient,
            "form": form
        }
    )


# ==========================================
# Patient Details
# ==========================================

@login_required
@group_required("Staff")
def patient_detail(request, patient_id):

    patient = get_object_or_404(
        Patient,
        id=patient_id
    )

    appointments = Appointment.objects.filter(
        patient=patient
    ).select_related(
        "doctor"
    ).order_by(
        "-appointment_date",
        "-appointment_time"
    )

    return render(
        request,
        "patients/patient_detail.html",
        {
            "patient": patient,
            "appointments": appointments
        }
    )


# ==========================================
# Delete Patient
# ==========================================

@login_required
@group_required("Staff")
def delete_patient(request, patient_id):

    patient = get_object_or_404(
        Patient,
        id=patient_id
    )

    if request.method == "POST":

        patient.delete()

        messages.success(
            request,
            "Patient deleted successfully!"
        )

        return redirect("patient_list")

    return render(
        request,
        "patients/delete_patient.html",
        {
            "patient": patient
        }
    )