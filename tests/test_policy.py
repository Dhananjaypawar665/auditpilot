
import pytest

from auditpilot.tools.policy_tools import (
    load_policy_clauses,
    retrieve_policy
)

from auditpilot.tools.compliance import (
    check_policy_compliance
)


def test_policy_clause_count():
    clauses = load_policy_clauses()
    assert len(clauses) == 8


@pytest.mark.parametrize(
    "query, expected_clause",
    [
        ("employees approve their own transactions", "4.3"),
        ("splitting payments bypass approval limits", "4.4"),
        ("vendor GSTIN PAN verification", "5.1"),
        ("vendor employee bank accounts independent", "5.2"),
        ("Sunday round amount payments", "6.1"),
    ]
)
def test_policy_retrieval(query, expected_clause):

    output = retrieve_policy(query)

    assert output["matches"]
    assert (
        output["matches"][0]["clause_id"]
        == expected_clause
    )


def test_empty_query():
    assert retrieve_policy("")["matches"] == []


def test_irrelevant_query():

    output = retrieve_policy(
        "astronomy telescope galaxy"
    )

    assert output["matches"] == []


def test_compliance_findings():

    output = check_policy_compliance()

    assert output["finding_count"] == 6


def test_policy_citations():

    output = check_policy_compliance()

    valid_clauses = {
        c["clause_id"]: c["text"]
        for c in load_policy_clauses()
    }

    for finding in output["findings"]:

        assert finding["clause_id"] in valid_clauses

        assert finding["policy_quote"] == (
            valid_clauses[finding["clause_id"]]
        )

        assert finding["entry_ids"]


def test_self_approval_policy():

    output = check_policy_compliance()

    finding = next(
        f for f in output["findings"]
        if f["category"] == "self_approval"
    )

    assert finding["clause_id"] == "4.3"
    assert len(finding["entry_ids"]) == 8


def test_split_payment_policy():

    output = check_policy_compliance()

    finding = next(
        f for f in output["findings"]
        if f["category"] == "split_payment"
    )

    assert finding["clause_id"] == "4.4"
    assert len(finding["entry_ids"]) == 18


def test_deterministic_retrieval():

    query = "vendor bank account"

    assert (
        retrieve_policy(query)
        == retrieve_policy(query)
    )
