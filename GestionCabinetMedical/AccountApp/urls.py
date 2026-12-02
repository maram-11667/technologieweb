from django.urls import path, include
from . import views
app_name = 'Account'
urlpatterns = [
    path('', views.index, name='index'),
    path('affiche/', views.affiche, name='affiche'),
    path('bonjour/<str:classe>/', views.bonjour, name='bonjour'),
    path('medecins/', views.ListMedecin.as_view(), name='list_medecins'),
    path('medecins/<int:doctor_id>/', views.DetailMedecin, name='detail_medecin'),
    path('patients/', views.ListPatient.as_view(), name='list_patients'),
    path('patients/<int:patient_id>/rendez-vous/', views.MesRdv.as_view(), name='mes_rdv'),
    path(
        'patients/<int:patient_id>/rendez-vous/<int:pk>/modifier/',
        views.UpdateRdv.as_view(),
        name='update_rdv',
    ),
    path(
        'patients/<int:patient_id>/rendez-vous/<int:appointment_id>/annuler/',
        views.AnnulerRdv,
        name='annuler_rdv',
    ),
    path(
        'patients/<int:patient_id>/rendez-vous/<int:pk>/supprimer/',
        views.DeleteRdv.as_view(),
        name='delete_rdv',
    ),
]