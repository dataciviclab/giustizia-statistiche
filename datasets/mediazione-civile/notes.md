# Note tecniche — mediazione_civile

## Fonte

- Ministero della Giustizia — DG Statistica, rilevazione semestrale mediazione
- File `Mediazione_semestrale_*_Flussi.csv` scaricato via `http_file` diretto
  come `raw_input.csv`
- Il nome del file include il periodo: l'URL nel `dataset.yml` va aggiornato a
  ogni rilascio semestrale (la vecchia pagina di discovery è 404 dopo la
  migrazione del sito)
- Copertura: dal 1° semestre 2024 al 1° semestre 2026

## Struttura e grano

| | |
|---|---|
| Righe clean | 8.756 |
| Colonne | 12 |
| Anni | 3 (2024–2026) |
| Semestri | 2 (`Semestre 1`, `Semestre 2`) |
| Distretti | 26 |
| Tipologie di organismo | 4 |
| Nature della controversia | 22 |

Una riga = **anno × semestre × distretto × tipologia organismo × natura**.
`primary_key = [anno, semestre, distretto, tipologia_organismo, natura]` —
8.756 chiavi distinte, 0 duplicati.

## Qualità (run 2026-12-15)

- 0 null su tutte le colonne.
- `not_null`: anno, semestre, distretto, tipologia_organismo, natura.
- Il 2026 copre solo il primo semestre: non è un anno completo.

## Mart

| Tabella | Grano | Righe |
|---|---|---:|
| `mediazione_civile` | anno × semestre × distretto × tipo organismo × natura | 8.756 |
| `mart_nazionale_trend` | anno × semestre × tipologia organismo | 20 |

## Quirk

- **URL rotante**: il nome file contiene il periodo; aggiornare l'URL nel
  config a ogni rilascio semestrale.
- Il portale pubblica altri CSV con grani diversi (Organismi, Categoria,
  Durata, Assistenza): non sono inclusi in questo dataset.
- I flussi sono semestrali, non annuali: non aggregare due semestri senza
  dichiarare che il 2026 è parziale.
