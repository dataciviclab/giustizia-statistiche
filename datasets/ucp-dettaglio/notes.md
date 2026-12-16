# Note tecniche — ucp_dettaglio

## Fonte

- Ministero della Giustizia — DG Statistica, monitoraggio UCP
- File `UCP_2021_2025_Dettaglio_UCP.csv` (cp1252, ~48 colonne), sanificato da
  `prepare_dettaglio.py` (header snake_case e tipi)
- Copertura: 2021–2025

## Struttura e grano

| | |
|---|---|
| Righe clean | 741 |
| Colonne clean | 23 |
| Anni | 5 (2021–2025) |
| Corti d'appello | 28 |
| Sedi | 134 |
| Identificativi UCP | 14 |
| `us_num` | 14 |
| Supporto | 6 |

Una riga = **anno × sede × identificativo UCP**.
`primary_key = [anno, sede, identificativo_ucp]` — 741 chiavi distinte,
0 duplicati.

## Qualità (run 2026-12-15)

- `not_null`: anno, sede, identificativo_ucp.
- Molte colonne di dettaglio hanno null strutturali: `us_segreteria_del_pm`
  198, `us_dibattimento_mod_21` 218, `us_spese_di_giustizia` 695,
  `us_affari_civili` 638, `us_impugnazioni` 687, `us_esecuzione_penale` 623.
  Il clean conserva il dettaglio completo; i mart sintetizzano.

## Mart

| Tabella | Grano | Righe |
|---|---|---:|
| `ucp_dettaglio` | anno × sede × identificativo UCP | 741 |
| `mart_sintesi` | anno × corte d'appello × sede | 638 |

## Quirk

- Il CSV originale ha ~48 colonne; il clean ne seleziona 23.
- `descrizione` ha un solo valore distinto in tutto il file: non è una
  dimensione analitica.
