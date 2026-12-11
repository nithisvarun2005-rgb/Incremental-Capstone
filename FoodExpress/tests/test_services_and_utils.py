from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path
from unittest.mock import MagicMock
import pytest
from dao.interfaces import IOrderService
from dao.order_service import OrderService
from dao.report_generator import ReportGenerator
from dao.rider_service import RiderService
from entity.customer import Customer
from entity.menu_item import MenuItem
from entity.order import Order
from entity.order_item import OrderItem
from entity.restaurant import Restaurant
from entity.rider import Rider
from exception.exceptions import (
    DeliveryTimeoutError,
    InvalidMenuItemError,
    OrderNotFoundError,
    PaymentDeclinedError,
    RestaurantAtCapacityError,
)
from util.property_util import PropertyUtil


def _mocked_order_service() -> tuple[OrderService, MagicMock]:
    db = MagicMock()
    db.session.return_value.__enter__.return_value = (MagicMock(), MagicMock())
    db.session.return_value.__exit__.return_value = False
    return OrderService(db_context=db), db


def test_tc02_restaurant_at_capacity_in_service():
    svc, _ = _mocked_order_service()
    rest = Restaurant(restaurant_id=1, name="Annapoorna", capacity_per_hour=1, current_queue_size=1)
    item = MenuItem(item_id=1, restaurant_id=1, item_name="Dosa", price=Decimal("80.00"))
    order = Order(order_id=1, restaurant=rest, items=[OrderItem(menu_item=item, quantity=1)])
    with pytest.raises(RestaurantAtCapacityError):
        svc.place_order(order, available_menu_items=[item])


def test_tc04_invalid_menu_item_for_restaurant():
    svc, _ = _mocked_order_service()
    rest = Restaurant(restaurant_id=1, name="Annapoorna", capacity_per_hour=20, current_queue_size=0)
    other_item = MenuItem(item_id=9, restaurant_id=2, item_name="Chicken 65", price=Decimal("180.00"))
    order = Order(order_id=1, restaurant=rest, items=[OrderItem(menu_item=other_item, quantity=1)])
    with pytest.raises(InvalidMenuItemError):
        svc.place_order(order, available_menu_items=[other_item])


def test_tc05_payment_declined_holds_order():
    svc, _ = _mocked_order_service()
    rest = Restaurant(restaurant_id=1, name="Annapoorna", capacity_per_hour=20, current_queue_size=0)
    item = MenuItem(item_id=1, restaurant_id=1, item_name="Masala Dosa", price=Decimal("80.00"))
    order = Order(order_id=1, restaurant=rest, items=[OrderItem(menu_item=item, quantity=2)])
    with pytest.raises(PaymentDeclinedError):
        svc.place_order(order, available_menu_items=[item], payment_approved=False)
    assert order.status == "PendingPayment"


def test_tc06_delivery_timeout_check():
    svc, db = _mocked_order_service()
    stale_row = MagicMock(
        OrderID=12,
        CustomerID=1,
        RestaurantID=1,
        RiderID=1,
        OrderDate=datetime.now() - timedelta(minutes=75),
        Status="OutForDelivery",
        TotalAmount=Decimal("160.00"),
        DeliveredAt=None,
    )
    db.fetch_all.return_value = [stale_row]
    with pytest.raises(DeliveryTimeoutError):
        svc.check_delivery_timeouts(max_minutes=45)


def test_tc07_order_not_found_error_and_message():
    svc, db = _mocked_order_service()
    db.session.return_value.__enter__.return_value[1].execute.return_value.fetchone.return_value = None
    with pytest.raises(OrderNotFoundError) as exc_info:
        svc.calculate_order_total(404)
    assert "404" in str(exc_info.value)


def test_tc08_and_tc09_report_generator_analytics():
    base_time = datetime(2026, 12, 11, 9, 0, 0)
    riders = [
        Rider(rider_id=1, first_name="A", last_name="B", phone="9000000001", status="AVAILABLE"),
        Rider(rider_id=2, first_name="C", last_name="D", phone="9000000002", status="BUSY"),
    ]
    items = [
        OrderItem(menu_item=MenuItem(item_id=2), quantity=4),
        OrderItem(menu_item=MenuItem(item_id=1), quantity=2),
    ]
    orders = [
        Order(
            order_id=1,
            customer=Customer(customer_id=1),
            restaurant=Restaurant(restaurant_id=1),
            order_date=base_time,
            delivered_at=base_time + timedelta(minutes=20),
            status="Delivered",
            total_amount=Decimal("240.00"),
        ),
        Order(
            order_id=2,
            customer=Customer(customer_id=1),
            restaurant=Restaurant(restaurant_id=2),
            order_date=base_time,
            delivered_at=None,
            status="Preparing",
            total_amount=Decimal("500.00"),
        ),
    ]
    assert len(ReportGenerator.get_idle_riders(riders)) == 1
    assert ReportGenerator.get_idle_riders([]) == []
    assert ReportGenerator.get_frequent_customers(orders, min_orders=1) == [("Customer#1", 2)]
    assert ReportGenerator.get_frequent_customers([], min_orders=1) == []
    assert ReportGenerator.get_top_selling_items(items, top_n=1) == [("Item#2", 4)]
    assert ReportGenerator.get_revenue_by_restaurant(orders)["Restaurant#1"] == Decimal("240.00")
    assert ReportGenerator.get_average_delivery_time_by_restaurant(orders) == {"Restaurant#1": 20.0}


def test_tc10_mocked_order_service_and_rider_assignment():
    mock_order_svc = MagicMock(spec=IOrderService)
    order = Order(order_id=7, items=[OrderItem(menu_item=MenuItem(item_id=1, price=Decimal("80.00")), quantity=1)])
    mock_order_svc.place_order.return_value = order
    assert mock_order_svc.place_order(order).order_id == 7
    mock_order_svc.place_order.assert_called_once_with(order)

    db = MagicMock()
    db.session.return_value.__enter__.return_value = (MagicMock(), MagicMock())
    db.session.return_value.__exit__.return_value = False
    rider_svc = RiderService(db_context=db)
    rider = Rider(rider_id=1, first_name="Arjun", last_name="Kumar", phone="9876500001", vehicle_type="Bike", status="AVAILABLE")
    assigned = rider_svc.assign_rider(order, rider)
    assert assigned.status == "BUSY"


def test_property_util_builds_connection_string(tmp_path: Path):
    props_file = tmp_path / "db.properties"
    props_file.write_text(
        "hostname=localhost\nport=1433\ndatabase=FoodExpressDB\ndriver=ODBC Driver 17 for SQL Server\ntrusted_connection=yes\n",
        encoding="utf-8",
    )
    conn_str = PropertyUtil.get_property_string(props_file)
    assert "DATABASE=FoodExpressDB" in conn_str
    assert "Trusted_Connection=yes" in conn_str