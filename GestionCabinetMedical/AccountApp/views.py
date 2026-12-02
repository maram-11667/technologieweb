
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import DeleteView, ListView, UpdateView

from AppointmentApp.models import Appointment

from .models import Doctor, Patient


def index(request):
    return HttpResponse("You're looking to the index page.")


def list_books(request):
    return HttpResponse("You're looking to the list books page")


def publisher_details(request, publisher_id):
    response = "You're looking at the details of publisher %s."
    return HttpResponse(response % publisher_id)


# Create your views here.
def affiche(request):
    context = {'class' : '3a33'}
    return render(request, 'affiche.html', context)


def bonjour(request, classe):
    return HttpResponse(f"Bonjour {classe}")


class ListMedecin(ListView):
    queryset = Doctor.objects.all().order_by('username')
    template_name = 'AccountApp/liste_medecins.html'
    context_object_name = 'doctors'


def DetailMedecin(request, doctor_id):
    doctor = get_object_or_404(
        Doctor.objects.prefetch_related('specialties', 'appointments__patient'),
        pk=doctor_id,
    )
    return render(request, 'AccountApp/detail_medecin.html', {'doctor': doctor})


class ListPatient(ListView):
    queryset = Patient.objects.all().order_by('username')
    template_name = 'AccountApp/liste_patients.html'
    context_object_name = 'patients'


class MesRdv(ListView):
    model = Appointment
    template_name = 'AccountApp/mes_rdv.html'
    context_object_name = 'appointments'

    def get_queryset(self):
        self.patient = get_object_or_404(Patient, pk=self.kwargs['patient_id'])
        return (
            Appointment.objects.filter(patient=self.patient)
            .select_related('doctor')
            .order_by('appointment_date')
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['patient'] = self.patient
        return context


class UpdateRdv(UpdateView):
    model = Appointment
    fields = ('appointment_date', 'reason')
    template_name = 'AccountApp/form_rdv.html'

    def get_queryset(self):
        return Appointment.objects.filter(
            patient_id=self.kwargs['patient_id'],
            status=Appointment.Status.PENDING,
        )

    def get_success_url(self):
        return reverse('Account:mes_rdv', kwargs={'patient_id': self.kwargs['patient_id']})


@require_POST
def AnnulerRdv(request, patient_id, appointment_id):
    appointment = get_object_or_404(
        Appointment,
        pk=appointment_id,
        patient_id=patient_id,
    )
    if appointment.status != Appointment.Status.CANCELLED:
        appointment.status = Appointment.Status.CANCELLED
        appointment.save(update_fields=('status', 'updated_at'))
    return redirect('Account:mes_rdv', patient_id=patient_id)


class DeleteRdv(DeleteView):
    model = Appointment
    template_name = 'AccountApp/confirm_delete_rdv.html'
    success_url = reverse_lazy('Account:list_patients')

    def get_queryset(self):
        return Appointment.objects.filter(patient_id=self.kwargs['patient_id'])