from django.test import TestCase
from django.urls import reverse

from datetime import timedelta

from django.utils import timezone

from AccountApp.models import Doctor, Patient
from .models import Appointment


class AppointmentViewsTests(TestCase):
    def test_route_filters_appointments_by_status(self):
        doctor = Doctor.objects.create(
            username='doctor', license_number='123456', phone='12345678',
        )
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
            reason='Consultation en attente',
            status=Appointment.Status.PENDING,
        )
        Appointment.objects.create(
            doctor=doctor,
            patient=patient,
            appointment_date=timezone.now() + timedelta(days=2),
            reason='Consultation confirmée',
            status=Appointment.Status.CONFIRMED,
        )

        response = self.client.get(
            reverse('Appointment:list_rendez_vous', kwargs={'status': 'en-attente'})
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['appointments'].count(), 1)
        self.assertEqual(
            response.context['appointments'].get().status,
            Appointment.Status.PENDING,
        )

    def test_route_rejects_status_outside_allowed_values(self):
        response = self.client.get('/rdv/rendez-vous/inconnu/')

        self.assertEqual(response.status_code, 404)
