from django.test import TestCase
from django.urls import reverse

from .models import Doctor, Patient, Specialty
from AppointmentApp.models import Appointment
from datetime import timedelta
from django.utils import timezone


class DoctorViewsTests(TestCase):
    def test_bonjour_displays_class_from_url(self):
        response = self.client.get(reverse('Account:bonjour', kwargs={'classe': '3a33'}))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content, b'Bonjour 3a33')

    def test_list_doctors_is_ordered_and_shows_specialties(self):
        doctor_z = Doctor.objects.create(
            username='zdoctor', license_number='123456', phone='12345678',
        )
        doctor_a = Doctor.objects.create(
            username='adoctor', license_number='654321', phone='87654321',
        )
        specialty = Specialty.objects.create(name='Cardiologie')
        doctor_a.specialties.add(specialty)

        response = self.client.get(reverse('Account:list_medecins'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context['doctors']), [doctor_a, doctor_z])
        self.assertContains(response, 'Cardiologie')

    def test_doctor_detail_shows_specialty_appointment_and_patient(self):
        doctor = Doctor.objects.create(
            username='doctor', license_number='123456', phone='12345678',
        )
        specialty = Specialty.objects.create(name='Pédiatrie')
        doctor.specialties.add(specialty)
        patient = Patient.objects.create(
            username='patient',
            national_id='11223344',
            phone='11223344',
            birth_date=timezone.localdate() - timedelta(days=365 * 20),
        )
        Appointment.objects.create(
            doctor=doctor,
            patient=patient,
            appointment_date=timezone.now() + timedelta(days=1),
            reason='Consultation',
        )

        response = self.client.get(
            reverse('Account:detail_medecin', kwargs={'doctor_id': doctor.pk})
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Pédiatrie')
        self.assertContains(response, 'patient')
        self.assertContains(response, '11223344')

    def test_missing_doctor_detail_returns_404(self):
        response = self.client.get(
            reverse('Account:detail_medecin', kwargs={'doctor_id': 999999})
        )

        self.assertEqual(response.status_code, 404)


class AccountDataViewsTests(TestCase):
    def setUp(self):
        self.doctor = Doctor.objects.create(
            username='doctor', license_number='123456', phone='12345678',
        )
        self.patient = Patient.objects.create(
            username='patient',
            national_id='11223344',
            phone='11223344',
            birth_date=timezone.localdate() - timedelta(days=365 * 20),
        )
        self.other_patient = Patient.objects.create(
            username='other_patient',
            national_id='22334455',
            phone='22334455',
            birth_date=timezone.localdate() - timedelta(days=365 * 30),
        )
        self.pending_appointment = Appointment.objects.create(
            doctor=self.doctor,
            patient=self.patient,
            appointment_date=timezone.now() + timedelta(days=1),
            reason='Consultation initiale',
        )
        self.confirmed_appointment = Appointment.objects.create(
            doctor=self.doctor,
            patient=self.patient,
            appointment_date=timezone.now() + timedelta(days=2),
            reason='Suivi',
            status=Appointment.Status.CONFIRMED,
        )
        self.other_appointment = Appointment.objects.create(
            doctor=self.doctor,
            patient=self.other_patient,
            appointment_date=timezone.now() + timedelta(days=3),
            reason='Autre patient',
        )

    def test_patient_list_links_to_their_appointments(self):
        response = self.client.get(reverse('Account:list_patients'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            reverse('Account:mes_rdv', kwargs={'patient_id': self.patient.pk}),
        )

    def test_patient_appointments_are_sorted_and_unknown_patient_is_404(self):
        response = self.client.get(
            reverse('Account:mes_rdv', kwargs={'patient_id': self.patient.pk})
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            list(response.context['appointments']),
            [self.pending_appointment, self.confirmed_appointment],
        )
        self.assertEqual(
            self.client.get(reverse('Account:mes_rdv', kwargs={'patient_id': 999999})).status_code,
            404,
        )

    def test_update_changes_only_pending_appointments(self):
        new_date = timezone.now() + timedelta(days=4)
        response = self.client.post(
            reverse(
                'Account:update_rdv',
                kwargs={'patient_id': self.patient.pk, 'pk': self.pending_appointment.pk},
            ),
            {
                'appointment_date': new_date.strftime('%Y-%m-%d %H:%M:%S'),
                'reason': 'Consultation modifiée',
            },
        )

        self.assertRedirects(
            response,
            reverse('Account:mes_rdv', kwargs={'patient_id': self.patient.pk}),
        )
        self.pending_appointment.refresh_from_db()
        self.assertEqual(self.pending_appointment.reason, 'Consultation modifiée')
        self.assertEqual(self.pending_appointment.status, Appointment.Status.PENDING)

        response = self.client.get(
            reverse(
                'Account:update_rdv',
                kwargs={'patient_id': self.patient.pk, 'pk': self.confirmed_appointment.pk},
            )
        )
        self.assertEqual(response.status_code, 404)

    def test_patient_cannot_update_another_patients_appointment(self):
        response = self.client.get(
            reverse(
                'Account:update_rdv',
                kwargs={'patient_id': self.patient.pk, 'pk': self.other_appointment.pk},
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_cancellation_requires_post_and_updates_status(self):
        url = reverse(
            'Account:annuler_rdv',
            kwargs={
                'patient_id': self.patient.pk,
                'appointment_id': self.pending_appointment.pk,
            },
        )

        self.assertEqual(self.client.get(url).status_code, 405)
        response = self.client.post(url)

        self.assertRedirects(
            response,
            reverse('Account:mes_rdv', kwargs={'patient_id': self.patient.pk}),
        )
        self.pending_appointment.refresh_from_db()
        self.assertEqual(self.pending_appointment.status, Appointment.Status.CANCELLED)

    def test_delete_requires_confirmation_then_redirects_to_patient_list(self):
        url = reverse(
            'Account:delete_rdv',
            kwargs={'patient_id': self.patient.pk, 'pk': self.pending_appointment.pk},
        )

        self.assertEqual(self.client.get(url).status_code, 200)
        response = self.client.post(url)

        self.assertRedirects(response, reverse('Account:list_patients'))
        self.assertFalse(Appointment.objects.filter(pk=self.pending_appointment.pk).exists())
