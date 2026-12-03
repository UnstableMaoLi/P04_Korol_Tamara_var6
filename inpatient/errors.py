"""Конкретні помилки порушення правил роботи стаціонару."""


class HospitalizationError(ValueError):
    """Базова помилка некоректної госпіталізації або виписки."""


class CapacityError(HospitalizationError):
    """У палаті немає вільних ліжок."""


class NoActiveHospitalizationError(HospitalizationError):
    """Пацієнт не має активної госпіталізації."""
