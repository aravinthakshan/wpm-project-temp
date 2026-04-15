from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),

    path('dashboard/', views.patient_dashboard, name='patient_dashboard'),
    path('booking/', views.appointment_booking, name='appointment_booking'),
    path('appointment/<int:pk>/cancel/', views.cancel_appointment, name='cancel_appointment'),
    path('appointment/<int:pk>/reschedule/', views.reschedule_appointment, name='reschedule_appointment'),

    path('schedule/', views.doctor_schedule, name='doctor_schedule'),
    path('appointment/<int:pk>/status/', views.update_appointment_status, name='update_appointment_status'),
    path('patient/<int:pk>/', views.patient_detail, name='patient_detail'),
    path('notes/add/', views.add_clinical_note, name='add_clinical_note'),

    path('overview/', views.admin_overview, name='admin_overview'),
    path('manage/user/<int:pk>/approve/', views.admin_approve_user, name='admin_approve_user'),
    path('manage/appointment/<int:pk>/cancel/', views.admin_cancel_appointment, name='admin_cancel_appointment'),
]
