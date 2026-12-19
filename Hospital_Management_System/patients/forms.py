from django import forms
from .models import Patient


class PatientForm(forms.ModelForm):

    class Meta:
        model = Patient

        fields = [
            "first_name",
            "last_name",
            "date_of_birth",
            "phone",
            "email",
            "gender",
            "blood_group",
            "address",
            "emergency_contact",
        ]

        widgets = {

            "date_of_birth": forms.DateInput(
                attrs={
                    "type": "date"
                }
            ),

            "address": forms.Textarea(
                attrs={
                    "rows": 3
                }
            ),
        }