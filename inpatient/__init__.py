"""Навчальний модуль обліку госпіталізацій у палатах стаціонару."""

from .errors import CapacityError, HospitalizationError, NoActiveHospitalizationError
from .models import Hospital, Hospitalization, Patient, Ward

__all__ = [
    "CapacityError",
    "HospitalizationError",
    "NoActiveHospitalizationError",
    "Hospital",
    "Hospitalization",
    "Patient",
    "Ward",
]
