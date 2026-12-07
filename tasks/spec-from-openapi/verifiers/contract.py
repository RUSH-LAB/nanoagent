"""The student's contract.py, cut to the types the copied solver uses; slimconfig's Output is a plain base."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated


class Output:
    """slimconfig's Output base, which only adds JSON Schema and building: a plain base here."""


class Document(Enum):
    """The OpenAPI documents bundled in src/plugin/fixtures/, each served by an in-process mock API."""

    AQUA_METRICS = "aqua-metrics"


class Goal(Enum):
    """The records the spec must read; each is one endpoint of the document."""

    OBSERVATIONS = "observations"
    STATIONS = "stations"
    ALERTS = "alerts"
    REGIONS = "regions"


class Method(Enum):
    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    PATCH = "PATCH"
    DELETE = "DELETE"


class PaginatorType(Enum):
    """How an endpoint pages: an offset, a page number, a cursor from the body, or a single response."""

    OFFSET = "offset"
    PAGE = "page"
    CURSOR = "cursor"
    NONE = "none"


class AuthKind(Enum):
    """How requests authenticate; mirrors the auth values of Empiric's SourceSpec (src/empiric/contracts/sources.py)."""

    NONE = "none"
    API_KEY_HEADER = "api_key_header"
    API_KEY_QUERY = "api_key_query"
    BEARER = "bearer"
    BASIC = "basic"
    OAUTH2_CLIENT_CREDENTIALS = "oauth2_client_credentials"
    OAUTH2_REFRESH_TOKEN = "oauth2_refresh_token"


PATH = "The endpoint's path exactly as the document declares it, e.g. /v1/stations"


METHOD = "The HTTP method: GET, POST, PUT, PATCH or DELETE"


@dataclass
class Paginator(Output):
    type: Annotated[PaginatorType, "How the endpoint pages: offset, page, cursor or none"]
    param: Annotated[str | None, "The query parameter that moves to the next page; null when type is none"]
    cursor_path: Annotated[str | None, "Where the next cursor sits in the response body, e.g. $.next; cursor only"]


@dataclass
class DeclaredParam(Output):
    name: Annotated[str, "The parameter's name"]
    location: Annotated[str, "Where it goes: query, header or path"]
    required: Annotated[bool, "Whether the document requires it"]
    description: Annotated[str, "What the document says it does"]


@dataclass
class Operation(Output):
    path: Annotated[str, PATH]
    method: Annotated[Method, METHOD]
    summary: Annotated[str, "What the document says the operation does"]
    params: Annotated[list[DeclaredParam], "The parameters the document declares for it"]
    security: Annotated[
        list[str] | None,
        "The security schemes the operation itself declares, by name: empty when it needs none, null when it declares"
        " none of its own and the document's default_security applies",
    ]
    response_type: Annotated[str, "The declared 200 response body's JSON type: object or array"]
    response_fields: Annotated[list[str], "The declared top-level fields of an object response; empty for an array"]


@dataclass
class SecurityScheme(Output):
    name: Annotated[str, "The scheme's name in the document"]
    type: Annotated[str, "Its OpenAPI type: apiKey, http, oauth2 or openIdConnect"]
    location: Annotated[str | None, "Where an apiKey goes: header, query or cookie; null for other types"]
    param_name: Annotated[str | None, "The header or query parameter an apiKey goes in; null for other types"]
    scheme: Annotated[str | None, "The http scheme, bearer or basic; null for other types"]
    credential_ref: Annotated[str, "The host-side credential's NAME (x-credential-ref), never a key"]
    description: Annotated[str, "What the document says about it"]


@dataclass
class Server(Output):
    url: Annotated[str, "The server's base URL"]
    description: Annotated[str, "What the document says about the server"]
    deprecated: Annotated[bool, "Whether the document marks the server deprecated (x-deprecated)"]


@dataclass
class ReadOpenapiOutput(Output):
    title: Annotated[str, "The API's title"]
    servers: Annotated[list[Server], "The servers the document declares, in document order"]
    default_security: Annotated[
        list[str], "The security schemes, by name, of every operation that declares none of its own"
    ]
    operations: Annotated[list[Operation], "Every declared operation, in document order"]
    schemes: Annotated[list[SecurityScheme], "Every declared security scheme"]
