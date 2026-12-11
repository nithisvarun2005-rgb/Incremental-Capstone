from datetime import datetime
from decimal import Decimal
from entity.customer import Customer
from entity.order_item import OrderItem
from entity.restaurant import Restaurant
from entity.rider import Rider
from exception.exceptions import EmptyOrderError, RiderUnavailableError


class Order:
    def __init__(
        self,
        order_id: int | None = None,
        customer: Customer | None = None,
        restaurant: Restaurant | None = None,
        items: list[OrderItem] | None = None,
        rider: Rider | None = None,
        order_date: datetime | None = None,
        status: str = "Placed",
        total_amount: Decimal = Decimal("0.00"),
        delivered_at: datetime | None = None,
    ) -> None:
        self._order_id = order_id
        self._customer = customer
        self._restaurant = restaurant
        self._items: list[OrderItem] = list(items) if items else []
        self._rider = rider
        self._order_date = order_date or datetime.now()
        self._status = status or "Placed"
        self._total_amount = Decimal(str(total_amount)).quantize(Decimal("0.01"))
        self._delivered_at = delivered_at

    @property
    def order_id(self) -> int | None:
        return self._order_id

    @order_id.setter
    def order_id(self, value: int | None) -> None:
        self._order_id = value

    @property
    def customer(self) -> Customer | None:
        return self._customer

    @customer.setter
    def customer(self, value: Customer | None) -> None:
        self._customer = value

    @property
    def restaurant(self) -> Restaurant | None:
        return self._restaurant

    @restaurant.setter
    def restaurant(self, value: Restaurant | None) -> None:
        self._restaurant = value

    @property
    def items(self) -> list[OrderItem]:
        return self._items

    @items.setter
    def items(self, value: list[OrderItem]) -> None:
        self._items = list(value)

    @property
    def rider(self) -> Rider | None:
        return self._rider

    @rider.setter
    def rider(self, value: Rider | None) -> None:
        self._rider = value

    @property
    def order_date(self) -> datetime:
        return self._order_date

    @order_date.setter
    def order_date(self, value: datetime) -> None:
        self._order_date = value

    @property
    def status(self) -> str:
        return self._status

    @status.setter
    def status(self, value: str) -> None:
        self._status = str(value).strip()

    @property
    def total_amount(self) -> Decimal:
        return self._total_amount

    @total_amount.setter
    def total_amount(self, value: Decimal) -> None:
        self._total_amount = Decimal(str(value)).quantize(Decimal("0.01"))

    @property
    def delivered_at(self) -> datetime | None:
        return self._delivered_at

    @delivered_at.setter
    def delivered_at(self, value: datetime | None) -> None:
        self._delivered_at = value

    def calculate_total(self) -> Decimal:
        if not self._items:
            raise EmptyOrderError("Order must contain at least one item.")
        total = sum((item.subtotal() for item in self._items), Decimal("0.00"))
        self._total_amount = total.quantize(Decimal("0.01"))
        return self._total_amount

    def assign_rider(self, rider: Rider) -> None:
        if not self._items:
            raise EmptyOrderError("Order must contain at least one item.")
        if rider.status.upper() == "BUSY":
            raise RiderUnavailableError(f"Rider #{rider.rider_id} is already BUSY.")
        rider.assign_delivery()
        rider.current_order = self
        self._rider = rider
        if self._status == "Placed":
            self._status = "OutForDelivery"

    def mark_delivered(self) -> None:
        self._status = "Delivered"
        self._delivered_at = datetime.now()
        if self._rider is not None:
            self._rider.complete_delivery()