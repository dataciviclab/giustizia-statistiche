-- Compose quadro-distretto: 7 dataset MG a livello distretto (snapshot 2025).
--
-- support.civile_flussi = civile_flussi mart_summary (livello distretto) — la spina dorsale.
-- support penale_flussi via .clean (si aggrega qui); gli altri via .mart.<tabella>.
--
-- NOTE DI GRAIN:
-- - Indicatori: solo Tribunale (le Corti d'Appello hanno grano proprio).
-- - Spese: escluse le righe Nazionale/Interdistrettuale (voci reali ma non
--   distretti). Euro/procedimento = spesa distretto ÷ definiti civili.
-- - Durata classi: quota = somma delle classi 'oltre 2 anni' + 'oltre 3 anni'.
--   Le sezioni con classificazione a 4 mesi ('oltre 1anno') NON sono
--   confrontabili e non sono conteggiate → quota sottostima il lungo.
-- - PNRR: solo Civile, Tribunale, Intero anno, anno 2025.
--   I target PNRR riguardano il COHORT dei vecchi arretrati (pendenti al
--   31/12/2022 iscritti 2017-2022): baseline_* = dimensione iniziale del
--   cohort, pendenti_obiettivo_2026 = quanti di quel cohort sono ancora
--   pendenti. Obiettivo = residuo ≤ 10% della baseline (-90% entro 06/2026).
--   NON è il target sulla pendenza totale — confrontare solo cohort vs baseline.

WITH civ AS (
    SELECT
        anno,
        distretto,
        sopravvenuti_totali AS civ_sopravvenuti,
        definiti_totali AS civ_definiti,
        pendenti_finali_totali AS civ_pendenti
    FROM read_parquet('{support.civile_flussi.mart.mart_summary}')
    WHERE livello_aggregazione = 'distretto'
      AND anno = 2025  -- snapshot: la spina definisce le righe del quadro
),
pen AS (
    SELECT
        anno,
        distretto,
        SUM(sopravvenuti) AS pen_sopravvenuti,
        SUM(definiti_totale) AS pen_definiti,
        SUM(pendenti_finali) AS pen_pendenti
    FROM read_parquet('{support.penale_flussi.clean}')
    GROUP BY anno, distretto
),
civ_ind AS (
    SELECT
        anno,
        distretto,
        clearance_rate_medio AS civ_clearance,
        disposition_time_medio AS civ_disposition_gg
    FROM read_parquet('{support.giustizia_civile_indicatori.mart.giustizia_civile_indicatori}')
    WHERE tipo_ufficio = 'Tribunale'
),
pen_ind AS (
    SELECT
        anno,
        distretto,
        clearance_rate_medio AS pen_clearance,
        disposition_time_medio AS pen_disposition_gg
    FROM read_parquet('{support.giustizia_penale_indicatori.mart.giustizia_penale_indicatori}')
    WHERE tipo_ufficio = 'Tribunale'
),
durata AS (
    SELECT
        anno,
        distretto,
        SUM(quota_pct) AS quota_penale_oltre_2anni
    FROM read_parquet('{support.durata_penale_classi.mart.mart_classi_sintesi}')
    WHERE ufficio = 'Tribunale'
      AND classe_tempo IN ('oltre 2 anni', 'oltre 3 anni')
    GROUP BY anno, distretto
),
spesa AS (
    SELECT
        anno,
        distretto,
        SUM(importo_totale) AS spesa_totale
    FROM read_parquet('{support.spese_giustizia.mart.spese_giustizia}')
    WHERE distretto NOT IN ('Nazionale', 'Interdistrettuale')
    GROUP BY anno, distretto
),
pnrr AS (
    SELECT
        anno,
        distretto,
        SUM(pendenti_fine_periodo) AS pnrr_pendenti,
        SUM(pendenti_obiettivo_2026) AS pnrr_cohort_2026,
        SUM(baseline_obiettivo_2026) AS pnrr_cohort_baseline_2026
    FROM read_parquet('{support.monitoraggio_pnrr_giustizia.mart.monitoraggio_pnrr_giustizia}')
    WHERE materia = 'Civile'
      AND tipo_ufficio = 'Tribunale'
      AND periodo = 'Intero anno'
      AND anno = 2025
    GROUP BY anno, distretto
),
-- Sorveglianza: flusso (concessioni/revoche) e stock (misure alternative al 31/12).
-- Il mart sorveglianza_misure contiene solo periodo_tipo='anno' (niente doppio conteggio semestri).
-- Lo stock è filtrato su natura_misura='alternativa': senza filtro include sostitutive e cautelari.
sorv AS (
    SELECT
        anno,
        distretto,
        SUM(CASE WHEN misura = 'Concesse' THEN provvedimenti ELSE 0 END) AS sorv_concesse,
        SUM(CASE WHEN misura = 'Revocate' THEN provvedimenti ELSE 0 END) AS sorv_revocate
    FROM read_parquet('{support.sorveglianza_misure.mart.sorveglianza_misure}')
    GROUP BY anno, distretto
),
sorv_stock AS (
    SELECT
        anno,
        distretto,
        SUM(provvedimenti) FILTER (WHERE natura_misura = 'alternativa') AS sorv_stock_alternative
    FROM read_parquet('{support.sorveglianza_esecuzione.mart.sorveglianza_esecuzione}')
    WHERE tipologia = 'stock'
    GROUP BY anno, distretto
)
SELECT
    c.anno,
    c.distretto,
    c.civ_sopravvenuti,
    c.civ_definiti,
    c.civ_pendenti,
    p.pen_sopravvenuti,
    p.pen_definiti,
    p.pen_pendenti,
    ci.civ_clearance,
    ci.civ_disposition_gg,
    pi.pen_clearance,
    pi.pen_disposition_gg,
    d.quota_penale_oltre_2anni,
    s.spesa_totale,
    pn.pnrr_pendenti,
    pn.pnrr_cohort_2026,
    pn.pnrr_cohort_baseline_2026,
    so.sorv_concesse,
    so.sorv_revocate,
    ROUND(100.0 * so.sorv_revocate / NULLIF(so.sorv_concesse, 0), 1) AS sorv_revoca_pct,
    st.sorv_stock_alternative
FROM civ c
LEFT JOIN pen p ON c.anno = p.anno AND c.distretto = p.distretto
LEFT JOIN civ_ind ci ON c.anno = ci.anno AND c.distretto = ci.distretto
LEFT JOIN pen_ind pi ON c.anno = pi.anno AND c.distretto = pi.distretto
LEFT JOIN durata d ON c.anno = d.anno AND c.distretto = d.distretto
LEFT JOIN spesa s ON c.anno = s.anno AND c.distretto = s.distretto
LEFT JOIN pnrr pn ON c.anno = pn.anno AND c.distretto = pn.distretto
LEFT JOIN sorv so ON c.anno = so.anno AND c.distretto = so.distretto
LEFT JOIN sorv_stock st ON c.anno = st.anno AND c.distretto = st.distretto
ORDER BY c.distretto
