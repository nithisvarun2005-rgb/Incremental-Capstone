class FoodExpressError(Exception):
    """Base exception for FoodExpress domain and persistence errors."""


class EmptyOrderError(FoodExpressError):
    """Raised when an order is placed or calculated with zero items."""


class RestaurantAtCapacityError(FoodExpressError):
    """Raised when a restaurant has reached its hourly capacity."""


class RiderUnavailableError(FoodExpressError):
    """Raised when a rider is not available for assignment."""


class InvalidMenuItemError(FoodExpressError):
    """Raised when a menu item or order item is invalid or mismatched."""


class OrderNotFoundError(FoodExpressError):
    """Raised when a requested order does not exist."""


class PaymentDeclinedError(FoodExpressError):
    """Raised when payment for an order fails at checkout."""


class DeliveryTimeoutError(FoodExpressError):
    """Raised when an order exceeds the maximum delivery window."""

class InvalidOrderStatusError(FoodExpressError):
    """Raised when an invalid or empty order status transition is attempted."""