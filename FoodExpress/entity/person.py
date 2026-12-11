from abc import ABC, abstractmethod


class Person(ABC):
    def __init__(self, first_name: str = "", last_name: str = "", phone: str = "") -> None:
        self._first_name = ""
        self._last_name = ""
        self._phone = ""
        self.first_name = first_name
        self.last_name = last_name
        if phone:
            self.phone = phone

    @property
    def first_name(self) -> str:
        return self._first_name

    @first_name.setter
    def first_name(self, value: str) -> None:
        self._first_name = str(value).strip()

    @property
    def last_name(self) -> str:
        return self._last_name

    @last_name.setter
    def last_name(self, value: str) -> None:
        self._last_name = str(value).strip()

    @property
    def phone(self) -> str:
        return self._phone

    @phone.setter
    def phone(self, value: str) -> None:
        cleaned = str(value).strip()
        if not cleaned:
            raise ValueError("Phone number must be non-blank.")
        self._phone = cleaned

    def get_full_name(self) -> str:
        return f"{self._first_name} {self._last_name}".strip()

    @abstractmethod
    def get_role_details(self) -> str: ...