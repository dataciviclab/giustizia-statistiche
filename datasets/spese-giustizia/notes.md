# Note tecniche — spese_giustizia

## Fonte

- Ministero della Giustizia — DG Statistica, spese di giustizia
- File XLSX `SpeseGiustizia_20142025.xlsx`, foglio `Dati`
- Copertura: 2014–2025 in un unico file snapshot

## Struttura e grano

| | |
|---|---|
| Righe clean | 6.594 |
| Colonne | 5 |
| Anni | 12 (2014–2025) |
| Distretti/aggregati | 28 |
| Tipi di spesa | 4 |
| Dettagli tipo spesa | 21 |

Una riga = **anno × distretto × tipo di spesa × dettaglio tipo spesa**.
`primary_key = [anno, distretto, tipo_spesa, dettaglio_tipo_spesa]` —
6.594 chiavi distinte, 0 duplicati.

## Qualità (run 2026-12-15)

- 0 null su tutte le colonne.
- `not_null`: anno, distretto, tipo_spesa.
- `importo` è l'importo a carico dell'erario.

## Mart

| Tabella | Grano | Righe |
|---|---|---:|
| `spese_giustizia` | anno × distretto × tipo spesa | 1.256 |
| `mart_nazionale_trend` | anno × tipo spesa | 48 |

## Quirk

- `distretto` contiene anche aggregati (`Nazionale`, `Interdistrettuale`):
  non sommarli ai 26 distretti. Dal 2025 la fonte è cambiata
  (Modello 1/A/SG → DATALAKE/SIAMM) e questi aggregati compaiono solo dal 2025:
  non sono totali, sono voci a sé.
- Confronti tra anni: verificare se il perimetro dei distretti è stabile.
