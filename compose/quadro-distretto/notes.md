# Note tecniche — quadro_distretto (compose)

## Cosa è

Compose **mart-only** (`raw.enabled: false`): legge i clean/mart di 9 dataset
del repo via `support` e produce un quadro per distretto (snapshot 2025).

| Input | Uso |
|---|---|
| `civile_flussi` | sopravvenuti/definiti/pendenti civili |
| `penale_flussi` | idem penale (somma uffici) |
| `giustizia_civile_indicatori` | clearance e disposition time civili (Tribunali) |
| `giustizia_penale_indicatori` | clearance e disposition time penali |
| `durata_penale_classi` | quota procedimenti penali oltre 2 anni |
| `spese_giustizia` | spesa erario (esclusi Nazionale/Interdistrettuale) |
| `monitoraggio_pnrr_giustizia` | cohort PNRR 2026 (solo civile, Tribunale) |
| `sorveglianza_misure` | concessioni/revoche annuali |
| `sorveglianza_esecuzione` | stock misure alternative al 31/12 |

## Grano e chiavi

- Clean: 26 righe, una per **anno × distretto**.
  `primary_key = [anno, distretto]` — 26 chiavi distinte, 0 duplicati.
- `mart_quadro`: 26 righe, una per anno × distretto.
- `mart_nazionale`: 1 riga (anno, distretto = `Italia`), chiave `[anno]`.

## Qualità e limiti

- Snapshot 2025: il PNRR espone il 2026 solo come target, non come anno
  osservato.
- Indicatori e quota penale: solo Tribunali; le Corti d'Appello hanno grano
  proprio.
- Quota oltre 2 anni = classi “oltre 2 anni” + “oltre 3 anni”; le sezioni con
  classificazione a 4 mesi non sono confrontabili → la quota sottostima.
- PNRR: i target riguardano il **cohort dei vecchi arretrati**, non la
  pendenza totale (`pnrr_cohort_pct_residuo`, `pnrr_sotto_target_2026`).
- Spese: escluse le righe Nazionale/Interdistrettuale.
- Penale: la riga con `distretto` nullo di `penale_flussi` è la Corte Suprema
  di Cassazione (2025: 43.904 sopravvenuti, 40.815 definiti, 13.619 pendenti),
  esclusa dal quadro distrettuale. La somma dei 26 distretti è quindi inferiore
  al totale clean dell'anno di quella voce.
- Sorveglianza: `sorv_stock_alternative` filtra `natura_misura='alternativa'`;
  `sorv_revoca_pct` = revocate / concesse (flusso annuo, non stock).

## Output

| Mart | Grano | Righe |
|---|---|---:|
| `mart_quadro` | anno × distretto | 26 |
| `mart_nazionale` | anno | 1 |
