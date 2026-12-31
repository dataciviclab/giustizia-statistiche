"""Contratti del data layer MART della dashboard."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path

import pandas as pd
import pytest

DASHBOARD = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(DASHBOARD))
sources = importlib.import_module("sources")


def _reset_cache() -> None:
    clear = getattr(sources.load_flussi_trend, "clear", None)
    if clear:
        clear()


@pytest.mark.contract
def test_flussi_civile_da_mart_summary_per_distretto(monkeypatch):
    df = pd.DataFrame(
        {
            "anno": [2025, 2025, 2025, 2024],
            "livello_aggregazione": ["nazionale", "distretto", "distretto", "distretto"],
            "distretto": [None, "Roma", "Milano", "Roma"],
            "sopravvenuti_totali": [100, 60, 40, 50],
            "definiti_totali": [90, 55, 35, 45],
            "pendenti_finali_totali": [10, 5, 5, 6],
        }
    )
    calls: list[tuple[str, str, int]] = []

    def fake_load_mart(slug: str, table: str, year: int) -> pd.DataFrame:
        calls.append((slug, table, year))
        return df

    monkeypatch.setattr(sources, "load_mart", fake_load_mart)
    _reset_cache()
    out = sources.load_flussi_trend("civile_flussi", "Roma")
    _reset_cache()

    assert calls == [("civile_flussi", "mart_summary", sources.QUADRO_YEAR)]
    assert list(out.columns) == ["anno", "sopravvenuti", "definiti", "pendenti"]
    assert out.to_dict("records") == [
        {"anno": 2024, "sopravvenuti": 50, "definiti": 45, "pendenti": 6},
        {"anno": 2025, "sopravvenuti": 60, "definiti": 55, "pendenti": 5},
    ]


@pytest.mark.contract
def test_flussi_civile_da_mart_summary_nazionale(monkeypatch):
    df = pd.DataFrame(
        {
            "anno": [2025, 2025],
            "livello_aggregazione": ["nazionale", "distretto"],
            "distretto": [None, "Roma"],
            "sopravvenuti_totali": [100, 60],
            "definiti_totali": [90, 55],
            "pendenti_finali_totali": [10, 5],
        }
    )
    monkeypatch.setattr(sources, "load_mart", lambda *a, **k: df)
    _reset_cache()
    out = sources.load_flussi_trend("civile_flussi")
    _reset_cache()

    assert out.to_dict("records") == [
        {"anno": 2025, "sopravvenuti": 100, "definiti": 90, "pendenti": 10}
    ]


@pytest.mark.contract
def test_flussi_penale_da_mart(monkeypatch):
    df = pd.DataFrame(
        {
            "anno": [2025, 2025, 2025, 2024],
            "tipo_ufficio": ["Tribunale", "Tribunale", "Procura", "Tribunale"],
            "distretto": ["Roma", "Roma", "Roma", "Milano"],
            "tot_sopravvenuti": [60, 40, 20, 10],
            "tot_definiti": [55, 30, 15, 8],
            "tot_pendenti": [12, 7, 4, 3],
        }
    )
    calls: list[tuple[str, str, int]] = []

    def fake_load_mart(slug: str, table: str, year: int) -> pd.DataFrame:
        calls.append((slug, table, year))
        return df

    monkeypatch.setattr(sources, "load_mart", fake_load_mart)
    _reset_cache()
    out = sources.load_flussi_trend("penale_flussi", "Roma")
    _reset_cache()

    assert calls == [("penale_flussi", "penale_flussi", sources.QUADRO_YEAR)]
    assert list(out.columns) == ["anno", "sopravvenuti", "definiti", "pendenti"]
    assert out.to_dict("records") == [
        {"anno": 2025, "sopravvenuti": 120, "definiti": 100, "pendenti": 23}
    ]


def test_flussi_slug_non_supportato(monkeypatch):
    monkeypatch.setattr(sources, "load_mart", lambda *a, **k: pd.DataFrame())
    with pytest.raises(ValueError, match="slug flussi non supportato"):
        sources.load_flussi_trend("altro")


@pytest.mark.policy
def test_dashboard_non_legge_clean() -> None:
    """La dashboard legge solo MART: la pagina SQL resta l'unico accesso clean."""
    forbidden = ("query_clean", "load_clean", "render_sql_query", "FROM clean_input")
    files = [DASHBOARD / "sources.py", *sorted((DASHBOARD / "pages").glob("*.py"))]
    for path in files:
        if path.name == "05_SQL.py":
            continue
        text = path.read_text()
        for marker in forbidden:
            assert marker not in text, f"{path.name}: usa {marker}"
