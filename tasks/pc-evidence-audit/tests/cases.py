"""Manually specified synthetic page audits; not captured execution evidence."""


def fact(name, key="deductible", value="100", quote="deductible=100", doc="policy", page=1):
    return {"fact_id": name, "document_id": doc, "page": page, "key": key, "value": value, "quote": quote}


def finding(name, status, values):
    return {"fact_id": name, "status": status, "observed_values": values}


CASES = [
    {
        "label": "citation-failures",
        "arguments": {
            "documents": [
                {"document_id": "policy", "pages": [{"page": 1, "text": "deductible=100\nlimit=900\nPolicy summary"}]}
            ],
            "facts": [
                fact("ok"),
                fact("missing-doc", doc="absent"),
                fact("missing-page", page=2),
                fact("no-quote", quote=""),
                fact("invented", quote="deductible=101"),
                fact("wrong-key", key="limit"),
                fact("wrong-value", value="101"),
                fact("prose", quote="Policy summary"),
            ],
        },
        "expected": {
            "findings": [
                finding("ok", "supported", ["100"]),
                finding("missing-doc", "missing_document", []),
                finding("missing-page", "missing_page", []),
                finding("no-quote", "missing_quote", ["100"]),
                finding("invented", "quote_mismatch", ["100"]),
                finding("wrong-key", "key_mismatch", ["900"]),
                finding("wrong-value", "value_mismatch", ["100"]),
                finding("prose", "malformed_quote", ["100"]),
            ],
            "supported_count": 1,
            "rejected_count": 7,
        },
    },
    {
        "label": "conflicting-source",
        "arguments": {
            "documents": [
                {
                    "document_id": "policy",
                    "pages": [{"page": 1, "text": "deductible=100\ndeductible=200\ndeductible=100"}],
                }
            ],
            "facts": [fact("conflict")],
        },
        "expected": {
            "findings": [finding("conflict", "source_conflict", ["100", "200"])],
            "supported_count": 0,
            "rejected_count": 1,
        },
    },
    {
        "label": "exact-unicode-and-empty-value",
        "arguments": {
            "documents": [
                {"document_id": "policy", "pages": [{"page": 1, "text": "owner=王明\nnote=\ncode=a=b\nowner=王明"}]}
            ],
            "facts": [
                fact("unicode", key="owner", value="王明", quote="owner=王明"),
                fact("empty", key="note", value="", quote="note="),
                fact("equals", key="code", value="a=b", quote="code=a=b"),
            ],
        },
        "expected": {
            "findings": [
                finding("unicode", "supported", ["王明"]),
                finding("empty", "supported", [""]),
                finding("equals", "supported", ["a=b"]),
            ],
            "supported_count": 3,
            "rejected_count": 0,
        },
    },
    {
        "label": "empty-evidence",
        "arguments": {"documents": [], "facts": []},
        "expected": {"findings": [], "supported_count": 0, "rejected_count": 0},
    },
]
