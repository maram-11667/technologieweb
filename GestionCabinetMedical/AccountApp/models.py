from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.core.validators import MinLengthValidator, RegexValidator
from django.db import models
from django.utils import timezone


def validate_past_date(value):
    """La date de naissance doit être antérieure à la date du jour."""
    if value >= timezone.localdate():
        raise ValidationError("La date de naissance doit être antérieure à aujourd'hui.")


phone_validator = RegexValidator(r'^\d{8}$', 'Le numéro de téléphone doit contenir exactement 8 chiffres.')


class User(AbstractUser):
    """Modèle utilisateur du projet (point d'extension). Aucun champ ajouté."""
    pass


class Specialty(models.Model):
    name = models.CharField(max_length=100)

    class Meta:
        verbose_name_plural = 'specialties'

    def __str__(self):
        return self.name


class Doctor(User):  # héritage multi-tables : lien user_ptr
    license_number = models.CharField(
        max_length=6, unique=True, validators=[MinLengthValidator(6)],
        help_text="Numéro d'inscription à l'ordre (6 caractères).")
    phone = models.CharField(max_length=8, validators=[phone_validator])
    specialties = models.ManyToManyField(Specialty, related_name='doctors', blank=True)

    def __str__(self):
        return f"Dr {self.get_full_name() or self.username}"


class Patient(User):  # héritage multi-tables : lien user_ptr
    national_id = models.CharField(
        "CIN", max_length=8, unique=True,
        validators=[RegexValidator(r'^\d{8}$', 'Le CIN doit contenir exactement 8 chiffres.')])
    phone = models.CharField(max_length=8, validators=[phone_validator])
    birth_date = models.DateField(validators=[validate_past_date])

    def __str__(self):
        return self.get_full_name() or self.username
