from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.paginator import Paginator
from django.contrib.auth.models import User, Group

from config.decorators import group_required

from .models import Doctor, Department


# =========================================================
# DOCTOR LIST
# Admin, Staff and Doctor can VIEW doctors
# =========================================================

@login_required
@group_required("Admin", "Staff", "Doctor")
def doctor_list(request):

    search = request.GET.get("search", "")

    doctors = Doctor.objects.select_related(
        "department"
    ).all().order_by("-id")

    # =====================================================
    # SEARCH
    # =====================================================

    if search:

        doctors = doctors.filter(
            name__icontains=search
        ) | doctors.filter(
            phone__icontains=search
        ) | doctors.filter(
            email__icontains=search
        ) | doctors.filter(
            specialization__icontains=search
        ) | doctors.filter(
            department__name__icontains=search
        )

    # =====================================================
    # STATISTICS
    # =====================================================

    total_doctors = Doctor.objects.count()

    total_specializations = (
        Doctor.objects
        .values("specialization")
        .distinct()
        .count()
    )

    # =====================================================
    # SPECIALIZATION-WISE DOCTOR COUNT
    # =====================================================

    specialization_data = []

    specializations = (
        Doctor.objects
        .values("specialization")
        .distinct()
        .order_by("specialization")
    )

    for item in specializations:

        specialization = item["specialization"]

        count = Doctor.objects.filter(
            specialization=specialization
        ).count()

        specialization_data.append({
            "name": specialization,
            "count": count
        })

    # =====================================================
    # PAGINATION
    # =====================================================

    paginator = Paginator(doctors, 6)

    page_number = request.GET.get("page")

    doctors = paginator.get_page(page_number)

    # =====================================================
    # CONTEXT
    # =====================================================

    context = {
        "doctors": doctors,
        "search": search,
        "total_doctors": total_doctors,
        "total_specializations": total_specializations,
        "specialization_data": specialization_data,
    }

    return render(
        request,
        "doctors/doctor_list.html",
        context
    )


# =========================================================
# DOCTOR PROFILE
# Admin, Staff and Doctor can VIEW
# =========================================================

@login_required
@group_required("Admin", "Staff", "Doctor")
def doctor_profile(request, id):

    doctor = get_object_or_404(
        Doctor.objects.select_related("department"),
        id=id
    )

    # =====================================================
    # GET APPOINTMENT MODEL
    # =====================================================

    from appointments.models import Appointment

    # =====================================================
    # THIS DOCTOR'S APPOINTMENTS
    # =====================================================

    previous_records = Appointment.objects.filter(
        doctor=doctor
    ).order_by(
        "-appointment_date",
        "-appointment_time"
    )

    # =====================================================
    # APPOINTMENT STATISTICS
    # =====================================================

    total_appointments = previous_records.count()

    scheduled_appointments = previous_records.filter(
        status="Scheduled"
    ).count()

    completed_appointments = previous_records.filter(
        status="Completed"
    ).count()

    cancelled_appointments = previous_records.filter(
        status="Cancelled"
    ).count()

    # =====================================================
    # CONTEXT
    # =====================================================

    context = {
        "doctor": doctor,

        "previous_records": previous_records,

        "total_appointments": total_appointments,

        "scheduled_appointments": scheduled_appointments,

        "completed_appointments": completed_appointments,

        "cancelled_appointments": cancelled_appointments,
    }

    return render(
        request,
        "doctors/doctor_profile.html",
        context
    )


# =========================================================
# ADD DOCTOR
# Only Admin can ADD
# =========================================================

@login_required
@group_required("Admin")
def add_doctor(request):

    # =====================================================
    # GET
    # =====================================================

    departments = Department.objects.all().order_by("name")

    # =====================================================
    # POST
    # =====================================================

    if request.method == "POST":

        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        name = request.POST.get("name", "").strip()
        phone = request.POST.get("phone", "").strip()
        email = request.POST.get("email", "").strip()

        department_id = request.POST.get("department")

        specialization = request.POST.get(
            "specialization",
            ""
        ).strip()

        experience = request.POST.get("experience")

        # =================================================
        # CHECK USERNAME
        # =================================================

        if User.objects.filter(
            username=username
        ).exists():

            messages.error(
                request,
                "Username already exists. Please choose another username."
            )

            return render(
                request,
                "doctors/add_doctor.html",
                {
                    "departments": departments
                }
            )

        # =================================================
        # GET DEPARTMENT
        # =================================================

        department = None

        if department_id:

            department = get_object_or_404(
                Department,
                id=department_id
            )

        # =================================================
        # CREATE DJANGO USER
        # =================================================

        user = User.objects.create_user(
            username=username,
            password=password,
            email=email
        )

        # =================================================
        # ADD USER TO DOCTOR GROUP
        # =================================================

        doctor_group, created = Group.objects.get_or_create(
            name="Doctor"
        )

        user.groups.add(doctor_group)

        # =================================================
        # CREATE DOCTOR PROFILE
        # =================================================

        Doctor.objects.create(
            user=user,
            name=name,
            phone=phone,
            email=email,
            department=department,
            specialization=specialization,
            experience=experience
        )

        # =================================================
        # SUCCESS MESSAGE
        # =================================================

        messages.success(
            request,
            "Doctor and login account created successfully!"
        )

        return redirect("doctor_list")

    # =====================================================
    # GET REQUEST
    # =====================================================

    return render(
        request,
        "doctors/add_doctor.html",
        {
            "departments": departments
        }
    )


# =========================================================
# EDIT DOCTOR
# Only Admin can EDIT
# =========================================================

@login_required
@group_required("Admin")
def edit_doctor(request, id):

    doctor = get_object_or_404(
        Doctor,
        id=id
    )

    # =====================================================
    # GET DEPARTMENTS
    # =====================================================

    departments = Department.objects.all().order_by("name")

    # =====================================================
    # POST
    # =====================================================

    if request.method == "POST":

        doctor.name = request.POST.get(
            "name",
            ""
        ).strip()

        doctor.specialization = request.POST.get(
            "specialization",
            ""
        ).strip()

        doctor.phone = request.POST.get(
            "phone",
            ""
        ).strip()

        doctor.email = request.POST.get(
            "email",
            ""
        ).strip()

        doctor.experience = request.POST.get(
            "experience"
        )

        # =================================================
        # DEPARTMENT
        # =================================================

        department_id = request.POST.get(
            "department"
        )

        if department_id:

            doctor.department = get_object_or_404(
                Department,
                id=department_id
            )

        else:

            doctor.department = None

        # =================================================
        # SAVE
        # =================================================

        doctor.save()

        messages.success(
            request,
            "Doctor updated successfully!"
        )

        return redirect("doctor_list")

    # =====================================================
    # GET
    # =====================================================

    return render(
        request,
        "doctors/edit_doctor.html",
        {
            "doctor": doctor,
            "departments": departments
        }
    )


# =========================================================
# DELETE DOCTOR
# Only Admin can DELETE
# =========================================================

@login_required
@group_required("Admin")
def delete_doctor(request, id):

    doctor = get_object_or_404(
        Doctor,
        id=id
    )

    # =====================================================
    # DELETE
    # =====================================================

    if request.method == "POST":

        doctor.delete()

        messages.success(
            request,
            "Doctor deleted successfully!"
        )

        return redirect("doctor_list")

    # =====================================================
    # CONFIRMATION PAGE
    # =====================================================

    return render(
        request,
        "doctors/delete_doctor.html",
        {
            "doctor": doctor
        }
    )