# Note tecniche — monitoraggio_pnrr_giustizia

## Fonte

- Ministero della Giustizia — DG Statistica, monitoraggio integrato PNRR
- Due CSV (`Monitoraggio_PNRR_Dati_civili.csv`, `Monitoraggio_PNRR_Dati_penali.csv`)
  uniti da `unite_pnrr.py` in un unico `raw_input.csv`
- Copertura: 2019–2025 “Intero anno” + 2026 “Primo semestre”

## Struttura e grano

| | |
|---|---|
| Righe clean | 2.720 |
| Colonne | 15 |
| Anni | 8 (2019–2026) |
| Periodi | 2 (Intero anno, Primo semestre) |
| Materie | 2 (`Civile`, `Penale`) |
| Tipi di ufficio | 3 |
| Distretti | 26 |
| Sedi | 140 |

Una riga = **materia × anno × periodo × tipo di ufficio × ripartizione ×
distretto × sede**.
`primary_key = [materia, anno, periodo, tipo_ufficio, ripartizione, distretto,
sede]` — 2.720 chiavi distinte, 0 duplicati.

## Qualità (run 2026-12-15)

- Null su ripartizione/distretto/sede: 16 righe (sedi nazionali/Cassazione).
- `arretrato` e gli obiettivi 2024/2026 sono nulli per tutte le righe penali
  (i CSV penali non hanno target); sul civile gli obiettivi sono valorizzati
  solo per una parte delle righe (2024: 338/1.360; 2026: 676/1.360).
- `not_null`: materia, anno, periodo, tipo_ufficio.
- 2026 è solo primo semestre: non confrontarlo con un anno intero.

## Mart

| Tabella | Grano | Righe |
|---|---|---:|
| `monitoraggio_pnrr_giustizia` | materia × anno × periodo × ufficio × ripartizione × distretto × sede | 2.720 |
| `mart_nazionale_trend` | anno × periodo × materia × tipo ufficio | 48 |

## Quirk

- I target PNRR riguardano il **cohort dei vecchi arretrati**, non la pendenza
  totale: confrontare `pendenti_obiettivo_*` con `baseline_obiettivo_*`, non con
  `pendenti_fine_periodo`.
- Le due materie hanno colonne diverse: il penale non ha obiettivi PNRR né
  `arretrato`.
