import pytest

from job_radar.platform.evaluation import context, validated
from job_radar.platform.models import Assessment, Finding, Settings, score


@pytest.mark.parametrize("pay", [
    {}, {"salary_currency": "PLN", "salary_period": "month", "salary_kind": "base", "salary_min": 22000},
    {"salary_currency": "EUR", "salary_period": "year", "salary_kind": "unspecified", "salary_min": 120000},
    {"salary_currency": "EUR", "salary_period": "year", "salary_kind": "total", "salary_max": 150000},
    {"salary_currency": "EUR", "salary_period": "year", "salary_kind": "base"},
])
def test_incomparable_pay_cannot_become_a_rating(row, pay):
    settings = Settings(salary_min=105000)
    result = Assessment(findings=[Finding(criterion_id="compensation_fit", value=2, confidence=.99, evidence=["p0"])])
    result = validated(result, settings, context(row | pay, settings)["passages"])
    finding = next(f for f in result.findings if f.criterion_id == "compensation_fit")
    assert finding.value is None and finding.confidence == 0


def test_matching_annual_base_pay_can_be_rated(row):
    settings = Settings(salary_min=105000)
    job = row | {"salary_currency": "EUR", "salary_period": "year", "salary_kind": "base", "salary_min": 120000}
    result = validated(Assessment(findings=[Finding(criterion_id="compensation_fit", value=8, evidence=["p0"])]), settings, context(job, settings)["passages"])
    assert next(f for f in result.findings if f.criterion_id == "compensation_fit").value == 10




def test_metadata_alone_cannot_confirm_hiring_eligibility(row):
    settings = Settings(salary_min=105000)
    for value, refs, expected in [("met", ["p0"], "unknown"), ("unmet", ["p0"], "unknown"), ("met", ["p1"], "met")]:
        result = validated(Assessment(findings=[Finding(criterion_id="location", value=value, confidence=.99, evidence=refs)]), settings, context(row, settings)["passages"])
        assert next(f for f in result.findings if f.criterion_id == "location").value == expected


def test_unconfigured_product_interest_is_dormant_but_manual_override_counts():
    settings = Settings(salary_min=105000)
    assessment = Assessment(findings=[Finding(criterion_id="technical_fit", value=8), Finding(criterion_id="career_growth", value=6)])
    result = score(assessment.model_dump(), settings)
    assert result["match"] == 8 and result["coverage"] == .667
    settings.product_interests = "Databases"
    assert score(assessment.model_dump(), settings)["match"] == 8
    settings.product_interests = ""
    assert score(assessment.model_dump(), settings, {"product_interest": 10})["match"] == 8.4
    assert score(assessment.model_dump(), settings, {"product_interest": "unknown"})["match"] == 8
