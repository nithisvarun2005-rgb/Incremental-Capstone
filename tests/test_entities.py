from decimal import Decimal
import pytest
from entity.customer import Customer
from entity.menu_item import MenuItem
from entity.order import Order
from entity.order_item import OrderItem
from entity.person import Person
from entity.restaurant import Restaurant
from entity.rider import Rider
from exception.exceptions import (
    EmptyOrderError,
    InvalidMenuItemError,
    RestaurantAtCapacityError,
    RiderUnavailableError,
)


def test_person_polymorphism_and_full_name():
    customer = Customer(
        customer_id=1,
        first_name="Rahul",
        last_name="Kumar",
        phone="9876543210",
        address="Chennai",
    )
    rider = Rider(
        rider_id=1,
        first_name="Arjun",
        last_name="Kumar",
        phone="9876500001",
        vehicle_type="Bike",
        status="AVAILABLE",
    )
    assert customer.get_full_name() == "Rahul Kumar"
    assert rider.get_full_name() == "Arjun Kumar"

    people: list[Person] = [customer, rider]
    role_lines = [person.get_role_details() for person in people]
    assert role_lines[0].startswith("Customer #1:")
    assert role_lines[1].startswith("Rider #1:")


def test_order_calculation_assignment_and_delivery():
    customer = Customer(
        customer_id=1,
        first_name="Rahul",
        last_name="Kumar",
        phone="9876543210",
        address="Chennai",
    )
    restaurant = Restaurant(
        restaurant_id=1,
        name="Annapoorna",
        cuisine="South Indian",
        city="Chennai",
        capacity_per_hour=5,
        current_queue_size=1,
    )
    item = MenuItem(
        item_id=1,
        restaurant_id=1,
        item_name="Masala Dosa",
        price=Decimal("80.00"),
    )
    item.update_price(Decimal("90.00"))
    line_item = OrderItem(order_item_id=1, menu_item=item, quantity=2)
    rider = Rider(
        rider_id=1,
        first_name="Arjun",
        last_name="Kumar",
        phone="9876500001",
        vehicle_type="Bike",
        status="AVAILABLE",
    )

    order = Order(order_id=1, customer=customer, restaurant=restaurant, items=[line_item])
    customer.place_order(order)
    assert order in customer.order_history
    assert order.calculate_total() == Decimal("180.00")

    assert not restaurant.is_at_capacity()
    restaurant.accept_order(order)
    assert restaurant.current_queue_size == 2

    order.assign_rider(rider)
    assert rider.status == "BUSY"
    assert order.status == "OutForDelivery"

    order.mark_delivered()
    assert order.status == "Delivered"
    assert rider.status == "AVAILABLE"


def test_empty_order_and_busy_rider_exceptions():
    empty_order = Order(order_id=99)
    with pytest.raises(EmptyOrderError):
        empty_order.calculate_total()

    busy_rider = Rider(
        rider_id=2,
        first_name="Suresh",
        last_name="Babu",
        phone="9876500002",
        vehicle_type="Scooter",
        status="BUSY",
    )
    valid_order = Order(
        order_id=100,
        items=[OrderItem(menu_item=MenuItem(item_id=1, price=Decimal("50.00")), quantity=1)],
    )
    with pytest.raises(RiderUnavailableError):
        valid_order.assign_rider(busy_rider)


def test_restaurant_capacity_and_validation_rules():
    full_rest = Restaurant(
        restaurant_id=1,
        name="Full House",
        capacity_per_hour=1,
        current_queue_size=1,
    )
    assert full_rest.is_at_capacity()
    with pytest.raises(RestaurantAtCapacityError):
        full_rest.accept_order(Order(order_id=2))

    with pytest.raises(InvalidMenuItemError):
        OrderItem(menu_item=MenuItem(item_id=1, price=Decimal("40.00")), quantity=0)

    with pytest.raises(ValueError):
        Customer(first_name="Test", last_name="User", phone="   ", address="Chennai")


@pytest.mark.parametrize("qty,expected_subtotal", [(1, Decimal("40.00")), (2, Decimal("80.00")), (5, Decimal("200.00"))])
def test_order_item_subtotal_parameterized(qty: int, expected_subtotal: Decimal):
    item = MenuItem(item_id=1, restaurant_id=1, item_name="Idli", price=Decimal("40.00"))
    line = OrderItem(menu_item=item, quantity=qty)
    assert line.subtotal() == expected_subtotal