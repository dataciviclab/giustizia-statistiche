# Note tecniche — giustizia_civile_indicatori

## Fonte

- Ministero della Giustizia — Direzione Generale di Statistica
- File XLSX `Indicatori_Civili.xlsx`, tre fogli concatenati:
  `Tribunali e Corti d'Appello`, `Giudici di Pace`, `Tribunali per i Minorenni`
- Copertura: Tribunali/Corti d'Appello 2014–2025; GiP e Minorenni dal 2023

## Struttura e grano

| | |
|---|---|
| Righe clean | 76.799 |
| Colonne | 9 |
| Anni | 12 (2014–2025) |
| Tipi di ufficio | 4 |
| Distretti | 26 |
| Sedi | 382 |
| Macromaterie | 19 |
| Materie | 82 |

Una riga = **anno × fonte × tipo di ufficio × distretto × sede × macromateria ×
materia**.
`primary_key = [anno, fonte, tipo_ufficio, distretto, sede, macromateria,
materia]` — 76.799 chiavi distinte, 0 duplicati.

## Qualità (run 2026-12-15)

- Null: `fonte` 9.830, `distretto` 1.878, `disposition_time_gg` 2.401.
- `not_null`: anno, tipo_ufficio, sede.
- `distretto` è nullo per 1.878 righe, tutte del Tribunale per i Minorenni
  (aggregato nazionale): non usare `distretto` come filtro obbligatorio.
- La copertura dei tre fogli non è omogenea: GiP e Minorenni partono dal 2023.

## Mart

| Tabella | Grano | Righe |
|---|---|---:|
| `giustizia_civile_indicatori` | anno × distretto × tipo di ufficio | 705 |
| `mart_civile_trend` | distretto × tipo di ufficio | 78 |

Il mart di dettaglio aggrega per distretto × tipo di ufficio: quando confronti
serie storiche, usa `mart_civile_trend` (primo/ultimo anno, CAGR).

## Quirk

- `clearance_rate` e `disposition_time_gg` sono calcolate dalla fonte: non sono
  sommabili tra righe, vanno aggregate con pesi (il mart usa la media per sede).
- `fonte` distingue i fogli di origine; valorizzata solo per una parte delle
  righe.
