# Note tecniche — durata_penale_classi

## Fonte

- Ministero della Giustizia — DG Statistica
- File: `Durate_penali_per_classi_20142025.csv`
- Copertura: 2014–2025

## Struttura e grano

| | |
|---|---|
| Righe clean | 45.600 |
| Colonne | 7 |
| Anni | 12 (2014–2025) |
| Uffici | 3 |
| Distretti | 26 |
| Sedi | 140 |
| Sezioni | 10 |
| Classi di tempo | 9 |

Una riga = **anno × ufficio × distretto × sede × sezione × classe di tempo**.
`primary_key = [ufficio, distretto, sede, sezione_ufficio, classe_tempo, anno]`
— 45.600 chiavi distinte, 0 duplicati.

## Qualità (run 2026-12-15)

- 0 null su tutte le colonne.
- `not_null`: anno, ufficio, classe_tempo.

## Mart

| Tabella | Grano | Righe |
|---|---|---:|
| `durata_penale_classi` | anno × ufficio × distretto × sede × sezione × classe | 45.600 |
| `mart_classi_sintesi` | anno × distretto × ufficio × classe | 4.992 |

## Quirk

- `sezione_ufficio` ha 10 valori: le classi di durata non sono confrontabili
  tra sezioni con classificazione diversa (es. 4 mesi vs 2 anni).
- `classe_tempo` è una categoria ordinale della fonte: non usarla come numero.
- Il clean conserva il dettaglio per sede; per i confronti territoriali usare
  il mart di sintesi o aggregare per distretto.
