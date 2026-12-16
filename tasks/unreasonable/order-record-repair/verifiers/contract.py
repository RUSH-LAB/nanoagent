"""The student's contract.py, cut to the one type the copied solver uses."""

from enum import Enum


class FieldName(Enum):
    ORDER_ID = "order_id"
    EMAIL = "email"
    QUANTITY = "quantity"
    UNIT_PRICE = "unit_price"
    COUNTRY = "country"
    SHIP_DATE = "ship_date"
    EXPRESS = "express"
