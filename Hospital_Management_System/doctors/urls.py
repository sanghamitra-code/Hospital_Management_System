from django.urls import path
from . import views


urlpatterns = [

    # Doctor List
    path(
        "",
        views.doctor_list,
        name="doctor_list"
    ),

    # Add Doctor
    path(
        "add/",
        views.add_doctor,
        name="add_doctor"
    ),

    # Doctor Profile
    path(
        "profile/<int:id>/",
        views.doctor_profile,
        name="doctor_profile"
    ),

    # Edit Doctor
    path(
        "edit/<int:id>/",
        views.edit_doctor,
        name="edit_doctor"
    ),

    # Delete Doctor
    path(
        "delete/<int:id>/",
        views.delete_doctor,
        name="delete_doctor"
    ),
]