from abc import ABC, abstractmethod
from decimal import Decimal
from entity.customer import Customer
from entity.menu_item import MenuItem
from entity.order import Order
from entity.order_item import OrderItem
from entity.restaurant import Restaurant
from entity.rider import Rider


class ICustomerService(ABC):
    @abstractmethod
    def get_customer_by_id(self, customer_id: int) -> Customer | None: ...

    @abstractmethod
    def get_all_customers(self) -> list[Customer]: ...

    @abstractmethod
    def add_customer(self, customer_data: Customer) -> Customer: ...

    @abstractmethod
    def update_customer(self, customer_data: Customer) -> bool: ...

    @abstractmethod
    def delete_customer(self, customer_id: int) -> bool: ...


class IRestaurantService(ABC):
    @abstractmethod
    def get_restaurant_by_id(self, restaurant_id: int) -> Restaurant | None: ...

    @abstractmethod
    def get_all_restaurants(self) -> list[Restaurant]: ...

    @abstractmethod
    def add_restaurant(self, restaurant_data: Restaurant) -> Restaurant: ...

    @abstractmethod
    def update_restaurant(self, restaurant_data: Restaurant) -> bool: ...

    @abstractmethod
    def delete_restaurant(self, restaurant_id: int) -> bool: ...


class IMenuItemService(ABC):
    @abstractmethod
    def get_menu_item_by_id(self, menu_item_id: int) -> MenuItem | None: ...

    @abstractmethod
    def get_all_menu_items(self) -> list[MenuItem]: ...

    @abstractmethod
    def add_menu_item(self, menu_item_data: MenuItem) -> MenuItem: ...

    @abstractmethod
    def update_menu_item(self, menu_item_data: MenuItem) -> bool: ...

    @abstractmethod
    def delete_menu_item(self, menu_item_id: int) -> bool: ...


class IRiderService(ABC):
    @abstractmethod
    def get_rider_by_id(self, rider_id: int) -> Rider | None: ...

    @abstractmethod
    def get_all_riders(self) -> list[Rider]: ...

    @abstractmethod
    def add_rider(self, rider_data: Rider) -> Rider: ...

    @abstractmethod
    def update_rider(self, rider_data: Rider) -> bool: ...

    @abstractmethod
    def delete_rider(self, rider_id: int) -> bool: ...

    @abstractmethod
    def assign_rider(self, order: Order, rider: Rider) -> Rider: ...


class IOrderService(ABC):
    @abstractmethod
    def get_order_by_id(self, order_id: int) -> Order | None: ...

    @abstractmethod
    def get_all_orders(self) -> list[Order]: ...

    @abstractmethod
    def add_order(self, order_data: Order) -> Order: ...

    @abstractmethod
    def update_order(self, order_data: Order) -> bool: ...

    @abstractmethod
    def delete_order(self, order_id: int) -> bool: ...

    @abstractmethod
    def calculate_order_total(self, order_id: int) -> Decimal: ...

    @abstractmethod
    def place_order(self, order: Order, available_menu_items: list[MenuItem] | None = None, payment_approved: bool = True) -> Order: ...

    @abstractmethod
    def charge_payment(self, order: Order, payment_approved: bool = True) -> bool: ...

    @abstractmethod
    def check_delivery_timeouts(self, max_minutes: int = 45) -> list[Order]: ...


class IOrderItemService(ABC):
    @abstractmethod
    def get_order_item_by_id(self, order_item_id: int) -> OrderItem | None: ...

    @abstractmethod
    def get_all_order_items(self) -> list[OrderItem]: ...

    @abstractmethod
    def add_order_item(self, order_item_data: OrderItem) -> OrderItem: ...

    @abstractmethod
    def update_order_item(self, order_item_data: OrderItem) -> bool: ...

    @abstractmethod
    def delete_order_item(self, order_item_id: int) -> bool: ...