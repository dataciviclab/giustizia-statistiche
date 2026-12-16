# Note tecniche — ucp_numero

## Fonte

- Ministero della Giustizia — DG Statistica, monitoraggio UCP
- File: `UCP_2021_2025_Numero.csv`
- Copertura: 2021–2025

## Struttura e grano

| | |
|---|---|
| Righe clean | 700 |
| Colonne | 6 |
| Anni | 5 (2021–2025) |
| Corti d'appello | 29 |
| Sedi | 140 |
| Ufficio | 1 valore |

Una riga = **anno × ufficio × sede**.
`primary_key = [anno, ufficio, sede]` — 700 chiavi distinte, 0 duplicati.

## Qualità (run 2026-12-15)

- 0 null su tutte le colonne.
- `not_null`: anno, sede, num_ucp_istituiti.
- `ufficio` e `stato` hanno un solo valore distinto nel dataset: sono costanti
  di rilevazione, non dimensioni analitiche.
- `num_ucp_istituiti` è il conteggio delle UCP per sede/anno.

## Mart

| Tabella | Grano | Righe |
|---|---|---:|
| `ucp_numero` | anno × ufficio × sede | 700 |
| `mart_nazionale_trend` | anno | 5 |

## Quirk

- Il nome file parla di “numero” UCP: è il numero di UCP istituite, non il
  numero di procedimenti.
- 140 sedi e 29 corti d'appello nel file.
