from datetime import date, time, timedelta

from django.core.management.base import BaseCommand

from core.models import (
    Appointment, ClinicalNote, Department, Doctor, HealthVitals,
    MedicalRecord, Patient, User,
)


class Command(BaseCommand):
    help = 'Seed the database with sample data for the Clinical Sanctuary MVP'

    def handle(self, *args, **options):
        self.stdout.write('Seeding database...')

        # --- Departments ---
        cardiology = Department.objects.create(
            name='Cardiology', icon='cardiology',
            description='Heart health and diagnostic vascular care.',
            location='Wing A, Level 2', consultation_fee=120.00,
        )
        neurology = Department.objects.create(
            name='Neurology', icon='neurology',
            description='Advanced neurological assessments.',
            location='Wing B, Level 4', consultation_fee=150.00,
        )
        dermatology = Department.objects.create(
            name='Dermatology', icon='dermatology',
            description='Clinical skin and aesthetic medicine.',
            location='Wing C, Level 1', consultation_fee=100.00,
        )
        dental = Department.objects.create(
            name='Dental Surgery', icon='dentistry',
            description='Oral health and dental procedures.',
            location='Wing D, Level 1', consultation_fee=90.00,
        )
        trauma = Department.objects.create(
            name='Trauma Unit', icon='emergency',
            description='Emergency trauma care.',
            location='Ground Floor', consultation_fee=200.00,
        )

        # --- Admin User ---
        admin_user = User.objects.create_user(
            username='admin', email='admin@sanctuary.com', password='demo1234',
            first_name='Sarah', last_name='Vance', role='admin', is_approved=True,
            profile_image='https://lh3.googleusercontent.com/aida-public/AB6AXuAoowarsrx-vzECb0oXdpqKjHZMGPW-KNjwWpow0OiiongtIJSYQ4gHsDw_1xm7r-mxfnPhHZ6D1DaGOasefevNx2QKxrgSfYjksTMDZfuyo_VZuPrT8zi9LnP38iktkyhVod9SoX1tJmdy83uTvpUQ0a_WPJ4tnBxFmck4kfmYohw4OVuKT6emkZKDh4QHAVV8CksIL6dUgCMZx_S3H0h-iOXFEtPmb_hGPCF8ZHGr0HYzblhQxGOPoG_IHIQMBDhOXkwehTZEcS0',
        )

        # --- Doctor Users ---
        doc_user1 = User.objects.create_user(
            username='doctor', email='doctor@sanctuary.com', password='demo1234',
            first_name='Julian', last_name='Thorne', role='doctor', is_approved=True,
            profile_image='https://lh3.googleusercontent.com/aida-public/AB6AXuCI0BrXPE1tdkIpYfRm2QBZ2GOsvil-fACjk7Et3O7Qj3qRH2h0-wi9k86t1hWpUaYwxpJQ4yzbBFn8fcA1sBE62b87U3cUpJdX7GpBTCQZpRc-wgZiqWZwLYXwUGSrJtGMLIAc83S9ZZhViWNpEzCRQuaZxwaUq5pXOPx09u88UVqAvbML85J9oslmH2hPVTPeZ-wMyw7xIg-gDYMiGfZF0k973mzQ9P_Va0dm6H304wvkqbGUgfMzWPr_hRRG_Y7RYbbdNAAu1eQ',
        )
        doc_user2 = User.objects.create_user(
            username='sjenkins', email='sjenkins@sanctuary.com', password='demo1234',
            first_name='Sarah', last_name='Jenkins', role='doctor', is_approved=True,
            profile_image='https://lh3.googleusercontent.com/aida-public/AB6AXuCfWCy6x24jEY1Zb0cWC2YqfKGhLeO4kIvwV17UNumScdILFXjmfR1AYqvnr1eoMnmwzMwEvPN25axEgRX_bMZO0BbeAdAfTtmrKElSS8HkiD_7wNJdP3gzslee7CeLTQ3SxDBAb5NMzXN49n9uTtk5qoMOWrhzKUu3u2LrmVQN2CiP99-tg89-5hFI-MtiUi000pFkb8MJXzArqM0Oopg0J0XDwGhzSwe29Qf0Jfe0MRlRYg8BdgJvIjLdeDy840SJGBAnL9VL8p0',
        )
        doc_user3 = User.objects.create_user(
            username='mchen', email='mchen@sanctuary.com', password='demo1234',
            first_name='Michael', last_name='Chen', role='doctor', is_approved=True,
            profile_image='https://lh3.googleusercontent.com/aida-public/AB6AXuBW-V-2-yEaTFkx2gS6PJV32Cs4W6rKgOtzudabbO6mnI9zUb0kqWz9OS2l4dz_eeheTL8EzmgzHMRP4bVW8xT-aq6ZVkC83mVFlNxIN2m1DuVSyN158gS9WKvz_pXud1KQP-DNom479YA4X3mCT28jJ4GJsGZeP-7LU0wAndMYcuDW3CbXqPXDm_dfPGpWWiOT30tWJML9w0XZlIs2yvfOQXJjjxllfI-CxyMjm3aqZ307a-7ozZwtSLODewgwJ8RDBa-f1uhtEHw',
        )
        doc_user4 = User.objects.create_user(
            username='athorne', email='athorne@sanctuary.com', password='demo1234',
            first_name='Aris', last_name='Thorne', role='doctor', is_approved=True,
            profile_image='https://lh3.googleusercontent.com/aida-public/AB6AXuBTdVRZu3fv5T4Yg1R4ZnXTIyo6QkrCb8Jh1U0EjLBIV5vANQvzefJI6TZEAw7eOKE751lZferA__Gzm9dUy_D0hilPON6efECa-SoiA5Tn39w1uF8MRu_pW0BVATHUGi8o0GNd5hEX5nJrCAdspWakIcDzqVz2iv_9zFK3QJO_rrMmNShL90iS9n-ozOOrmH9vhsWgL5iTi6ucCi6tiJs4HsGrr4WlWzRTm7IB1dckjUSyFSIFSeika1ahgAZJgwTrRmVkc-DVeyU',
        )
        doc_user5 = User.objects.create_user(
            username='evance', email='evance@sanctuary.com', password='demo1234',
            first_name='Elena', last_name='Vance', role='doctor', is_approved=True,
            profile_image='https://lh3.googleusercontent.com/aida-public/AB6AXuConPz-oM8lmAFJkAbXddQP3umLanZLw6ZzT_fDQdQ1AHJQb2nw8COPU6cJoFiTvW6JbgrAr9YvYmN35Q3r2JqTyv-oSa_o7rvpi3iK5kDeeRHk1bLCGwHnHdCKbBKaasE-zpWdqhgfsMVY_qeroJAc7d794PcUd2nUVFjYcR3tgRQX1yLm1NFJetNLUMuwTXTBr2G2e7xT5dRx-htmJP0hMAh06FwkIYd29GzTThVXvxZMolq3JAnRBEnmEo99mb_VC9ZB5HJy_XQ',
        )

        doctor1 = Doctor.objects.create(
            user=doc_user1, department=cardiology,
            specialization='Senior Cardiologist', years_experience=18,
        )
        doctor2 = Doctor.objects.create(
            user=doc_user2, department=cardiology,
            specialization='Primary Physician', years_experience=12,
        )
        doctor3 = Doctor.objects.create(
            user=doc_user3, department=dental,
            specialization='Dental Surgeon', years_experience=8,
        )
        doctor4 = Doctor.objects.create(
            user=doc_user4, department=cardiology,
            specialization='Senior Cardiovascular Surgeon', years_experience=14,
        )
        doctor5 = Doctor.objects.create(
            user=doc_user5, department=cardiology,
            specialization='Cardiac Electrophysiologist', years_experience=9,
        )

        # --- Patient Users ---
        pat_user1 = User.objects.create_user(
            username='patient', email='patient@sanctuary.com', password='demo1234',
            first_name='Robert', last_name='Henderson', role='patient', is_approved=True,
            profile_image='https://lh3.googleusercontent.com/aida-public/AB6AXuCUlrvwlVBECCPrw628zQ18JiJO1A68kspvzvL5BU0raZmwYwoZwMgC4vqA5uDoKjgWNZ2xPUcprwisR3fRS8Dv3CKgfNnGU-J34PIoFzoJiEPSmGdtA9mQIp7pwZDnUBvSPW71ArXSXTfe45UeZJDfL28mtPICmT6vWNMFI-T5S2KLZDqdqvV4QF6ZTnJmcXgE9jeYQ3viCBC5sRX_U8KgXjGPLSDlev2u25x66BFfFVG2i-Otl_3vW--rZCn_hgJke3hyyQ6Okss',
        )
        pat_user2 = User.objects.create_user(
            username='smiller', email='smiller@sanctuary.com', password='demo1234',
            first_name='Sarah', last_name='Miller', role='patient', is_approved=True,
            profile_image='https://lh3.googleusercontent.com/aida-public/AB6AXuCMoPVU83gLtLLEewHeABTSZ8JqhRQ2cpk-_sP-w_S0x-F3MxNku0lnvSGFq85tl9NWKD1ZHFkbI-L9-Ap1ufsHiogiggqI0T7XrlWAQdxR6oxmwelSi1goo3rtExhMjvRQPMCdvY7SvAZMSR2XtvQ_kT3qB6BQQf3LgP2DEDiC7WEjnLL__s6VOYz0waY_fCd43TCuJw5wAdKYp3tsdu2R-bhGMxNhfFFXXx7n-3DyYyBjtxLbdNIr1rVT5pwVZNsHt4d-dty8ATY',
        )
        pat_user3 = User.objects.create_user(
            username='avance_pat', email='avance_pat@sanctuary.com', password='demo1234',
            first_name='Arthur', last_name='Vance', role='patient', is_approved=True,
            profile_image='https://lh3.googleusercontent.com/aida-public/AB6AXuCb_wj5xxCVYvOsd6nq1MFUIbNo6dwv30ufv0HXiFlIaEqcue7BvlcDucTl5u7WDUpEgsJ7wtM0M887L7GI5OXnD4HSts5RlprikVHeoTHTE_5e-bSqcdLCp-dNg0dqSh8Kn5m5ZYZi8yUou3zqMX4FCTrtyJKm_6an8nq9rsXbsjlALGW7TAokXq3HeBKMM6Z4xJ4Ep5ijIpCX_dS7iXeMhriFwdrnKQGWqxL5We7TXi8-IRMDFin1iZGy9fP0KCwEVt8MTmLDemA',
        )
        pat_user4 = User.objects.create_user(
            username='erigby', email='erigby@sanctuary.com', password='demo1234',
            first_name='Eleanor', last_name='Rigby', role='patient', is_approved=True,
        )
        pat_user5 = User.objects.create_user(
            username='jhowlett', email='jhowlett@sanctuary.com', password='demo1234',
            first_name='James', last_name='Howlett', role='patient', is_approved=True,
        )

        patient1 = Patient.objects.create(
            user=pat_user1, date_of_birth=date(1975, 3, 15),
            blood_type='O+', emergency_contact='Jane Henderson',
            emergency_phone='(555) 012-3456',
        )
        patient2 = Patient.objects.create(
            user=pat_user2, date_of_birth=date(1992, 7, 22), blood_type='A+',
        )
        patient3 = Patient.objects.create(
            user=pat_user3, date_of_birth=date(1958, 11, 3), blood_type='B+',
        )
        patient4 = Patient.objects.create(
            user=pat_user4, date_of_birth=date(1988, 5, 10), blood_type='AB-',
        )
        patient5 = Patient.objects.create(
            user=pat_user5, date_of_birth=date(1980, 1, 28), blood_type='O-',
        )

        # --- Health Vitals for Patient 1 ---
        HealthVitals.objects.create(
            patient=patient1, heart_rate=72,
            blood_pressure_sys=118, blood_pressure_dia=76,
            weight=178, sleep_hours=7.7, steps=8432, calories=2140,
        )

        # --- Medical Records for Patient 1 ---
        today = date.today()
        MedicalRecord.objects.create(
            patient=patient1, doctor=doctor2,
            title='Cardiology Consultation Summary',
            record_type='report', facility='St. Jude Medical Wing',
            date=today - timedelta(days=3),
        )
        MedicalRecord.objects.create(
            patient=patient1,
            title='Blood Analysis & Chemistry Panel',
            record_type='lab_result', facility='Central Diagnostics Lab',
            date=today - timedelta(days=17),
        )
        MedicalRecord.objects.create(
            patient=patient1,
            title='Abdominal Ultrasound Imaging',
            record_type='imaging', facility='Imaging Services North',
            date=today - timedelta(days=30),
        )

        # --- Appointments for Patient 1 (upcoming) ---
        tomorrow = today + timedelta(days=1)
        Appointment.objects.create(
            patient=patient1, doctor=doctor3, department=dental,
            date=tomorrow, time=time(10, 30),
            status='scheduled', reason='Dental Prophylaxis',
        )
        Appointment.objects.create(
            patient=patient1, doctor=doctor2, department=cardiology,
            date=today + timedelta(days=30), time=time(14, 15),
            status='scheduled', reason='Annual Physical Exam',
        )

        # --- Today's appointments for Doctor 1 (doctor schedule page) ---
        Appointment.objects.create(
            patient=patient2, doctor=doctor1, department=cardiology,
            date=today, time=time(8, 30),
            status='completed', reason='Post-Op Review', room='402',
        )
        Appointment.objects.create(
            patient=patient3, doctor=doctor1, department=cardiology,
            date=today, time=time(9, 15),
            status='in_progress', reason='Cardiology Consultation', room='201',
        )
        Appointment.objects.create(
            patient=patient4, doctor=doctor1, department=cardiology,
            date=today, time=time(10, 0),
            status='arrived', reason='Annual Physical',
        )
        Appointment.objects.create(
            patient=patient5, doctor=doctor1, department=neurology,
            date=today, time=time(11, 30),
            status='scheduled', reason='Laboratory Results Discussion',
        )

        # --- Clinical Notes for Doctor 1 ---
        ClinicalNote.objects.create(
            doctor=doctor1,
            content='Patient in Room 201 showing improved cardiac rhythms. Monitor for next 24h.',
            priority='high',
        )
        ClinicalNote.objects.create(
            doctor=doctor1,
            content='Team meeting at 2 PM regarding staffing rotations.',
            priority='medium',
        )

        self.stdout.write(self.style.SUCCESS(
            'Database seeded successfully!\n\n'
            'Login credentials (all use password: demo1234):\n'
            '  Patient:  patient@sanctuary.com\n'
            '  Doctor:   doctor@sanctuary.com\n'
            '  Admin:    admin@sanctuary.com\n'
        ))
