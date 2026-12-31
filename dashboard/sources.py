"""Fonti dati per il Cruscotto Giustizia.

Wrappa lab_connectors.duckdb.queries con @st.cache_data.
Anni derivati dal registry del repo; dati letti dai MART su GCS
(prefix `giustizia-statistiche/`). Solo la pagina SQL legge il clean.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import streamlit as st

from lab_connectors.duckdb.queries import (
    detect_local_root,
    load_mart_all_years as _load_mart_all_years,
    load_mart_table as _load_mart_table,
)
from lab_connectors.formatters import fmt_eur, fmt_num, fmt_pct  # noqa: F401  (re-export)

ROOT = Path(__file__).parent.parent
PREFIX = "giustizia-statistiche/"
LOCAL_ROOT = detect_local_root(repo_root=ROOT)

# Anno dello snapshot quadro (compose) — le serie complete vivono nella partizione
QUADRO_YEAR = 2025
PNRR_YEAR = 2026


def _registry() -> dict:
    return json.loads((ROOT / "registry" / "registry.json").read_text(encoding="utf-8"))


@st.cache_data(ttl=3600, show_spinner=False)
def years_from_registry() -> dict[str, tuple[int, int]]:
    """Slug → (start, end) dal registry del repo."""
    out: dict[str, tuple[int, int]] = {}
    for d in _registry().get("datasets", []):
        period = d.get("period") or {}
        if "start" in period and "end" in period:
            out[d["slug"]] = (int(period["start"]), int(period["end"]))
    return out


@st.cache_data(ttl=3600, show_spinner=False)
def slugs_from_registry() -> list[str]:
    return [d["slug"] for d in _registry().get("datasets", [])]


def load_mart(slug: str, table: str, year: int):
    """Carica una tabella mart da GCS (cached 1h)."""
    return _load_mart_table(slug, table, year, prefix=PREFIX, local_root=LOCAL_ROOT)


def load_mart_years(slug: str, table: str, years: list[int]):
    """Carica un mart su più partizioni anni (union by name)."""
    return _load_mart_all_years(slug, table, years, prefix=PREFIX, local_root=LOCAL_ROOT)


# -- Loader tematici ---------------------------------------------------------


@st.cache_data(ttl=3600, show_spinner=False)
def load_quadro(year: int = QUADRO_YEAR) -> pd.DataFrame:
    return load_mart("quadro_distretto", "mart_quadro", year)


@st.cache_data(ttl=3600, show_spinner=False)
def load_nazionale(year: int = QUADRO_YEAR) -> pd.DataFrame:
    return load_mart("quadro_distretto", "mart_nazionale", year)


@st.cache_data(ttl=3600, show_spinner=False)
def load_flussi_trend(slug: str, distretto: str | None = None) -> pd.DataFrame:
    """Serie storica iscritti/definiti/pendenti dai MART dei flussi."""
    if slug == "civile_flussi":
        df = load_mart("civile_flussi", "mart_summary", QUADRO_YEAR)
        if distretto:
            df = df[
                (df["livello_aggregazione"] == "distretto")
                & (df["distretto"] == distretto)
            ]
        else:
            df = df[df["livello_aggregazione"] == "nazionale"]
        out = df[
            ["anno", "sopravvenuti_totali", "definiti_totali", "pendenti_finali_totali"]
        ].rename(
            columns={
                "sopravvenuti_totali": "sopravvenuti",
                "definiti_totali": "definiti",
                "pendenti_finali_totali": "pendenti",
            }
        )
        return out.sort_values("anno").reset_index(drop=True)

    if slug == "penale_flussi":
        df = load_mart("penale_flussi", "penale_flussi", QUADRO_YEAR)
        if distretto:
            df = df[df["distretto"] == distretto]
        out = (
            df.groupby("anno", as_index=False)
            .agg(
                sopravvenuti=("tot_sopravvenuti", "sum"),
                definiti=("tot_definiti", "sum"),
                pendenti=("tot_pendenti", "sum"),
            )
            .sort_values("anno")
            .reset_index(drop=True)
        )
        return out

    raise ValueError(f"slug flussi non supportato: {slug}")


@st.cache_data(ttl=3600, show_spinner=False)
def load_clearance_trend(distretto: str | None = None) -> pd.DataFrame:
    """Clearance trend civile + penale (Tribunali) da entrambi i marts."""
    civ = load_mart("giustizia_civile_indicatori", "mart_civile_trend", QUADRO_YEAR)
    pen = load_mart("giustizia_penale_indicatori", "mart_penale_trend", QUADRO_YEAR)
    civ = civ[civ["tipo_ufficio"] == "Tribunale"]
    pen = pen[pen["tipo_ufficio"] == "Tribunale"]
    if distretto:
        civ = civ[civ["distretto"] == distretto]
        pen = pen[pen["distretto"] == distretto]
    merged = civ.merge(
        pen[["distretto", "first_year", "last_year", "first_cr", "last_cr", "delta_cr_abs"]],
        on="distretto",
        how="left",
        suffixes=("_civ", "_pen"),
    )
    return merged


@st.cache_data(ttl=3600, show_spinner=False)
def load_spese_composizione() -> pd.DataFrame:
    return load_mart("spese_giustizia", "mart_nazionale_trend", QUADRO_YEAR)


@st.cache_data(ttl=3600, show_spinner=False)
def load_pnrr_sedi(anno: int = 2025) -> pd.DataFrame:
    """Pendenti vs target per sede (Civile, Tribunale, Intero anno)."""
    df = load_mart(
        "monitoraggio_pnrr_giustizia", "monitoraggio_pnrr_giustizia", PNRR_YEAR
    )
    mask = (
        (df["materia"] == "Civile")
        & (df["tipo_ufficio"] == "Tribunale")
        & (df["periodo"] == "Intero anno")
        & (df["anno"] == anno)
    )
    return df[mask].copy()


@st.cache_data(ttl=3600, show_spinner=False)
def load_pnrr_nazionale() -> pd.DataFrame:
    df = load_mart("monitoraggio_pnrr_giustizia", "mart_nazionale_trend", PNRR_YEAR)
    return df[(df["materia"] == "Civile") & (df["tipo_ufficio"] == "Tribunale")].copy()
