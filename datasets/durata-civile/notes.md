# Note tecniche — durata_civile

## Fonte

- Ministero della Giustizia — DG Statistica, durata dei procedimenti civili
- Due file XLSX: `Durata_SICID_20142025.xlsx` e `Durata_SIECIC_20142025.xlsx`
- Foglio dati `data`/`Data` (match case-insensitive), colonna `registro`
  iniettata per sorgente (`SICID`/`SIECIC`)
- Copertura: 2014–2025

## Struttura e grano

| | |
|---|---|
| Righe clean | 21.840 |
| Colonne | 10 |
| Anni | 12 (2014–2025) |
| Registri | 2 (SICID, SIECIC) |
| Distretti | 27 |
| Sedi | 141 |
| Materie | 10 |
| Livelli di aggregazione | 3 (Circondariale, Distrettuale, Nazionale) |

Una riga = **registro × livello di aggregazione × distretto × tipo ufficio ×
sede × materia × anno**.
`primary_key = [registro, ripartizione, distretto, tipo_ufficio, sede,
livello_aggregazione, materia, anno]` — 21.840 chiavi distinte, 0 duplicati.

`ripartizione` è nulla per 8.016 righe, distribuite su tutti i livelli di
aggregazione (Circondariale 6.720, Distrettuale 1.248, Nazionale 48): non è una
dimensione sempre valorizzata.

## Qualità (run 2026-12-15)

- Null: `ripartizione` 8.016, `durata_media_gg` 0, `definiti` 0.
- `not_null`: registro, anno, sede, materia.
- Due registri distinti (SICID ordinario, SIECIC esecuzioni): non sommarli
  senza dichiarare il perimetro.

## Mart

| Tabella | Grano | Righe |
|---|---|---:|
| `durata_civile` | anno × registro × distretto × sede × materia | 16.800 |
| `mart_nazionale_trend` | anno × registro × materia | 120 |

`mart_nazionale_trend` usa il livello Nazionale dove pubblicato; per le materie
senza Nazionale (SIECIC circondariale) calcola dai circondari pesando per
`definiti` (`origine = 'calcolato_da_circondari'`).

## Quirk

- Il workbook ha un foglio descrittivo e il foglio dati: `sheet_name: data`
  evita di leggere il descrittivo.
- Le righe Nazionali sono aggregate dalla fonte: non vanno sommate alle righe
  distrettuali/circondariali.
