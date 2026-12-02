from django.urls import path, re_path
from . import views
app_name = 'Appointment'
urlpatterns = [
    path('', views.index, name='index'),
    re_path(
        r"^rendez-vous/(?P<status>en-attente|confirme|annule)/$",
        views.ListRendezVous,
        name='list_rendez_vous',
    ),
]