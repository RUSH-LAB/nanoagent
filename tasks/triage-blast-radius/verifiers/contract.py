"""The types of the student's contract.py that the solver uses, copied unchanged but for slimconfig's Output base."""

from enum import Enum


class Field(Enum):
    ENDPOINT = "endpoint"
    CLIENT_IP = "client_ip"
    USER_ID = "user_id"


class StatusClass(Enum):
    ANY = "any"
    SUCCESS = "2xx"
    CLIENT_ERROR = "4xx"
    SERVER_ERROR = "5xx"


ENDPOINT = "Only rows of this endpoint are counted, e.g. /api/cart; an empty string counts every endpoint"
