from __future__ import annotations
from typing import TYPE_CHECKING
from exception.exceptions import RestaurantAtCapacityError

if TYPE_CHECKING:
    from entity.menu_item import MenuItem
    from entity.order import Order


class Restaurant:
    def __init__(
        self,
        restaurant_id: int | None = None,
        name: str = "",
        cuisine: str = "",
        city: str = "",
        capacity_per_hour: int = 50,
        current_queue_size: int = 0,
        menu: list[MenuItem] | None = None,
    ) -> None:
        self._restaurant_id = restaurant_id
        self._name = name
        self._cuisine = cuisine
        self._city = city
        self._capacity_per_hour = 50
        self._current_queue_size = 0
        self._menu: list[MenuItem] = list(menu) if menu else []
        self.capacity_per_hour = capacity_per_hour
        self.current_queue_size = current_queue_size

    @property
    def restaurant_id(self) -> int | None:
        return self._restaurant_id

    @restaurant_id.setter
    def restaurant_id(self, value: int | None) -> None:
        self._restaurant_id = value

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        self._name = str(value).strip()

    @property
    def cuisine(self) -> str:
        return self._cuisine

    @cuisine.setter
    def cuisine(self, value: str) -> None:
        self._cuisine = str(value).strip()

    @property
    def city(self) -> str:
        return self._city

    @city.setter
    def city(self, value: str) -> None:
        self._city = str(value).strip()

    @property
    def capacity_per_hour(self) -> int:
        return self._capacity_per_hour

    @capacity_per_hour.setter
    def capacity_per_hour(self, value: int) -> None:
        if int(value) < 0:
            raise ValueError("Capacity per hour cannot be negative.")
        self._capacity_per_hour = int(value)

    @property
    def current_queue_size(self) -> int:
        return self._current_queue_size

    @current_queue_size.setter
    def current_queue_size(self, value: int) -> None:
        if int(value) < 0:
            raise ValueError("Current queue size cannot be negative.")
        if int(value) > self._capacity_per_hour:
            raise RestaurantAtCapacityError(
                f"Restaurant '{self._name}' queue size ({value}) cannot exceed capacity ({self._capacity_per_hour})."
            )
        self._current_queue_size = int(value)

    @property
    def menu(self) -> list[MenuItem]:
        return self._menu

    @menu.setter
    def menu(self, value: list[MenuItem]) -> None:
        self._menu = list(value)

    def is_at_capacity(self) -> bool:
        return self._current_queue_size >= self._capacity_per_hour

    def accept_order(self, order: Order) -> None:
        if self.is_at_capacity():
            raise RestaurantAtCapacityError(
                f"Restaurant '{self._name}' has reached hourly capacity ({self._capacity_per_hour})."
            )
        order.restaurant = self
        self._current_queue_size += 1