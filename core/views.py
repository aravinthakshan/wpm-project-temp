from datetime import date, timedelta, time as dt_time

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render, get_object_or_404
from django.contrib import messages

from .models import (
    Appointment, ClinicalNote, Department, Doctor, HealthVitals,
    MedicalRecord, Patient, User,
)


# ──────────────────────────────────────────────
# Auth
# ──────────────────────────────────────────────

def login_view(request):
    error = None
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        try:
            user_obj = User.objects.get(email=email)
        except User.DoesNotExist:
            user_obj = None

        if user_obj:
            if not user_obj.is_approved:
                error = 'Your account is pending admin approval.'
            else:
                user = authenticate(request, username=user_obj.username, password=password)
                if user is not None:
                    login(request, user)
                    return redirect('home')
                else:
                    error = 'Invalid email or password.'
        else:
            error = 'Invalid email or password.'

    return render(request, 'login.html', {'error': error})


def register_view(request):
    error = None
    success = False
    if request.method == 'POST':
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '').strip()
        role = request.POST.get('role', 'patient')
        specialization = request.POST.get('specialization', '').strip()
        department_id = request.POST.get('department', '')

        if not all([first_name, last_name, email, password]):
            error = 'All fields are required.'
        elif User.objects.filter(email=email).exists():
            error = 'An account with this email already exists.'
        else:
            username = email.split('@')[0]
            base = username
            counter = 1
            while User.objects.filter(username=username).exists():
                username = f"{base}{counter}"
                counter += 1

            user = User.objects.create_user(
                username=username, email=email, password=password,
                first_name=first_name, last_name=last_name,
                role=role, is_approved=False,
            )
            if role == 'patient':
                patient = Patient.objects.create(
                    user=user,
                    date_of_birth=request.POST.get('date_of_birth') or None,
                    blood_type=request.POST.get('blood_type', ''),
                    emergency_contact=request.POST.get('emergency_contact', ''),
                    emergency_phone=request.POST.get('emergency_phone', ''),
                )
                weight = request.POST.get('weight', '').strip()
                height_val = request.POST.get('height', '').strip()
                if weight:
                    HealthVitals.objects.create(
                        patient=patient,
                        weight=float(weight) if weight else 0,
                    )
            elif role == 'doctor':
                dept = Department.objects.filter(id=department_id).first() if department_id else None
                Doctor.objects.create(
                    user=user, department=dept,
                    specialization=specialization or 'General',
                )
            success = True

    departments = Department.objects.all()
    return render(request, 'register.html', {
        'error': error, 'success': success, 'departments': departments,
    })


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def home_view(request):
    role = request.user.role
    if role == 'patient':
        return redirect('patient_dashboard')
    elif role == 'doctor':
        return redirect('doctor_schedule')
    elif role == 'admin':
        return redirect('admin_overview')
    return redirect('login')


# ──────────────────────────────────────────────
# Patient
# ──────────────────────────────────────────────

@login_required
def patient_dashboard(request):
    if request.user.role != 'patient':
        return redirect('home')

    patient = request.user.patient_profile
    vitals = patient.vitals.first()
    records = patient.records.all()[:3]
    upcoming = patient.appointments.filter(
        date__gte=date.today(), status__in=['scheduled', 'arrived']
    )[:3]
    doctors = Doctor.objects.filter(
        appointments__patient=patient
    ).select_related('user', 'department').distinct()[:3]

    return render(request, 'patient_dashboard.html', {
        'patient': patient,
        'vitals': vitals,
        'records': records,
        'upcoming_appointments': upcoming,
        'care_team': doctors,
    })


@login_required
def cancel_appointment(request, pk):
    appt = get_object_or_404(Appointment, pk=pk)
    if request.user.role == 'patient' and appt.patient.user != request.user:
        return redirect('home')
    if request.user.role == 'doctor' and appt.doctor.user != request.user:
        return redirect('home')

    if request.method == 'POST' and appt.status in ('scheduled', 'arrived'):
        appt.status = 'cancelled'
        appt.cancel_reason = request.POST.get('reason', 'Cancelled by user')
        appt.save()
        messages.success(request, 'Appointment cancelled successfully.')

    return redirect('home')


@login_required
def reschedule_appointment(request, pk):
    appt = get_object_or_404(Appointment, pk=pk)
    if request.user.role == 'patient' and appt.patient.user != request.user:
        return redirect('home')

    if request.method == 'POST' and appt.status in ('scheduled', 'arrived'):
        new_date = request.POST.get('new_date')
        new_time = request.POST.get('new_time')
        if new_date and new_time:
            hour, minute = map(int, new_time.split(':'))
            appt.date = new_date
            appt.time = dt_time(hour, minute)
            appt.save()
            messages.success(request, 'Appointment rescheduled successfully.')

    return redirect('home')


