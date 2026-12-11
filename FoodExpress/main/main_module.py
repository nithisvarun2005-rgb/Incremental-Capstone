from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from decimal import Decimal
import time
from dao.customer_service import CustomerService
from dao.interfaces import (
    ICustomerService,
    IMenuItemService,
    IOrderItemService,
    IOrderService,
    IRestaurantService,
    IRiderService,
)
from dao.menu_item_service import MenuItemService
from dao.order_item_service import OrderItemService
from dao.order_service import OrderService
from dao.report_generator import ReportGenerator
from dao.restaurant_service import RestaurantService
from dao.rider_service import RiderService
from entity.customer import Customer
from entity.menu_item import MenuItem
from entity.order import Order
from entity.order_item import OrderItem
from entity.person import Person
from entity.restaurant import Restaurant
from entity.rider import Rider
from exception.exceptions import (
    DeliveryTimeoutError,
    EmptyOrderError,
    FoodExpressError,
    InvalidMenuItemError,
    OrderNotFoundError,
    PaymentDeclinedError,
    RestaurantAtCapacityError,
    RiderUnavailableError,
)


class MainModule:
    def __init__(self) -> None:
        self.customer_service: ICustomerService = CustomerService()
        self.restaurant_service: IRestaurantService = RestaurantService()
        self.menu_item_service: IMenuItemService = MenuItemService()
        self.rider_service: IRiderService = RiderService()
        self.order_service: IOrderService = OrderService()
        self.order_item_service: IOrderItemService = OrderItemService()

    def _pause_and_return(self, seconds: float = 2.0) -> None:
        time.sleep(seconds)

    def main(self) -> None:
        while True:
            print("\n=== FoodExpress Console Application ===")
            print("1. Customer operations")
            print("2. Restaurant operations")
            print("3. Menu Item operations")
            print("4. Rider operations")
            print("5. Order operations")
            print("6. Order Item operations")
            print("7. Domain operations")
            print("8. Reports")
            print("9. Concurrency demo")
            print("0. Exit")

            choice = input("Select an option: ").strip()
            if choice == "0":
                print("Exiting FoodExpress.")
                break

            try:
                if choice == "1":
                    self._customer_menu()
                elif choice == "2":
                    self._restaurant_menu()
                elif choice == "3":
                    self._menu_item_menu()
                elif choice == "4":
                    self._rider_menu()
                elif choice == "5":
                    self._order_menu()
                elif choice == "6":
                    self._order_item_menu()
                elif choice == "7":
                    self._domain_menu()
                elif choice == "8":
                    self._reports_menu()
                elif choice == "9":
                    self._concurrency_menu()
                else:
                    print("Invalid option.")
            except (
                EmptyOrderError,
                RestaurantAtCapacityError,
                RiderUnavailableError,
                InvalidMenuItemError,
                OrderNotFoundError,
                PaymentDeclinedError,
                DeliveryTimeoutError,
                FoodExpressError,
            ) as exc:
                print(f"[{type(exc).__name__}] {exc}")
            except (ValueError, RuntimeError) as exc:
                print(f"[Error] {exc}")

            self._pause_and_return()

    def _customer_menu(self) -> None:
        sub = input("1.GetById 2.GetAll 3.Add 4.Update 5.Delete: ").strip()
        if sub == "1":
            c = self.customer_service.get_customer_by_id(int(input("CustomerID: ")))
            print(c.get_role_details() if c else "Customer not found.")
        elif sub == "2":
            for c in self.customer_service.get_all_customers():
                print(c.get_role_details())
        elif sub == "3":
            c = Customer(
                first_name=input("FirstName: "),
                last_name=input("LastName: "),
                phone=input("Phone: "),
                address=input("Address: "),
            )
            print("Added CustomerID:", self.customer_service.add_customer(c).customer_id)
        elif sub == "4":
            cust_id = int(input("CustomerID: ").strip())
            existing = self.customer_service.get_customer_by_id(cust_id)
            if existing is None:
                print("Customer not found.")
                return
            first_name = input(f"FirstName [{existing.first_name}] (Enter to keep): ").strip()
            last_name = input(f"LastName [{existing.last_name}] (Enter to keep): ").strip()
            phone = input(f"Phone [{existing.phone}] (Enter to keep): ").strip()
            address = input(f"Address [{existing.address}] (Enter to keep): ").strip()
            updated = Customer(
                customer_id=existing.customer_id,
                first_name=first_name or existing.first_name,
                last_name=last_name or existing.last_name,
                phone=phone or existing.phone,
                address=address or existing.address,
            )
            print("Updated:", self.customer_service.update_customer(updated))
        elif sub == "5":
            print("Deleted:", self.customer_service.delete_customer(int(input("CustomerID: "))))

    def _restaurant_menu(self) -> None:
        sub = input("1.GetById 2.GetAll 3.Add 4.Update 5.Delete: ").strip()
        if sub == "1":
            r = self.restaurant_service.get_restaurant_by_id(int(input("RestaurantID: ")))
            print(
                f"{r.restaurant_id}: {r.name} ({r.cuisine}, {r.city}, cap={r.capacity_per_hour}, q={r.current_queue_size})"
                if r
                else "Not found."
            )
        elif sub == "2":
            for r in self.restaurant_service.get_all_restaurants():
                print(
                    f"{r.restaurant_id}: {r.name} ({r.cuisine}, {r.city}, cap={r.capacity_per_hour}, q={r.current_queue_size})"
                )
        elif sub == "3":
            r = Restaurant(
                name=input("Name: "),
                cuisine=input("Cuisine: "),
                city=input("City: "),
                capacity_per_hour=int(input("CapacityPerHour: ")),
            )
            print("Added RestaurantID:", self.restaurant_service.add_restaurant(r).restaurant_id)
        elif sub == "4":
            rest_id = int(input("RestaurantID: ").strip())
            existing = self.restaurant_service.get_restaurant_by_id(rest_id)
            if existing is None:
                print("Restaurant not found.")
                return
            name = input(f"Name [{existing.name}] (Enter to keep): ").strip()
            cuisine = input(f"Cuisine [{existing.cuisine}] (Enter to keep): ").strip()
            city = input(f"City [{existing.city}] (Enter to keep): ").strip()
            cap_raw = input(f"CapacityPerHour [{existing.capacity_per_hour}] (Enter to keep): ").strip()
            updated = Restaurant(
                restaurant_id=existing.restaurant_id,
                name=name or existing.name,
                cuisine=cuisine or existing.cuisine,
                city=city or existing.city,
                capacity_per_hour=int(cap_raw) if cap_raw else existing.capacity_per_hour,
                current_queue_size=existing.current_queue_size,
            )
            print("Updated:", self.restaurant_service.update_restaurant(updated))
        elif sub == "5":
            print("Deleted:", self.restaurant_service.delete_restaurant(int(input("RestaurantID: "))))

    def _menu_item_menu(self) -> None:
        sub = input("1.GetById 2.GetAll 3.Add 4.Update 5.Delete: ").strip()
        if sub == "1":
            m = self.menu_item_service.get_menu_item_by_id(int(input("ItemID: ")))
            print(f"{m.item_id}: {m.item_name} (Rest={m.restaurant_id}, Price={m.price})" if m else "Not found.")
        elif sub == "2":
            for m in self.menu_item_service.get_all_menu_items():
                print(f"{m.item_id}: {m.item_name} (Rest={m.restaurant_id}, Price={m.price})")
        elif sub == "3":
            m = MenuItem(
                restaurant_id=int(input("RestaurantID: ")),
                item_name=input("ItemName: "),
                price=Decimal(input("Price: ")),
            )
            print("Added ItemID:", self.menu_item_service.add_menu_item(m).item_id)
        elif sub == "4":
            item_id = int(input("ItemID: ").strip())
            existing = self.menu_item_service.get_menu_item_by_id(item_id)
            if existing is None:
                print("Menu item not found.")
                return
            rest_raw = input(f"RestaurantID [{existing.restaurant_id}] (Enter to keep): ").strip()
            item_name = input(f"ItemName [{existing.item_name}] (Enter to keep): ").strip()
            price_raw = input(f"Price [{existing.price}] (Enter to keep): ").strip()
            updated = MenuItem(
                item_id=existing.item_id,
                restaurant_id=int(rest_raw) if rest_raw else existing.restaurant_id,
                item_name=item_name or existing.item_name,
                price=Decimal(price_raw) if price_raw else existing.price,
            )
            print("Updated:", self.menu_item_service.update_menu_item(updated))
        elif sub == "5":
            print("Deleted:", self.menu_item_service.delete_menu_item(int(input("ItemID: "))))

    def _rider_menu(self) -> None:
        sub = input("1.GetById 2.GetAll 3.Add 4.Update 5.Delete: ").strip()
        if sub == "1":
            rd = self.rider_service.get_rider_by_id(int(input("RiderID: ")))
            print(rd.get_role_details() if rd else "Rider not found.")
        elif sub == "2":
            for rd in self.rider_service.get_all_riders():
                print(rd.get_role_details())
        elif sub == "3":
            rd = Rider(
                first_name=input("FirstName: "),
                last_name=input("LastName: "),
                phone=input("Phone: "),
                vehicle_type=input("VehicleType: "),
                status=input("Status [AVAILABLE]: ").strip() or "AVAILABLE",
            )
            print("Added RiderID:", self.rider_service.add_rider(rd).rider_id)
        elif sub == "4":
            rider_id = int(input("RiderID: ").strip())
            existing = self.rider_service.get_rider_by_id(rider_id)
            if existing is None:
                print("Rider not found.")
                return
            first_name = input(f"FirstName [{existing.first_name}] (Enter to keep): ").strip()
            last_name = input(f"LastName [{existing.last_name}] (Enter to keep): ").strip()
            phone = input(f"Phone [{existing.phone}] (Enter to keep): ").strip()
            vehicle_type = input(f"VehicleType [{existing.vehicle_type}] (Enter to keep): ").strip()
            status = input(f"Status [{existing.status}] (Enter to keep): ").strip()
            updated = Rider(
                rider_id=existing.rider_id,
                first_name=first_name or existing.first_name,
                last_name=last_name or existing.last_name,
                phone=phone or existing.phone,
                vehicle_type=vehicle_type or existing.vehicle_type,
                status=status or existing.status,
            )
            print("Updated:", self.rider_service.update_rider(updated))
        elif sub == "5":
            print("Deleted:", self.rider_service.delete_rider(int(input("RiderID: "))))

    def _order_menu(self) -> None:
        sub = input("1.GetById 2.GetAll 3.Add 4.Update 5.Delete 6.CalculateTotal 7.CheckTimeouts: ").strip()
        if sub == "1":
            o = self.order_service.get_order_by_id(int(input("OrderID: ")))
            print(f"Order #{o.order_id}: Status={o.status}, Total={o.total_amount}" if o else "Order not found.")
        elif sub == "2":
            for o in self.order_service.get_all_orders():
                print(f"Order #{o.order_id}: Status={o.status}, Total={o.total_amount}")
        elif sub == "3":
            o = Order(
                customer=Customer(customer_id=int(input("CustomerID: "))),
                restaurant=Restaurant(restaurant_id=int(input("RestaurantID: "))),
                rider=Rider(rider_id=int(input("RiderID: "))),
                status=input("Status [Placed]: ").strip() or "Placed",
                total_amount=Decimal(input("TotalAmount: ")),
            )
            print("Added OrderID:", self.order_service.add_order(o).order_id)
        elif sub == "4":
            order_id = int(input("OrderID: ").strip())
            existing = self.order_service.get_order_by_id(order_id)
            if existing is None:
                print("Order not found.")
                return
            status = input(f"Status [{existing.status}] (Enter to keep): ").strip()
            total_raw = input(f"TotalAmount [{existing.total_amount}] (Enter to keep): ").strip()
            updated = Order(
                order_id=existing.order_id,
                customer=existing.customer,
                restaurant=existing.restaurant,
                items=existing.items,
                rider=existing.rider,
                order_date=existing.order_date,
                status=status or existing.status,
                total_amount=Decimal(total_raw) if total_raw else existing.total_amount,
                delivered_at=existing.delivered_at,
            )
            print("Updated:", self.order_service.update_order(updated))
        elif sub == "5":
            print("Deleted:", self.order_service.delete_order(int(input("OrderID: "))))
        elif sub == "6":
            print("Total:", self.order_service.calculate_order_total(int(input("OrderID: "))))
        elif sub == "7":
            mins_raw = input("MaxMinutes [45]: ").strip()
            timed_out = self.order_service.check_delivery_timeouts(int(mins_raw) if mins_raw else 45)
            print("Timed out orders:", [o.order_id for o in timed_out])

    def _order_item_menu(self) -> None:
        sub = input("1.GetById 2.GetAll 3.Add 4.Update 5.Delete: ").strip()
        if sub == "1":
            oi = self.order_item_service.get_order_item_by_id(int(input("OrderItemID: ")))
            print(f"OrderItem #{oi.order_item_id}: Order={oi.order_id}, Qty={oi.quantity}" if oi else "Not found.")
        elif sub == "2":
            for oi in self.order_item_service.get_all_order_items():
                item_id = oi.menu_item.item_id if oi.menu_item else None
                print(f"OrderItem #{oi.order_item_id}: Order={oi.order_id}, Item={item_id}, Qty={oi.quantity}")
        elif sub == "3":
            oi = OrderItem(
                order_id=int(input("OrderID: ")),
                menu_item=MenuItem(item_id=int(input("ItemID: "))),
                quantity=int(input("Quantity: ")),
            )
            print("Added OrderItemID:", self.order_item_service.add_order_item(oi).order_item_id)
        elif sub == "4":
            oi_id = int(input("OrderItemID: ").strip())
            existing = self.order_item_service.get_order_item_by_id(oi_id)
            if existing is None:
                print("Order item not found.")
                return
            current_item_id = existing.menu_item.item_id if existing.menu_item else ""
            order_raw = input(f"OrderID [{existing.order_id}] (Enter to keep): ").strip()
            item_raw = input(f"ItemID [{current_item_id}] (Enter to keep): ").strip()
            qty_raw = input(f"Quantity [{existing.quantity}] (Enter to keep): ").strip()
            updated_item = MenuItem(item_id=int(item_raw)) if item_raw else existing.menu_item
            updated = OrderItem(
                order_item_id=existing.order_item_id,
                order_id=int(order_raw) if order_raw else existing.order_id,
                menu_item=updated_item,
                quantity=int(qty_raw) if qty_raw else existing.quantity,
            )
            print("Updated:", self.order_item_service.update_order_item(updated))
        elif sub == "5":
            print("Deleted:", self.order_item_service.delete_order_item(int(input("OrderItemID: "))))

    def _domain_menu(self) -> None:
        cust_raw = input("CustomerID [1]: ").strip()
        cust_id = int(cust_raw) if cust_raw else 1
        customer = self.customer_service.get_customer_by_id(cust_id) or Customer(
            customer_id=cust_id, first_name="Rahul", last_name="Kumar", phone="9876543210", address="Chennai"
        )

        rest_raw = input("RestaurantID [1]: ").strip()
        rest_id = int(rest_raw) if rest_raw else 1
        db_rest = self.restaurant_service.get_restaurant_by_id(rest_id)
        cap_raw = input(f"CapacityPerHour [{db_rest.capacity_per_hour if db_rest else 50}]: ").strip()
        q_raw = input("CurrentQueueSize [1]: ").strip()
        restaurant = Restaurant(
            restaurant_id=rest_id,
            name=db_rest.name if db_rest else "Annapoorna",
            cuisine=db_rest.cuisine if db_rest else "South Indian",
            city=db_rest.city if db_rest else "Chennai",
            capacity_per_hour=int(cap_raw) if cap_raw else (db_rest.capacity_per_hour if db_rest else 50),
            current_queue_size=int(q_raw) if q_raw else 1,
        )

        item_raw = input("MenuItemID [1]: ").strip()
        item_id = int(item_raw) if item_raw else 1
        db_item = self.menu_item_service.get_menu_item_by_id(item_id)
        menu_item = db_item or MenuItem(
            item_id=item_id, restaurant_id=rest_id, item_name="Masala Dosa", price=Decimal("80.00")
        )
        new_price_raw = input(f"New Price [{menu_item.price}] (Enter to keep): ").strip()
        if new_price_raw:
            menu_item.update_price(Decimal(new_price_raw))

        qty_raw = input("Quantity [2]: ").strip()
        quantity = int(qty_raw) if qty_raw else 2
        line_item = OrderItem(order_item_id=1, menu_item=menu_item, quantity=quantity)

        rider_raw = input("RiderID [1]: ").strip()
        rider_id = int(rider_raw) if rider_raw else 1
        db_rider = self.rider_service.get_rider_by_id(rider_id)
        rider = Rider(
            rider_id=rider_id,
            first_name=db_rider.first_name if db_rider else "Arjun",
            last_name=db_rider.last_name if db_rider else "Kumar",
            phone=db_rider.phone if db_rider else "9876500001",
            vehicle_type=db_rider.vehicle_type if db_rider else "Bike",
            status="AVAILABLE",
        )

        order = Order(order_id=1, customer=customer, restaurant=restaurant, items=[line_item])
        customer.place_order(order)

        print("Calculated total:", order.calculate_total())
        print("Queue before:", restaurant.current_queue_size, "| At capacity:", restaurant.is_at_capacity())
        restaurant.accept_order(order)
        print("Queue after:", restaurant.current_queue_size)

        order.assign_rider(rider)
        people: list[Person] = [customer, rider]
        for person in people:
            print(person.get_role_details())

        order.mark_delivered()
        print("Order status:", order.status, "| Rider status:", rider.status)

    def _reports_menu(self) -> None:
        orders = self.order_service.get_all_orders()
        items = self.order_item_service.get_all_order_items()
        riders = self.rider_service.get_all_riders()
        print("Top selling items:", ReportGenerator.get_top_selling_items(items, 3))
        print("Busiest restaurants:", ReportGenerator.get_busiest_restaurants(orders, 3))
        print("Average delivery time:", ReportGenerator.get_average_delivery_time_by_restaurant(orders))
        print("Idle riders:", len(ReportGenerator.get_idle_riders(riders)))
        print("Revenue by restaurant:", ReportGenerator.get_revenue_by_restaurant(orders))
        print("Frequent customers:", ReportGenerator.get_frequent_customers(orders, 1))

    def _concurrency_menu(self) -> None:
        start_ts = datetime.now()
        print("Start timestamp:", start_ts.isoformat())
        candidates = [
            {"rider_id": 1, "distance": 3.5, "active_load": 1},
            {"rider_id": 4, "distance": 1.8, "active_load": 0},
        ]
        with ThreadPoolExecutor(max_workers=4) as pool:
            rider_futs = [
                pool.submit(lambda c: (time.sleep(0.04), {**c, "score": c["distance"] + c["active_load"] * 2.0})[1], c)
                for c in candidates
            ]
            best_rider = min((f.result() for f in as_completed(rider_futs)), key=lambda r: r["score"])

            fanout_futs = [pool.submit(lambda rid: (time.sleep(0.03), f"Restaurant {rid} confirmed")[1], rid) for rid in (1, 2)]
            fanout = [f.result() for f in as_completed(fanout_futs)]

            eta_futs = [pool.submit(lambda oid: (time.sleep(0.03), (oid, 22 + oid % 10))[1], oid) for oid in (1, 2)]
            etas = dict(f.result() for f in as_completed(eta_futs))

            f_queue = pool.submit(lambda: (time.sleep(0.03), 4)[1])
            f_riders = pool.submit(lambda: (time.sleep(0.03), 6)[1])
            f_rev = pool.submit(lambda: (time.sleep(0.03), Decimal("4250.00"))[1])
            dashboard = {"queue": f_queue.result(), "active_riders": f_riders.result(), "todays_revenue": f_rev.result()}

        end_ts = datetime.now()
        print("End timestamp:", end_ts.isoformat())
        print("Best rider:", best_rider)
        print("Multi-restaurant fan-out:", fanout)
        print("Delivery ETAs:", etas)
        print("Dashboard:", dashboard)


if __name__ == "__main__":
    MainModule().main()