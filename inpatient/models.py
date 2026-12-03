"""Чотири предметні класи модуля обліку палат стаціонару.

Лише стандартна бібліотека Python; жодного input(), print() або datetime.now().
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Iterable

from .errors import CapacityError, HospitalizationError, NoActiveHospitalizationError


@dataclass(frozen=True, slots=True)
class Patient:
    """Пацієнт з унікальним у межах лікарні ідентифікатором."""

    patient_id: str
    full_name: str

    def __post_init__(self) -> None:
        if not isinstance(self.patient_id, str) or not self.patient_id.strip():
            raise ValueError("Ідентифікатор пацієнта має бути непорожнім рядком")
        if not isinstance(self.full_name, str) or not self.full_name.strip():
            raise ValueError("ПІБ пацієнта має бути непорожнім рядком")


@dataclass(slots=True)
class Hospitalization:
    """Один період перебування пацієнта в палаті."""

    patient: Patient
    admitted_at: datetime
    discharged_at: datetime | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.patient, Patient):
            raise TypeError("patient має бути об'єктом Patient")
        if not isinstance(self.admitted_at, datetime):
            raise TypeError("admitted_at має бути datetime")
        if self.discharged_at is not None:
            if not isinstance(self.discharged_at, datetime):
                raise TypeError("discharged_at має бути datetime")
            if self.discharged_at < self.admitted_at:
                raise HospitalizationError("Виписка не може передувати госпіталізації")

    def is_active(self) -> bool:
        return self.discharged_at is None

    def discharge(self, at: datetime) -> None:
        """Закрити госпіталізацію, зберігши час, переданий викликачем."""
        if not isinstance(at, datetime):
            raise TypeError("Час виписки має бути datetime")
        if not self.is_active():
            raise HospitalizationError("Госпіталізацію вже завершено")
        if at < self.admitted_at:
            raise HospitalizationError("Виписка не може передувати госпіталізації")
        self.discharged_at = at


@dataclass(slots=True)
class Ward:
    """Палата з фіксованою кількістю ліжок і журналом госпіталізацій."""

    ward_id: str
    capacity: int
    _hospitalizations: list[Hospitalization] = field(default_factory=list, init=False, repr=False)

    def __post_init__(self) -> None:
        if not isinstance(self.ward_id, str) or not self.ward_id.strip():
            raise ValueError("Номер палати має бути непорожнім рядком")
        if type(self.capacity) is not int or self.capacity <= 0:
            raise ValueError("Кількість ліжок має бути додатним цілим числом")

    def active_hospitalizations(self) -> tuple[Hospitalization, ...]:
        return tuple(item for item in self._hospitalizations if item.is_active())

    def available_beds(self) -> int:
        return self.capacity - len(self.active_hospitalizations())

    def admit(self, patient: Patient, at: datetime) -> Hospitalization:
        if not isinstance(patient, Patient):
            raise TypeError("patient має бути об'єктом Patient")
        if not isinstance(at, datetime):
            raise TypeError("Час госпіталізації має бути datetime")
        if any(item.patient.patient_id == patient.patient_id for item in self.active_hospitalizations()):
            raise HospitalizationError("Пацієнт уже перебуває в цій палаті")
        if self.available_beds() == 0:
            raise CapacityError(f"Палата {self.ward_id} заповнена: вільних ліжок немає")
        item = Hospitalization(patient=patient, admitted_at=at)
        self._hospitalizations.append(item)
        return item

    def discharge(self, patient_id: str, at: datetime) -> Hospitalization:
        for item in self.active_hospitalizations():
            if item.patient.patient_id == patient_id:
                item.discharge(at)
                return item
        raise NoActiveHospitalizationError(f"Пацієнт {patient_id} не перебуває в палаті {self.ward_id}")

    def hospitalization_history(self) -> tuple[Hospitalization, ...]:
        return tuple(self._hospitalizations)


class Hospital:
    """Керує палатами і запобігає одночасному розміщенню пацієнта двічі."""

    def __init__(self, wards: Iterable[Ward]) -> None:
        self._wards: dict[str, Ward] = {}
        for ward in wards:
            if not isinstance(ward, Ward):
                raise TypeError("Кожна палата має бути об'єктом Ward")
            if ward.ward_id in self._wards:
                raise ValueError(f"Палата {ward.ward_id} задана двічі")
            self._wards[ward.ward_id] = ward
        if not self._wards:
            raise ValueError("Лікарня повинна містити хоча б одну палату")

    def hospitalize(self, ward_id: str, patient: Patient, at: datetime) -> Hospitalization:
        """Юз-кейс 1: поселити пацієнта без перевищення місткості палати."""
        if ward_id not in self._wards:
            raise ValueError(f"Палату {ward_id} не знайдено")
        if not isinstance(patient, Patient):
            raise TypeError("patient має бути об'єктом Patient")
        if any(
            item.patient.patient_id == patient.patient_id
            for ward in self._wards.values()
            for item in ward.active_hospitalizations()
        ):
            raise HospitalizationError(f"Пацієнт {patient.patient_id} уже госпіталізований")
        return self._wards[ward_id].admit(patient, at)

    def discharge(self, patient_id: str, at: datetime) -> Hospitalization:
        """Юз-кейс 2: виписати госпіталізованого пацієнта."""
        for ward in self._wards.values():
            if any(item.patient.patient_id == patient_id for item in ward.active_hospitalizations()):
                return ward.discharge(patient_id, at)
        raise NoActiveHospitalizationError(f"Активної госпіталізації пацієнта {patient_id} немає")

    def available_beds_by_ward(self) -> dict[str, int]:
        """Юз-кейс 3: повернути кількість вільних ліжок у кожній палаті."""
        return {ward_id: self._wards[ward_id].available_beds() for ward_id in sorted(self._wards)}
