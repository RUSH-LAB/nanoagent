"""The student's contract.py, cut to the types the copied solver uses."""

from enum import Enum


class Field(Enum):
    CUSTOMER_ID = "customer_id"
    FULL_NAME = "full_name"
    FIRST_NAME = "first_name"
    LAST_NAME = "last_name"
    EMAIL = "email"
    PHONE = "phone"
    BIRTH_DATE = "birth_date"
    STREET = "street"
    CITY = "city"
    STATE = "state"
    POSTAL_CODE = "postal_code"
    COUNTRY = "country"
    SIGNUP_DATE = "signup_date"
    LIFETIME_VALUE = "lifetime_value"
    UNMAPPED = "unmapped"
