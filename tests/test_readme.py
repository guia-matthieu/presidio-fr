import re
from pathlib import Path

import pytest

README = Path(__file__).parents[1] / "README.md"


@pytest.mark.nlp
def test_the_example_also_finds_names_emails_phones_and_ibans(capsys):
    pytest.importorskip("fr_core_news_sm")
    (code,) = re.findall(r"```python\n(.*?)```", README.read_text("utf-8"), re.S)
    scope = {}
    exec(code, scope)
    assert capsys.readouterr().out.strip()
    text = (
        "Marie Dupont, marie.dupont@example.org, 06 12 34 56 78, "
        "IBAN FR7630006000011234567890189, SIRET 120 027 016 00563"
    )
    results = scope["analyzer"].analyze(text, language="fr")
    found = {r.entity_type for r in results}
    assert found >= {
        "PERSON",
        "EMAIL_ADDRESS",
        "PHONE_NUMBER",
        "IBAN_CODE",
        "FR_SIRET",
    }


def test_links_are_absolute_so_that_they_work_on_pypi():
    targets = re.findall(r"\]\(([^)]+)\)", README.read_text("utf-8"))
    assert targets
    assert [t for t in targets if not t.startswith("https://")] == []