@login_required
def appointment_booking(request):
    if request.user.role != 'patient':
        return redirect('home')

    patient = request.user.patient_profile
    departments = Department.objects.all()
    selected_dept_id = request.GET.get('department')
    selected_doctor_id = request.GET.get('doctor')

    doctors_list = []
    if selected_dept_id:
        doctors_list = Doctor.objects.filter(
            department_id=selected_dept_id, is_available=True
        ).select_related('user')

    available_times = ['09:00', '10:30', '13:00', '14:30', '16:00']

    today = date.today()
    week_dates = []
    start = today - timedelta(days=today.weekday())
    for i in range(7):
        d = start + timedelta(days=i)
        week_dates.append({
            'date': d,
            'day_name': d.strftime('%a'),
            'day_num': d.day,
            'is_weekend': d.weekday() >= 5,
            'is_today': d == today,
        })

    selected_dept = None
    selected_doctor = None
    if selected_dept_id:
        selected_dept = Department.objects.filter(id=selected_dept_id).first()
    if selected_doctor_id:
        selected_doctor = Doctor.objects.filter(id=selected_doctor_id).select_related('user').first()

    if request.method == 'POST':
        dept_id = request.POST.get('department_id')
        doc_id = request.POST.get('doctor_id')
        appt_date = request.POST.get('date')
        appt_time = request.POST.get('time')

        if dept_id and doc_id and appt_date and appt_time:
            doctor = get_object_or_404(Doctor, id=doc_id)
            department = get_object_or_404(Department, id=dept_id)
            hour, minute = map(int, appt_time.split(':'))
            Appointment.objects.create(
                patient=patient, doctor=doctor, department=department,
                date=appt_date, time=dt_time(hour, minute),
                status='scheduled',
                reason=f'{department.name} Consultation',
            )
            messages.success(request, 'Appointment booked successfully!')
            return redirect('patient_dashboard')

    return render(request, 'appointment_booking.html', {
        'departments': departments,
        'doctors_list': doctors_list,
        'selected_dept': selected_dept,
        'selected_doctor': selected_doctor,
        'week_dates': week_dates,
        'available_times': available_times,
    })


# ──────────────────────────────────────────────
# Doctor
# ──────────────────────────────────────────────

@login_required
def doctor_schedule(request):
    if request.user.role != 'doctor':
        return redirect('home')

    doctor = request.user.doctor_profile
    today = date.today()
    todays_appointments = doctor.appointments.filter(date=today).select_related(
        'patient__user', 'department'
    )
    notes = doctor.notes.all()[:5]

    return render(request, 'doctor_schedule.html', {
        'doctor': doctor,
        'appointments': todays_appointments,
        'notes': notes,
        'today': today,
    })


@login_required
def update_appointment_status(request, pk):
    if request.user.role != 'doctor':
        return redirect('home')
    appt = get_object_or_404(Appointment, pk=pk, doctor__user=request.user)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(Appointment.STATUS_CHOICES):
            appt.status = new_status
            appt.save()
    return redirect('doctor_schedule')


@login_required
def patient_detail(request, pk):
    if request.user.role != 'doctor':
        return redirect('home')
    patient = get_object_or_404(Patient, pk=pk)
    vitals = patient.vitals.first()
    records = patient.records.all()[:10]
    appointments = patient.appointments.filter(
        doctor__user=request.user
    ).order_by('-date', '-time')[:10]
    return render(request, 'patient_detail.html', {
        'patient': patient, 'vitals': vitals,
        'records': records, 'appointments': appointments,
    })


@login_required
def add_clinical_note(request):
    if request.user.role != 'doctor':
        return redirect('home')
    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        priority = request.POST.get('priority', 'medium')
        if content:
            ClinicalNote.objects.create(
                doctor=request.user.doctor_profile,
                content=content, priority=priority,
            )
    return redirect('doctor_schedule')


# ──────────────────────────────────────────────
# Admin
# ──────────────────────────────────────────────

@login_required
def admin_overview(request):
    if request.user.role != 'admin':
        return redirect('home')

    total_patients = Patient.objects.count()
    total_doctors = Doctor.objects.filter(is_available=True).count()
    departments = Department.objects.all()
    today = date.today()

    pending_users = User.objects.filter(is_approved=False).exclude(role='admin')

    todays_appointments = Appointment.objects.filter(date=today).select_related(
        'patient__user', 'doctor__user', 'department'
    )

    schedule_entries = []
    for dept in departments:
        lead = dept.doctors.first()
        dept_appointments = todays_appointments.filter(department=dept)
        schedule_entries.append({
            'department': dept,
            'lead': lead,
            'count': dept_appointments.count(),
        })

    return render(request, 'admin_overview.html', {
        'total_patients': total_patients,
        'total_doctors': total_doctors,
        'departments': departments,
        'schedule_entries': schedule_entries,
        'pending_users': pending_users,
        'total_appointments_today': todays_appointments.count(),
    })


@login_required
def admin_approve_user(request, pk):
    if request.user.role != 'admin':
        return redirect('home')
    user = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'approve':
            user.is_approved = True
            user.save(update_fields=['is_approved'])
            messages.success(request, f'{user.get_full_name()} has been approved.')
        elif action == 'reject':
            name = user.get_full_name()
            if hasattr(user, 'doctor_profile'):
                user.doctor_profile.delete()
            if hasattr(user, 'patient_profile'):
                user.patient_profile.delete()
            user.delete()
            messages.success(request, f'{name} has been rejected and removed.')
    return redirect('admin_overview')


@login_required
def admin_cancel_appointment(request, pk):
    if request.user.role != 'admin':
        return redirect('home')
    appt = get_object_or_404(Appointment, pk=pk)
    if request.method == 'POST' and appt.status in ('scheduled', 'arrived'):
        appt.status = 'cancelled'
        appt.cancel_reason = 'Cancelled by admin'
        appt.save()
        messages.success(request, 'Appointment cancelled.')
    return redirect('admin_overview')
