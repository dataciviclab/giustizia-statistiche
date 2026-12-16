# Note tecniche — durata_penale_medie

## Fonte

- Ministero della Giustizia — DG Statistica
- File: `Durate_medie_penali_20142025.csv`
- Copertura: 2014–2025

## Struttura e grano

| | |
|---|---|
| Righe clean | 16.697 |
| Colonne | 7 |
| Anni | 12 (2014–2025) |
| Dettagli territoriali | 3 |
| Uffici | 3 |
| Distretti | 26 |
| Sedi | 140 |
| Sezioni | 11 |

Una riga = **anno × dettaglio territoriale × ufficio × distretto × sede ×
sezione**.
`primary_key = [dettaglio_territoriale, ufficio, distretto, sede,
sezione_ufficio, anno]` — 16.697 chiavi distinte, 0 duplicati.

## Qualità (run 2026-12-15)

- Null: `distretto` 132, `sede` 3.557 (righe aggregate nazionali o senza sede).
- `not_null`: anno, ufficio, durata_media_gg.
- `durata_media_gg` sempre valorizzata.

## Mart

| Tabella | Grano | Righe |
|---|---|---:|
| `durata_penale_medie` | anno × dettaglio territoriale × ufficio × distretto × sede × sezione | 13.272 |

## Quirk

- `dettaglio_territoriale` distingue livelli (nazionale, distrettuale,
  circondariale/sede): filtrare su un livello prima di aggregare, altrimenti si
  sommano righe di perimetro diverso.
- Le righe nazionali hanno `distretto`/`sede` nulli.
