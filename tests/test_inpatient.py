"""Unit-тести доменних класів: main.py не імпортується."""

from datetime import datetime, timedelta

import pytest

from inpatient import (
    CapacityError,
    Hospital,
    HospitalizationError,
    NoActiveHospitalizationError,
    Patient,
    Ward,
)


T0 = datetime(2026, 12, 7, 9, 0)


def test_use_case_1_hospitalize_patient() -> None:
    hospital = Hospital([Ward("101", 2)])
    record = hospital.hospitalize("101", Patient("P1", "Іваненко Марія"), T0)
    assert record.patient.patient_id == "P1"
    assert record.admitted_at == T0
    assert record.is_active()
    assert hospital.available_beds_by_ward() == {"101": 1}


def test_use_case_2_discharge_patient() -> None:
    hospital = Hospital([Ward("101", 1)])
    hospital.hospitalize("101", Patient("P1", "Іваненко Марія"), T0)
    result = hospital.discharge("P1", T0 + timedelta(hours=4))
    assert not result.is_active()
    assert result.discharged_at == T0 + timedelta(hours=4)
    assert hospital.available_beds_by_ward() == {"101": 1}


def test_use_case_3_list_available_beds_in_all_wards() -> None:
    hospital = Hospital([Ward("B", 3), Ward("A", 1)])
    hospital.hospitalize("A", Patient("P1", "Іваненко Марія"), T0)
    hospital.hospitalize("B", Patient("P2", "Петренко Максим"), T0)
    assert hospital.available_beds_by_ward() == {"A": 0, "B": 2}


def test_capacity_rule_violation_raises_specific_exception() -> None:
    hospital = Hospital([Ward("101", 1)])
    hospital.hospitalize("101", Patient("P1", "Іваненко Марія"), T0)
    with pytest.raises(CapacityError, match="заповнена"):
        hospital.hospitalize("101", Patient("P2", "Петренко Максим"), T0)
    assert hospital.available_beds_by_ward() == {"101": 0}


def test_exact_capacity_boundary_two_patients_in_two_beds() -> None:
    hospital = Hospital([Ward("101", 2)])
    hospital.hospitalize("101", Patient("P1", "Іваненко Марія"), T0)
    hospital.hospitalize("101", Patient("P2", "Петренко Максим"), T0)
    assert hospital.available_beds_by_ward()["101"] == 0


def test_duplicate_active_admission_in_other_ward_rejected() -> None:
    hospital = Hospital([Ward("101", 1), Ward("102", 1)])
    hospital.hospitalize("101", Patient("P1", "Іваненко Марія"), T0)
    with pytest.raises(HospitalizationError, match="уже госпіталізований"):
        hospital.hospitalize("102", Patient("P1", "Іваненко Марія"), T0)
    assert hospital.available_beds_by_ward() == {"101": 0, "102": 1}


def test_discharge_without_hospitalization_raises() -> None:
    hospital = Hospital([Ward("101", 1)])
    with pytest.raises(NoActiveHospitalizationError):
        hospital.discharge("P99", T0)


def test_discharge_before_admission_is_rejected_without_mutation() -> None:
    hospital = Hospital([Ward("101", 1)])
    record = hospital.hospitalize("101", Patient("P1", "Іваненко Марія"), T0)
    with pytest.raises(HospitalizationError, match="передувати"):
        hospital.discharge("P1", T0 - timedelta(minutes=1))
    assert record.is_active()
    assert hospital.available_beds_by_ward() == {"101": 0}


def test_readmission_after_discharge_preserves_history() -> None:
    ward = Ward("101", 1)
    hospital = Hospital([ward])
    patient = Patient("P1", "Іваненко Марія")
    first = hospital.hospitalize("101", patient, T0)
    hospital.discharge("P1", T0 + timedelta(hours=2))
    second = hospital.hospitalize("101", patient, T0 + timedelta(days=1))
    assert first is not second
    assert not first.is_active() and second.is_active()
    assert len(ward.hospitalization_history()) == 2


@pytest.mark.parametrize("capacity", [0, -1, 1.5, True])
def test_ward_rejects_invalid_capacities(capacity: object) -> None:
    with pytest.raises(ValueError, match="додатним цілим"):
        Ward("101", capacity)  # type: ignore[arg-type]


def test_duplicate_ward_ids_rejected() -> None:
    with pytest.raises(ValueError, match="двічі"):
        Hospital([Ward("101", 1), Ward("101", 2)])
