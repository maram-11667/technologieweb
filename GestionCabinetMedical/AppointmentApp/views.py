from django.shortcuts import render
from django.http import HttpResponse

from .models import Appointment


def index(request):
    return HttpResponse("You're looking at the appointments index page.")


# Create your views here.
def ListRendezVous(request, status):
    status_by_slug = {
        'en-attente': Appointment.Status.PENDING,
        'confirme': Appointment.Status.CONFIRMED,
        'annule': Appointment.Status.CANCELLED,
    }
    appointments = Appointment.objects.filter(status=status_by_slug[status])
    return render(
        request,
        'AppointmentApp/liste_rendez_vous.html',
        {'appointments': appointments, 'status': status},
    )
