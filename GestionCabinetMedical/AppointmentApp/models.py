from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models
from django.utils import timezone


class Appointment(models.Model):
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'En attente'
        CONFIRMED = 'CONFIRMED', 'Confirmé'
        CANCELLED = 'CANCELLED', 'Annulé'

    doctor = models.ForeignKey('AccountApp.Doctor', on_delete=models.CASCADE,
                               related_name='appointments')
    patient = models.ForeignKey('AccountApp.Patient', on_delete=models.CASCADE,
                                related_name='appointments')
    appointment_date = models.DateTimeField()
    duration_minutes = models.PositiveIntegerField(default=30)
    reason = models.TextField()
    prescription = models.FileField(
        upload_to='prescriptions/', blank=True,
        validators=[FileExtensionValidator(allowed_extensions=['pdf'])])
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['appointment_date']
        constraints = [
            models.UniqueConstraint(fields=['doctor', 'appointment_date'],
                                    name='unique_doctor_appointment_date'),
        ]

    def __str__(self):
        if not self.appointment_date:
            return 'Nouveau rendez-vous'
        when = timezone.localtime(self.appointment_date).strftime('%d/%m/%Y %H:%M')
        return f"{self.patient} - {self.doctor} - {when}"

    def clean(self):
        """Date postérieure à maintenant, uniquement à la création ou si la date change
        (un rendez-vous passé reste modifiable : ordonnance, statut...)."""
        if not self.appointment_date:
            return
        previous = None
        if self.pk:
            previous = (Appointment.objects.filter(pk=self.pk)
                        .values_list('appointment_date', flat=True).first())
        # Comparaison à la seconde près : le formulaire admin n'affiche pas les microsecondes
        changed = previous is None or \
            previous.replace(microsecond=0) != self.appointment_date.replace(microsecond=0)
        if changed and self.appointment_date <= timezone.now():
            raise ValidationError({'appointment_date':
                                   "La date du rendez-vous doit être postérieure à maintenant."})
