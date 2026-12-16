# Note tecniche — monitoraggio_occ

## Fonte

- Ministero della Giustizia — DG Statistica
- File: `Monitoraggio_OCC.csv` (procedura di sovraindebitamento / OCC)
- Copertura: 2024–2025

## Struttura e grano

| | |
|---|---|
| Righe clean | 216 |
| Colonne | 17 |
| Anni | 2 (2024–2025) |
| Macro aree | 3 |
| Distretti | 26 |
| Tipologie di procedimento | 4 |

Una riga = **anno × macro area × distretto × tipologia di procedimento**.
`primary_key = [anno, macro_area, distretto, tipologia_procedimento]` —
216 chiavi distinte, 0 duplicati.

## Qualità (run 2026-12-15)

- Molti null **strutturali**, dipendenti dalla tipologia di procedimento:
  - `Esdebitazione del debitore incapiente` usa `aperte`, `chiuse_per_rinuncia`,
    `chiuse_accolte`, `chiuse_rigettate`; non usa `iscritti`, `rinuncia` né i
    `definiti_*` per tipo;
  - `Concordato minore` e `Ristrutturazione dei debiti` usano `iscritti`,
    `rinuncia`, `definiti_istanze_non_ammissibili`, `definiti_diniego_omologazione`,
    `definiti_sentenza_omologazione`; non usano `aperte`/`chiuse_*`;
  - `Liquidazione controllata` usa `iscritti`, `rinuncia`,
    `definiti_istanze_non_ammissibili`, `definiti_sentenza_ammissione`.
- `pendenti_iniziali`, `definiti`, `pendenti_finali` sono valorizzati su tutte
  le righe; ogni tipologia ha 54 righe.

## Mart

| Tabella | Grano | Righe |
|---|---|---:|
| `monitoraggio_occ` | anno × macro area × distretto × tipologia | 216 |
| `mart_nazionale_trend` | anno × tipologia | 8 |

## Quirk

- I null non sono errori: sono il risultato di un tracciato che raccoglie
  colonne diverse per tipologia di procedimento. Non usare un `COALESCE` a 0
  senza dichiararlo.
- `macro_area` è una ripartizione geografica macro, non un comparto SIOPE.
