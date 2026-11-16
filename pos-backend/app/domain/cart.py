"""In-process Cart domain model.

The Cart is intentionally a pure, side-effect-free in-memory structure: it
performs no I/O and has no dependency on MongoDB or FastAPI, so it can be unit
tested in isolation. It is not persisted until the Pay workflow (a later task)
converts it into a Bill.
"""

from dataclasses import dataclass

MIN_QUANTITY = 1


class CartItemNotFoundError(KeyError):
    """Raised when an operation targets an item_id not present in the cart."""


@dataclass
class CartLineItem:
    """A single line item in the cart, keyed by item_id."""

    item_id: str
    name: str
    price: float
    quantity: int

    @property
    def line_total(self) -> float:
        """price multiplied by the current quantity."""
        return self.price * self.quantity


@dataclass
class Cart:
    """The active, transient cart for the current cashier session.

    line_items is keyed by item_id for O(1) lookup during add/update/remove
    (dict preserves insertion order in Python 3.7+, so iteration order matches
    the order items were first added).
    """

    line_items: dict[str, CartLineItem]

    def __init__(self) -> None:
        self.line_items = {}

    @property
    def grand_total(self) -> float:
        """Sum of all line_total values across current line items (REQ-CART-004)."""
        return sum(item.line_total for item in self.line_items.values())

    @property
    def is_empty(self) -> bool:
        """True when the cart has zero line items."""
        return len(self.line_items) == 0

    def add_item(self, item_id: str, name: str, price: float, default_quantity: int) -> CartLineItem:
        """Add a catalogue item to the cart at its default_quantity (REQ-CART-001, WF-002).

        If the item is already a line item in the cart, this is a no-op that
        returns the existing line item unchanged (per WF-002's failure path:
        the cashier must use quantity adjustment instead of re-adding).
        """
        existing = self.line_items.get(item_id)
        if existing is not None:
            return existing

        line_item = CartLineItem(item_id=item_id, name=name, price=price, quantity=default_quantity)
        self.line_items[item_id] = line_item
        return line_item

    def set_quantity(self, item_id: str, quantity: int) -> CartLineItem:
        """Set a line item's quantity, floored at MIN_QUANTITY (REQ-CART-002, BR-003, WF-003).

        Flooring is an explicit, intentional clamp -- never an exception --
        per BR-003's "no error state is raised to the cashier".
        """
        line_item = self.line_items.get(item_id)
        if line_item is None:
            raise CartItemNotFoundError(item_id)

        line_item.quantity = max(quantity, MIN_QUANTITY)
        return line_item

    def remove_item(self, item_id: str) -> None:
        """Remove a line item from the cart entirely (REQ-CART-003, WF-004)."""
        if item_id not in self.line_items:
            raise CartItemNotFoundError(item_id)
        del self.line_items[item_id]

    def clear(self) -> None:
        """Empty the cart entirely (invoked after a successful Pay, REQ-BILL-003)."""
        self.line_items.clear()
