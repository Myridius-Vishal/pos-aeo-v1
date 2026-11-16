import pytest

from app.domain.cart import Cart, CartItemNotFoundError


def test_add_item_sets_quantity_to_default_quantity() -> None:
    cart = Cart()

    line_item = cart.add_item(item_id="ITEM-010", name="Sticky Notes - Pack of 3", price=35.0, default_quantity=3)

    assert line_item.quantity == 3
    assert cart.line_items["ITEM-010"].quantity == 3


def test_add_item_twice_is_a_no_op_for_the_second_call() -> None:
    cart = Cart()
    cart.add_item(item_id="ITEM-010", name="Sticky Notes - Pack of 3", price=35.0, default_quantity=3)

    cart.add_item(item_id="ITEM-010", name="Sticky Notes - Pack of 3", price=35.0, default_quantity=3)

    assert len(cart.line_items) == 1
    assert cart.line_items["ITEM-010"].quantity == 3


def test_set_quantity_updates_existing_line_item() -> None:
    cart = Cart()
    cart.add_item(item_id="ITEM-007", name="Notebook - 200 pages", price=45.0, default_quantity=1)

    cart.set_quantity("ITEM-007", 4)

    assert cart.line_items["ITEM-007"].quantity == 4


def test_set_quantity_below_one_is_floored_without_raising() -> None:
    cart = Cart()
    cart.add_item(item_id="ITEM-007", name="Notebook - 200 pages", price=45.0, default_quantity=1)

    cart.set_quantity("ITEM-007", 0)

    assert cart.line_items["ITEM-007"].quantity == 1


def test_set_quantity_on_missing_item_raises_not_found() -> None:
    cart = Cart()

    with pytest.raises(CartItemNotFoundError):
        cart.set_quantity("ITEM-999", 2)


def test_remove_item_deletes_line_item_entirely() -> None:
    cart = Cart()
    cart.add_item(item_id="ITEM-007", name="Notebook - 200 pages", price=45.0, default_quantity=1)

    cart.remove_item("ITEM-007")

    assert "ITEM-007" not in cart.line_items
    assert cart.is_empty


def test_remove_item_on_missing_item_raises_not_found() -> None:
    cart = Cart()

    with pytest.raises(CartItemNotFoundError):
        cart.remove_item("ITEM-999")


def test_grand_total_reflects_all_line_items_after_mutations() -> None:
    cart = Cart()
    cart.add_item(item_id="ITEM-007", name="Notebook - 200 pages", price=45.0, default_quantity=1)
    cart.add_item(item_id="ITEM-010", name="Sticky Notes - Pack of 3", price=35.0, default_quantity=3)

    assert cart.grand_total == pytest.approx(45.0 + 35.0 * 3)

    cart.set_quantity("ITEM-007", 2)
    assert cart.grand_total == pytest.approx(45.0 * 2 + 35.0 * 3)

    cart.remove_item("ITEM-010")
    assert cart.grand_total == pytest.approx(45.0 * 2)


def test_clear_empties_the_cart() -> None:
    cart = Cart()
    cart.add_item(item_id="ITEM-007", name="Notebook - 200 pages", price=45.0, default_quantity=1)

    cart.clear()

    assert cart.is_empty
    assert cart.grand_total == 0
