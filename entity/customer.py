from __future__ import annotations
from typing import TYPE_CHECKING
from entity.person import Person

if TYPE_CHECKING:
    from entity.order import Order


class Customer(Person):
    def __init__(
        self,
        customer_id: int | None = None,
        first_name: str = "",
        last_name: str = "",
        phone: str = "",
        address: str = "",
        order_history: list[Order] | None = None,
    ) -> None:
        super().__init__(first_name=first_name, last_name=last_name, phone=phone)
        self._customer_id = customer_id
        self._address = address
        self._order_history: list[Order] = list(order_history) if order_history else []

    @property
    def customer_id(self) -> int | None:
        return self._customer_id

    @customer_id.setter
    def customer_id(self, value: int | None) -> None:
        self._customer_id = value

    @property
    def address(self) -> str:
        return self._address

    @address.setter
    def address(self, value: str) -> None:
        self._address = str(value).strip()

    @property
    def order_history(self) -> list[Order]:
        return self._order_history

    @order_history.setter
    def order_history(self, value: list[Order]) -> None:
        self._order_history = list(value)

    @property
    def orders(self) -> list[Order]:
        return self._order_history

    def place_order(self, order: Order) -> None:
        order.customer = self
        if order not in self._order_history:
            self._order_history.append(order)

    def get_role_details(self) -> str:
        return f"Customer #{self._customer_id}: {self.get_full_name()} ({self._phone}, {self._address})"