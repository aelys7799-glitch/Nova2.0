import json

import pytest

import revenus.store as store
from revenus.store import (
    list_leads,
    list_opportunities,
    save_lead,
    save_opportunity,
    save_report,
)


@pytest.fixture(autouse=True)
def data_dir(tmp_path, monkeypatch):
    path = tmp_path / "data"
    monkeypatch.setattr(store, "DATA_DIR", path)
    monkeypatch.setattr(store, "LEADS_FILE", path / "leads.json")
    monkeypatch.setattr(store, "OPPORTUNITIES_FILE", path / "opportunities.json")
    monkeypatch.setattr(store, "REPORTS_DIR", path / "reports")
    return path


def test_save_and_list_lead(data_dir):
    message = save_lead(name="Acme Corp", company="Acme", contact_info="a@acme.io")
    assert "Acme Corp" in message
    leads = list_leads()
    assert len(leads) == 1
    assert leads[0]["status"] == "nouveau"
    on_disk = json.loads((data_dir / "leads.json").read_text(encoding="utf-8"))
    assert on_disk[0]["name"] == "Acme Corp"


def test_duplicate_lead_is_rejected():
    save_lead(name="Acme Corp")
    with pytest.raises(Exception, match="déjà"):
        save_lead(name="acme corp")


def test_save_and_filter_opportunities(data_dir):
    save_opportunity(title="Écart prix A", kind="ecommerce", details="x", estimated_value="200 EUR")
    save_opportunity(title="Mission B", kind="freelance", details="y")
    assert len(list_opportunities()) == 2
    ecommerce = list_opportunities(kind="ecommerce")
    assert [item["title"] for item in ecommerce] == ["Écart prix A"]
    assert (data_dir / "opportunities.json").exists()


def test_save_report_writes_markdown(data_dir):
    result = save_report(title="Brief du jour", content="Contenu de test")
    written = list((data_dir / "reports").glob("*.md"))
    assert len(written) == 1
    assert "Brief du jour" in written[0].read_text(encoding="utf-8")
    assert result.startswith("Rapport sauvegardé")


def test_save_report_suffix_on_collision(data_dir):
    save_report(title="Brief", content="1")
    save_report(title="Brief", content="2")
    files = sorted(p.name for p in (data_dir / "reports").glob("*.md"))
    assert len(files) == 2
    assert files[0] != files[1]
