from decimal import Decimal
from exception.exceptions import InvalidMenuItemError


class MenuItem:
    def __init__(
        self,
        item_id: int | None = None,
        restaurant_id: int | None = None,
        item_name: str = "",
        price: Decimal = Decimal("0.00"),
    ) -> None:
        self._item_id = item_id
        self._restaurant_id = restaurant_id
        self._item_name = item_name
        self._price = Decimal("0.00")
        self.price = price

    @property
    def item_id(self) -> int | None:
        return self._item_id

    @item_id.setter
    def item_id(self, value: int | None) -> None:
        self._item_id = value

    @property
    def restaurant_id(self) -> int | None:
        return self._restaurant_id

    @restaurant_id.setter
    def restaurant_id(self, value: int | None) -> None:
        self._restaurant_id = value

    @property
    def item_name(self) -> str:
        return self._item_name

    @item_name.setter
    def item_name(self, value: str) -> None:
        self._item_name = str(value).strip()

    @property
    def price(self) -> Decimal:
        return self._price

    @price.setter
    def price(self, value: Decimal) -> None:
        dec = Decimal(str(value))
        if dec < Decimal("0.00"):
            raise InvalidMenuItemError("Menu item price must be non-negative.")
        self._price = dec.quantize(Decimal("0.01"))

    def update_price(self, new_price: Decimal) -> None:
        dec = Decimal(str(new_price))
        if dec < Decimal("0.00"):
            raise InvalidMenuItemError("New menu item price must be non-negative.")
        self._price = dec.quantize(Decimal("0.01"))