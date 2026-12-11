from decimal import Decimal
from entity.menu_item import MenuItem
from exception.exceptions import InvalidMenuItemError


class OrderItem:
    def __init__(
        self,
        order_item_id: int | None = None,
        order_id: int | None = None,
        menu_item: MenuItem | None = None,
        quantity: int = 1,
    ) -> None:
        self._order_item_id = order_item_id
        self._order_id = order_id
        self._menu_item = menu_item
        self._quantity = 1
        self.quantity = quantity

    @property
    def order_item_id(self) -> int | None:
        return self._order_item_id

    @order_item_id.setter
    def order_item_id(self, value: int | None) -> None:
        self._order_item_id = value

    @property
    def order_id(self) -> int | None:
        return self._order_id

    @order_id.setter
    def order_id(self, value: int | None) -> None:
        self._order_id = value

    @property
    def menu_item(self) -> MenuItem | None:
        return self._menu_item

    @menu_item.setter
    def menu_item(self, value: MenuItem | None) -> None:
        self._menu_item = value

    @property
    def quantity(self) -> int:
        return self._quantity

    @quantity.setter
    def quantity(self, value: int) -> None:
        qty = int(value)
        if qty <= 0:
            raise InvalidMenuItemError("Quantity must be greater than zero.")
        self._quantity = qty

    def subtotal(self) -> Decimal:
        if self._quantity <= 0:
            raise InvalidMenuItemError("Quantity must be greater than zero.")
        if self._menu_item is None:
            return Decimal("0.00")
        return (Decimal(str(self._menu_item.price)) * Decimal(self._quantity)).quantize(Decimal("0.01"))

    def get_subtotal(self) -> Decimal:
        return self.subtotal()