"""Independent regex reconstruction of field provenance; never imports tool code."""

import re


def result(valid, message, **details):
    return {"valid": bool(valid), "score": float(bool(valid)), "message": message, "details": details}


def identifier(text):
    return isinstance(text, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}", text) is not None


def check_input(value):
    try:
        if len(value.documents) > 100 or len(value.facts) > 1000:
            return result(False, "Input size limit exceeded")
        document_ids = [document.document_id for document in value.documents]
        if len(set(document_ids)) != len(document_ids) or not all(identifier(name) for name in document_ids):
            return result(False, "Invalid or duplicate document ID")
        for document in value.documents:
            if len(document.pages) > 100:
                return result(False, "Too many pages")
            numbers = [page.page for page in document.pages]
            if len(numbers) != len(set(numbers)):
                return result(False, "Repeated page number")
            for page in document.pages:
                if type(page.page) is not int or not 1 <= page.page <= 10000:
                    return result(False, "Invalid page number")
                if not isinstance(page.text, str) or len(page.text) > 200000:
                    return result(False, "Invalid page text")
        names = [fact.fact_id for fact in value.facts]
        if len(names) != len(set(names)) or not all(identifier(name) for name in names):
            return result(False, "Invalid or duplicate fact ID")
        for fact in value.facts:
            if not identifier(fact.document_id) or type(fact.page) is not int or not 1 <= fact.page <= 10000:
                return result(False, "Invalid fact reference")
            if not isinstance(fact.key, str) or re.fullmatch(r"[a-z][a-z0-9_]{0,63}", fact.key) is None:
                return result(False, "Invalid field key")
            if not isinstance(fact.value, str) or len(fact.value) > 2000 or "\n" in fact.value or "\r" in fact.value:
                return result(False, "Invalid fact value")
            if not isinstance(fact.quote, str) or len(fact.quote) > 4000:
                return result(False, "Invalid fact quote")
        return result(True, "Valid synthetic evidence input")
    except (TypeError, ValueError, AttributeError):
        return result(False, "Malformed evidence input")


def expected_finding(arguments, fact):
    pages = {
        (document.document_id, page.page): page.text for document in arguments.documents for page in document.pages
    }
    if fact.document_id not in {document.document_id for document in arguments.documents}:
        return "missing_document", set()
    if (fact.document_id, fact.page) not in pages:
        return "missing_page", set()
    lines = pages[(fact.document_id, fact.page)].splitlines()
    pairs = [re.fullmatch(r"([a-z][a-z0-9_]{0,63})=(.*)", line) for line in lines]
    values = {match.group(2) for match in pairs if match is not None and match.group(1) == fact.key}
    if not fact.quote:
        return "missing_quote", values
    if not any(line == fact.quote for line in lines):
        return "quote_mismatch", values
    match = re.fullmatch(r"([a-z][a-z0-9_]{0,63})=(.*)", fact.quote)
    if match is None:
        return "malformed_quote", values
    if match.group(1) != fact.key:
        return "key_mismatch", values
    if match.group(2) != fact.value:
        return "value_mismatch", values
    if len(values) > 1:
        return "source_conflict", values
    return "supported", values


def check_output(arguments, output):
    checked = check_input(arguments)
    if not checked["valid"]:
        return checked
    try:
        if len(output.findings) != len(arguments.facts):
            return result(False, "Every fact requires exactly one finding")
        by_id = {finding.fact_id: finding for finding in output.findings}
        if len(by_id) != len(output.findings):
            return result(False, "Duplicate output fact")
        count = 0
        for fact in arguments.facts:
            if fact.fact_id not in by_id:
                return result(False, "Missing output fact")
            expected_status, expected_values = expected_finding(arguments, fact)
            finding = by_id[fact.fact_id]
            if finding.status.value != expected_status:
                return result(False, "Incorrect provenance status", fact_id=fact.fact_id)
            if len(finding.observed_values) != len(set(finding.observed_values)):
                return result(False, "Repeated observed field value", fact_id=fact.fact_id)
            if set(finding.observed_values) != expected_values:
                return result(False, "Incorrect source field values", fact_id=fact.fact_id)
            count += expected_status == "supported"
        if type(output.supported_count) is not int or type(output.rejected_count) is not int:
            return result(False, "Counts must be integers")
        if output.supported_count != count or output.rejected_count != len(arguments.facts) - count:
            return result(False, "Incorrect summary counts")
        return result(True, "All source lines, field values, statuses, and counts verified")
    except (TypeError, ValueError, AttributeError):
        return result(False, "Malformed evidence output")
