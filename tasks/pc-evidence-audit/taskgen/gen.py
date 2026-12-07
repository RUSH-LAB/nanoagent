"""Writes each pc-evidence-audit case's files: the source pages an extraction model read (pages/<document>/page-<n>.txt)
and the facts it extracted with their quoted evidence line (extracted.jsonl). Run from the repo root."""

import json
from pathlib import Path

OUT = Path.cwd() / "tasks/pc-evidence-audit/use-cases/files"

CASES = {
    # A personal auto policy pack and its endorsement, as the document system's text layer stores them.
    "001": {
        "pages": {
            ("policy-2026-0441", 1): ["NORTHFIELD MUTUAL INSURANCE COMPANY", "Personal Auto Policy - Declarations",
                                      "policy_no=PA-2026-0441", "named_insured=Ada Lovelace",
                                      "mailing_address=12 Wren Close, Leeds LS6 2QT",
                                      "policy_period=2026-03-01 to 2027-03-01",
                                      "This declarations page forms part of your policy and should be read with it.",
                                      "vehicle=2021 Toyota Corolla Hybrid", "collision_deductible=500",
                                      "collision_deductible=500", "comprehensive_deductible=250", "additional_driver=",
                                      "discount_codes=MULTI=5%,SAFE=10%", "  windscreen_cover=included"],
            ("policy-2026-0441", 2): ["COVERAGE SUMMARY", "liability_limit=100000", "liability_limit=250000",
                                      "coverage_status=active",
                                      "Limits apply per occurrence unless stated otherwise."],
            ("endorsement-9", 1): ["ENDORSEMENT EP-9 - Named Driver Added", "endorsement_no=EP-9",
                                   "effective_date=2026-06-15", "additional_premium=750"],
        },
        "facts": [
            ("e01", "policy-2026-0441", 1, "named_insured", "Ada Lovelace", "named_insured=Ada Lovelace"),
            ("e02", "policy-2026-0441", 1, "additional_driver", "", "additional_driver="),
            ("e03", "policy-2026-0441", 1, "discount_codes", "MULTI=5%,SAFE=10%", "discount_codes=MULTI=5%,SAFE=10%"),
            ("e04", "policy-2026-0441", 1, "collision_deductible", "500", "collision_deductible=500"),
            ("e05", "policy-2026-0441", 1, "windscreen_cover", "included", "  windscreen_cover=included"),
            ("e06", "policy-2026-0441", 2, "coverage_status", "active", "coverage_status=active"),
            ("e07", "policy-2026-0441", 2, "liability_limit", "100000", "liability_limit=100000"),
            ("e08", "endorsement-9", 1, "additional_premium", "750", "additional_premium=750"),
            ("e09", "endorsement-9", 2, "additional_premium", "750", "additional_premium=750"),
            ("e10", "renewal-2027", 1, "premium", "790", "premium=790"),
        ],
    },
    # A mortgage application and a pay stub.
    "002": {
        "pages": {
            ("application-77", 1): ["UNIFORM RESIDENTIAL LOAN APPLICATION", "Section 1: Borrower Information", "applicant=Maria Gonzalez", "co_applicant=", "loan_amount=420000", "term_years=30",
                                    "Applicant signed on the last page.", "employer=Northwind Traders"],
            ("application-77", 2): ["Section 4: Loan and Property Information", "property=14 Elm St, Unit 3", "appraisal=455000", "appraisal=455000"],
            ("paystub-03", 1): ["EARNINGS STATEMENT", "Pay period: 01 Mar 2026 - 31 Mar 2026", "employer=Northwind Traders Inc.", "gross_monthly=7850.00", "net_monthly=5612.40",
                                "Employer=Northwind Traders"],
        },
        "facts": [
            ("a1", "application-77", 1, "applicant", "Maria Gonzalez", "applicant=Maria Gonzalez"),
            ("a2", "application-77", 1, "co_applicant", "", "co_applicant="),
            ("a3", "application-77", 1, "loan_amount", "420,000", "loan_amount=420000"),
            ("a4", "application-77", 1, "term_years", "30", "term_years=30 "),
            ("a5", "application-77", 2, "appraisal", "455000", "appraisal=455000"),
            ("a6", "application-77", 2, "property", "14 Elm St, Unit 3", "property=14 Elm St"),
            ("a7", "paystub-03", 1, "employer", "Northwind Traders", "Employer=Northwind Traders"),
            ("a8", "paystub-03", 1, "gross_monthly", "7850.00", "gross_monthly=7850.00"),
            ("a9", "application-77", 1, "employer", "Northwind Traders", "employer=Northwind Traders"),
            ("a10", "paystub-03", 1, "net_monthly", "5612.40", ""),
        ],
    },
    # A lab report with a corrected result.
    "003": {
        "pages": {
            ("lab-report-5521", 1): ["RIVERSIDE CLINICAL LABORATORY", "Final Report", "patient=J. Okafor", "sample_id=S-5521", "hba1c=6.1", "glucose=104",
                                     "Result corrected after re-run:", "hba1c=5.9", "ldl=131"],
            ("lab-report-5521", 2): ["Authorisation", "reviewed_by=Dr. Chen", "comment=Within range = no action", "flag=none"],
        },
        "facts": [
            ("r1", "lab-report-5521", 1, "patient", "J. Okafor", "patient=J. Okafor"),
            ("r2", "lab-report-5521", 1, "hba1c", "5.9", "hba1c=5.9"),
            ("r3", "lab-report-5521", 1, "glucose", "104", "glucose=104"),
            ("r4", "lab-report-5521", 2, "comment", "Within range = no action", "comment=Within range = no action"),
            ("r5", "lab-report-5521", 2, "comment", "Within range", "comment=Within range = no action"),
            ("r6", "lab-report-5521", 1, "ldl", "131", "flag=none"),
            ("r7", "lab-report-5521", 2, "reviewed_by", "Dr. Chen", "reviewed_by=Dr. Chen"),
            ("r8", "lab-report-5521", 1, "sample_id", "S-5521", "Result corrected after re-run:"),
        ],
    },
    # A shipping invoice in several languages.
    "004": {
        "pages": {
            ("invoice-ZH-208", 1): ["COMMERCIAL INVOICE 商业发票", "Invoice No. ZH-208", "seller=上海明华贸易有限公司", "buyer=Kühne Logistik GmbH", "total=12 480,00",
                                    "currency=EUR", "incoterm=FOB", "incoterm=FOB Shanghai"],
            ("packing-list-208", 1): ["PACKING LIST", "Ref. ZH-208", "cartons=48", "gross_kg=1290.5", "marks=KL/208/1-48"],
        },
        "facts": [
            ("i1", "invoice-ZH-208", 1, "seller", "上海明华贸易有限公司", "seller=上海明华贸易有限公司"),
            ("i2", "invoice-ZH-208", 1, "buyer", "Kuhne Logistik GmbH", "buyer=Kühne Logistik GmbH"),
            ("i3", "invoice-ZH-208", 1, "total", "12 480,00", "total=12 480,00"),
            ("i4", "invoice-ZH-208", 1, "incoterm", "FOB", "incoterm=FOB"),
            ("i5", "packing-list-208", 1, "cartons", "48", "cartons=48"),
            ("i6", "packing-list-208", 1, "marks", "KL/208/1-48", "marks=KL/208/1-48"),
            ("i7", "packing-list-208", 1, "gross_kg", "1290.5", "gross_kg=1290.50"),
            ("i8", "invoice-ZH-208", 1, "currency", "EUR", "currency=EUR"),
            ("i9", "invoice-ZH-208", 2, "currency", "EUR", "currency=EUR"),
        ],
    },
    # A tenancy agreement with a schedule.
    "005": {
        "pages": {
            ("lease-118", 1): ["ASSURED SHORTHOLD TENANCY AGREEMENT", "Property: Flat 2, 9 Quay Street, Bristol", "tenant=Sam O'Neil", "landlord=Harbour Lets Ltd", "rent=1450", "deposit=2900",
                               "start_date=2027-02-01", "pets=no", "pets=cat"],
            ("lease-118", 3): ["SCHEDULE OF CONDITION", "kitchen=good", "bathroom=fair ", "keys=3"],
        },
        "facts": [
            ("l1", "lease-118", 1, "tenant", "Sam O'Neil", "tenant=Sam O'Neil"),
            ("l2", "lease-118", 1, "rent", "1450", "rent=1450"),
            ("l3", "lease-118", 1, "pets", "no", "pets=no"),
            ("l4", "lease-118", 3, "bathroom", "fair", "bathroom=fair"),
            ("l5", "lease-118", 3, "bathroom", "fair ", "bathroom=fair "),
            ("l6", "lease-118", 2, "deposit", "2900", "deposit=2900"),
            ("l7", "lease-118", 1, "deposit", "2900", "rent=1450"),
            ("l8", "lease-118", 3, "keys", "3", "keys=3"),
            ("l9", "lease-118", 1, "start_date", "2027-02-01", "SCHEDULE OF CONDITION"),
        ],
    },
}

for case, data in CASES.items():
    folder = OUT / case
    for (document, page), lines in data["pages"].items():
        path = folder / "pages" / document / f"page-{page}.txt"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("".join(line + "\n" for line in lines), encoding="utf-8")
    with open(folder / "extracted.jsonl", "w", encoding="utf-8") as handle:
        for fact_id, document, page, key, value, quote in data["facts"]:
            handle.write(json.dumps({"id": fact_id, "document": document, "page": page, "field": key, "value": value,
                                     "evidence": quote}, ensure_ascii=False) + "\n")
    print(case, len(data["facts"]), "facts")
