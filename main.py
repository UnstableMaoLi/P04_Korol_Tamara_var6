"""Три юз-кейси варіанта 6 та один контрольований випадок помилки."""

from datetime import datetime

from inpatient import CapacityError, Hospital, Patient, Ward


def main() -> None:
    hospital = Hospital([Ward("П-101", 2), Ward("П-102", 1)])
    tamara = Patient("P001", "Іваненко Марія")
    maksym = Patient("P002", "Петренко Максим")
    olena = Patient("P003", "Шевченко Олена")
    admitted_at = datetime(2026, 12, 7, 9, 0)

    print("Юз-кейс 1. Госпіталізація пацієнта в палату")
    hospital.hospitalize("П-101", tamara, admitted_at)
    hospital.hospitalize("П-101", maksym, datetime(2026, 12, 7, 9, 15))
    print("  Госпіталізовано: Іваненко Марія та Петренко Максим (2 з 2 ліжок)")
    print("  Перевірка правила: третя госпіталізація до заповненої палати")
    try:
        hospital.hospitalize("П-101", olena, datetime(2026, 12, 7, 9, 30))
    except CapacityError as exc:
        print(f"  Очікувана помилка {type(exc).__name__}: {exc}")

    print("Юз-кейс 2. Виписка пацієнта")
    record = hospital.discharge("P002", datetime(2026, 12, 7, 15, 0))
    print(f"  Виписано: {record.patient.full_name}, час: {record.discharged_at:%d.%m.%Y %H:%M}")

    print("Юз-кейс 3. Вільні ліжка за палатами")
    for ward_id, free_count in hospital.available_beds_by_ward().items():
        print(f"  {ward_id}: вільних місць — {free_count}")


if __name__ == "__main__":
    main()
