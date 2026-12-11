from __future__ import annotations
from typing import TYPE_CHECKING
from entity.person import Person
from exception.exceptions import RiderUnavailableError

if TYPE_CHECKING:
    from entity.order import Order


class Rider(Person):
    def __init__(
        self,
        rider_id: int | None = None,
        first_name: str = "",
        last_name: str = "",
        phone: str = "",
        vehicle_type: str = "",
        status: str = "AVAILABLE",
        current_order: Order | None = None,
    ) -> None:
        super().__init__(first_name=first_name, last_name=last_name, phone=phone)
        self._rider_id = rider_id
        self._vehicle_type = vehicle_type
        self._status = status or "AVAILABLE"
        self._current_order = current_order

    @property
    def rider_id(self) -> int | None:
        return self._rider_id

    @rider_id.setter
    def rider_id(self, value: int | None) -> None:
        self._rider_id = value

    @property
    def vehicle_type(self) -> str:
        return self._vehicle_type

    @vehicle_type.setter
    def vehicle_type(self, value: str) -> None:
        self._vehicle_type = str(value).strip()

    @property
    def status(self) -> str:
        return self._status

    @status.setter
    def status(self, value: str) -> None:
        self._status = str(value).strip()

    @property
    def current_order(self) -> Order | None:
        return self._current_order

    @current_order.setter
    def current_order(self, value: Order | None) -> None:
        self._current_order = value

    def accept_order(self, order: Order) -> None:
        if self._status.upper() == "BUSY":
            raise RiderUnavailableError(f"Rider #{self._rider_id} is BUSY and cannot accept a new order.")
        self._status = "BUSY"
        self._current_order = order

    def assign_delivery(self) -> None:
        if self._status.upper() != "AVAILABLE":
            raise RiderUnavailableError(f"Rider #{self._rider_id} is currently {self._status}.")
        self._status = "BUSY"

    def complete_delivery(self) -> None:
        self._status = "AVAILABLE"
        self._current_order = None

    def get_role_details(self) -> str:
        return f"Rider #{self._rider_id}: {self.get_full_name()} [{self._vehicle_type}] - {self._status}"