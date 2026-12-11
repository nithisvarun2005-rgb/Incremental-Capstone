from collections import defaultdict
from datetime import datetime
from decimal import Decimal


class ReportGenerator:
    @staticmethod
    def get_top_selling_items(items: list, top_n: int) -> list[tuple[str, int]]:
        if not items or top_n <= 0:
            return []
        totals: dict[str, int] = defaultdict(int)
        for item in items:
            mi = getattr(item, "menu_item", None)
            label = (
                mi.item_name
                if mi is not None and getattr(mi, "item_name", None)
                else f"Item#{getattr(mi, 'item_id', 'Unknown')}"
            )
            qty = getattr(item, "quantity", 0)
            totals[label] += int(qty) if qty is not None else 0
        return sorted(totals.items(), key=lambda pair: pair[1], reverse=True)[:top_n]

    @staticmethod
    def get_busiest_restaurants(orders: list, top_n: int) -> list[tuple[str, int]]:
        if not orders or top_n <= 0:
            return []
        counts: dict[str, int] = defaultdict(int)
        for order in orders:
            rest = getattr(order, "restaurant", None)
            label = (
                rest.name
                if rest is not None and getattr(rest, "name", None)
                else f"Restaurant#{getattr(rest, 'restaurant_id', 'Unknown')}"
            )
            counts[label] += 1
        return sorted(counts.items(), key=lambda pair: pair[1], reverse=True)[:top_n]

    @staticmethod
    def get_average_delivery_time_by_restaurant(
        orders: list, durations_by_restaurant: dict[int, list[float]] | None = None
    ) -> dict[str, float]:
        if not orders:
            return {}
        buckets: dict[str, list[float]] = defaultdict(list)
        for order in orders:
            if str(getattr(order, "status", "")).lower() != "delivered":
                continue
            rest = getattr(order, "restaurant", None)
            rest_id = getattr(rest, "restaurant_id", 0) if rest is not None else 0
            label = (
                rest.name
                if rest is not None and getattr(rest, "name", None)
                else f"Restaurant#{rest_id}"
            )
            if durations_by_restaurant and rest_id in durations_by_restaurant:
                buckets[label].extend(durations_by_restaurant[rest_id])
            elif (
                isinstance(getattr(order, "delivered_at", None), datetime)
                and isinstance(getattr(order, "order_date", None), datetime)
            ):
                minutes = (order.delivered_at - order.order_date).total_seconds() / 60.0
                if minutes >= 0:
                    buckets[label].append(minutes)
        return {name: round(sum(vals) / len(vals), 2) for name, vals in buckets.items() if vals}

    @staticmethod
    def get_idle_riders(
        riders: list, idle_minutes: dict[int, float] | None = None, threshold_minutes: float = 15.0
    ) -> list:
        if not riders:
            return []
        idle = []
        for rider in riders:
            if str(getattr(rider, "status", "")).upper() == "AVAILABLE":
                mins = (idle_minutes or {}).get(getattr(rider, "rider_id", None), threshold_minutes)
                if mins >= threshold_minutes:
                    idle.append(rider)
        return idle

    @staticmethod
    def get_revenue_by_restaurant(orders: list) -> dict[str, Decimal]:
        if not orders:
            return {}
        totals: dict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))
        for order in orders:
            rest = getattr(order, "restaurant", None)
            label = (
                rest.name
                if rest is not None and getattr(rest, "name", None)
                else f"Restaurant#{getattr(rest, 'restaurant_id', 'Unknown')}"
            )
            amt = getattr(order, "total_amount", None)
            totals[label] += Decimal(str(amt)) if amt is not None else Decimal("0.00")
        return dict(totals)

    @staticmethod
    def get_frequent_customers(orders: list, min_orders: int) -> list[tuple[str, int]]:
        if not orders:
            return []
        counts: dict[str, int] = defaultdict(int)
        for order in orders:
            cust = getattr(order, "customer", None)
            full_name = cust.get_full_name() if cust is not None and hasattr(cust, "get_full_name") else ""
            label = full_name if full_name else f"Customer#{getattr(cust, 'customer_id', 'Unknown')}"
            counts[label] += 1
        return [(name, cnt) for name, cnt in counts.items() if cnt > min_orders]