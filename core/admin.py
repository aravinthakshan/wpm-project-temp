from django.contrib import admin
from .models import (
    User, Department, Doctor, Patient, Appointment,
    MedicalRecord, HealthVitals, ClinicalNote,
)

admin.site.register(User)
admin.site.register(Department)
admin.site.register(Doctor)
admin.site.register(Patient)
admin.site.register(Appointment)
admin.site.register(MedicalRecord)
admin.site.register(HealthVitals)
admin.site.register(ClinicalNote)
