"""Static seed fixture for the 20-item stationery catalogue.

This module is a pure, side-effect-free data constant: it performs no I/O so
the seeding logic in ``seeder.py`` can be tested against it without a real
database.
"""

from typing import Any

# At least one item (ITEM-003, ITEM-010, ITEM-015) has default_quantity > 1,
# which is required to distinguish correct default-quantity behavior from a
# hardcoded quantity=1 bug (REQ-MD-002).
ITEMS_SEED_DATA: list[dict[str, Any]] = [
    {"item_id": "ITEM-001", "name": "Ballpoint Pen - Blue", "price": 10.00, "default_quantity": 1},
    {"item_id": "ITEM-002", "name": "Ballpoint Pen - Black", "price": 10.00, "default_quantity": 1},
    {"item_id": "ITEM-003", "name": "Ballpoint Pen - Pack of 5", "price": 45.00, "default_quantity": 2},
    {"item_id": "ITEM-004", "name": "Gel Pen - Assorted Colors", "price": 15.00, "default_quantity": 1},
    {"item_id": "ITEM-005", "name": "Pencil - HB", "price": 5.00, "default_quantity": 1},
    {"item_id": "ITEM-006", "name": "Mechanical Pencil - 0.5mm", "price": 25.00, "default_quantity": 1},
    {"item_id": "ITEM-007", "name": "Notebook - 200 pages", "price": 45.00, "default_quantity": 1},
    {"item_id": "ITEM-008", "name": "Notebook - 100 pages", "price": 30.00, "default_quantity": 1},
    {"item_id": "ITEM-009", "name": "Spiral Notebook - A5", "price": 60.00, "default_quantity": 1},
    {"item_id": "ITEM-010", "name": "Sticky Notes - Pack of 3", "price": 35.00, "default_quantity": 3},
    {"item_id": "ITEM-011", "name": "Stapler - Standard", "price": 80.00, "default_quantity": 1},
    {"item_id": "ITEM-012", "name": "Staples - Box of 1000", "price": 20.00, "default_quantity": 1},
    {"item_id": "ITEM-013", "name": "Paper Clips - Box of 100", "price": 12.00, "default_quantity": 1},
    {"item_id": "ITEM-014", "name": "Binder Clips - Pack of 12", "price": 18.00, "default_quantity": 1},
    {"item_id": "ITEM-015", "name": "Manila File Folder", "price": 8.00, "default_quantity": 5},
    {"item_id": "ITEM-016", "name": "Ring Binder - 2 inch", "price": 150.00, "default_quantity": 1},
    {"item_id": "ITEM-017", "name": "Highlighter - Yellow", "price": 20.00, "default_quantity": 1},
    {"item_id": "ITEM-018", "name": "Correction Tape", "price": 25.00, "default_quantity": 1},
    {"item_id": "ITEM-019", "name": "Scissors - Office", "price": 55.00, "default_quantity": 1},
    {"item_id": "ITEM-020", "name": "Transparent Tape - Roll", "price": 15.00, "default_quantity": 1},
]
