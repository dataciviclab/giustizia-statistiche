-- clean.sql: Durata procedimenti civili — SICID (ordinario) + SIECIC (esecuzioni).
-- Fonte nativa: 2 xlsx in RAW, uniti da clean.read mode=all. `registro` arriva
-- da inject_column; il foglio è "data" (SICID) / "Data" (SIECIC).
-- NOTA: i 3 livelli di aggregazione (Circondariale/Distrettuale/Nazionale)
-- sono ROLLUP della stessa realtà: nei marts usare solo Circondariale
-- per evitare doppi conteggi nei SUM; le medie sono pesate da definiti.

SELECT
    registro,
    normalize_string("Ripartizione") AS ripartizione,
    normalize_string("Distretto") AS distretto,
    -- SIECIC non ha "Tipo ufficio": è sempre un Tribunale
    COALESCE(normalize_string("Tipo ufficio"), 'Tribunale') AS tipo_ufficio,
    -- SIECIC chiama la sede "Tribunale"
    COALESCE(normalize_string("Sede"), normalize_string("Tribunale")) AS sede,
    normalize_string("Livello di aggregazione") AS livello_aggregazione,
    normalize_string("Materia") AS materia,
    cast_int("Anno") AS anno,
    cast_bigint("Definiti") AS definiti,
    -- SICID: "Durata media in giorni"; SIECIC: "Durata media (giorni)"
    COALESCE(
        cast_double("Durata media in giorni"),
        cast_double("Durata media (giorni)")
    ) AS durata_media_gg
FROM raw_input
WHERE cast_int("Anno") IS NOT NULL
  AND COALESCE(normalize_string("Sede"), normalize_string("Tribunale"), '') <> ''
