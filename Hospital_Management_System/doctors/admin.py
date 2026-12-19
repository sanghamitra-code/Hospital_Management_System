from django.contrib import admin
from .models import Doctor, Department


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "name",
        "description",
    )

    search_fields = (
        "name",
    )


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "name",
        "phone",
        "email",
        "department",
        "specialization",
        "experience",
    )

    search_fields = (
        "name",
        "phone",
        "email",
        "specialization",
    )

    list_filter = (
        "department",
        "specialization",
    )