from django.urls import path
from . import views

urlpatterns = [
    path("", views.appointment_list, name="appointment_list"),
    path("add/", views.add_appointment, name="add_appointment"),
    path(
    "edit/<int:id>/",
    views.edit_appointment,
    name="edit_appointment"
   ),

   path(
        "delete/<int:id>/",
        views.delete_appointment,
        name="delete_appointment"
    ),

    path(
    "update-status/<int:id>/",
    views.update_appointment_status,
    name="update_appointment_status"
    ),
]
