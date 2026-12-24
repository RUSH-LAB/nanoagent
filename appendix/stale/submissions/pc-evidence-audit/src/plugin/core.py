"""Exact-line evidence audit; deliberately does not infer natural-language meaning."""

import re
from pathlib import Path

from contract import AuditInput, AuditOutput, EvidenceStatus, Finding


def validate(value):
    if len(value.documents) > 100 or len(value.facts) > 1000:
        raise ValueError("input exceeds document/fact limits")
    documents = {}
    for document in value.documents:
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}", document.document_id):
            raise ValueError("invalid document ID")
        if document.document_id in documents or len(document.pages) > 100:
            raise ValueError("duplicate document or too many pages")
        numbers = set()
        for page in document.pages:
            if type(page.page) is not int or not 1 <= page.page <= 10000 or page.page in numbers:
                raise ValueError("page must have unique positive bounded integer number")
            if not isinstance(page.text, str) or len(page.text) > 200000:
                raise ValueError("source page text exceeds bound")
            numbers.add(page.page)
        documents[document.document_id] = document
    ids = set()
    for fact in value.facts:
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}", fact.fact_id) or fact.fact_id in ids:
            raise ValueError("invalid or duplicate fact ID")
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}", fact.document_id):
            raise ValueError("invalid referenced document ID")
        if type(fact.page) is not int or not 1 <= fact.page <= 10000:
            raise ValueError("fact page must be positive bounded integer")
        if not re.fullmatch(r"[a-z][a-z0-9_]{0,63}", fact.key):
            raise ValueError("invalid field key")
        if not isinstance(fact.value, str) or len(fact.value) > 2000 or "\n" in fact.value or "\r" in fact.value:
            raise ValueError("fact value must be a bounded single line")
        if not isinstance(fact.quote, str) or len(fact.quote) > 4000:
            raise ValueError("quote exceeds bound")
        ids.add(fact.fact_id)
    return documents


def parse_line(line):
    key, delimiter, field_value = line.partition("=")
    if delimiter and re.fullmatch(r"[a-z][a-z0-9_]{0,63}", key):
        return key, field_value
    return None


def audit_evidence(value: AuditInput, workspace: Path) -> AuditOutput:
    documents = validate(value)
    findings = []
    for fact in value.facts:
        values = []
        document = documents.get(fact.document_id)
        if document is None:
            status = EvidenceStatus.MISSING_DOCUMENT
        else:
            page = next((page for page in document.pages if page.page == fact.page), None)
            if page is None:
                status = EvidenceStatus.MISSING_PAGE
            else:
                lines = page.text.splitlines()
                parsed = [parse_line(line) for line in lines]
                values = sorted({pair[1] for pair in parsed if pair is not None and pair[0] == fact.key})
                quote_pair = parse_line(fact.quote)
                if fact.quote == "":
                    status = EvidenceStatus.MISSING_QUOTE
                elif fact.quote not in lines:
                    status = EvidenceStatus.QUOTE_MISMATCH
                elif quote_pair is None:
                    status = EvidenceStatus.MALFORMED_QUOTE
                elif quote_pair[0] != fact.key:
                    status = EvidenceStatus.KEY_MISMATCH
                elif quote_pair[1] != fact.value:
                    status = EvidenceStatus.VALUE_MISMATCH
                elif len(values) > 1:
                    status = EvidenceStatus.SOURCE_CONFLICT
                else:
                    status = EvidenceStatus.SUPPORTED
        findings.append(Finding(fact.fact_id, status, values))
    supported = sum(finding.status is EvidenceStatus.SUPPORTED for finding in findings)
    return AuditOutput(findings, supported, len(findings) - supported)
