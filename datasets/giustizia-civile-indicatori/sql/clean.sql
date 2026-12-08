-- clean.sql: Giustizia civile — clearance rate e disposition time.
-- 3 sheet unificati dallo script unite_sheets_civili.py:
--   Tribunali e Corti d'Appello (2014-2025, con Fonte SICID|SIECIC),
--   Giudici di Pace (2023-2025), Tribunali per i Minorenni (2023-2025, senza Distretto).
-- Righe senza clearance_rate scartate (stesso filtro del penale).

SELECT
    cast_int("Anno") AS anno,
    normalize_string("Fonte") AS fonte,
    -- I fogli Giudici di Pace e Minorenni non hanno "Tipo ufficio": il nome
    -- del foglio è il valore che lo script aggiungeva a mano. Per i Minorenni
    -- si preserva il valore storico "Tribunale per i Minorenni" (singolare),
    -- non il nome del foglio "Tribunali per i Minorenni".
    COALESCE(
        normalize_string("Tipo ufficio"),
        CASE normalize_string(__sheet_name)
            WHEN 'Tribunali per i Minorenni' THEN 'Tribunale per i Minorenni'
            ELSE normalize_string(__sheet_name)
        END
    ) AS tipo_ufficio,
    normalize_string("Distretto") AS distretto,
    CASE WHEN normalize_string("Sede") = 'Bolzano/Bozen' THEN 'Bolzano'
         ELSE normalize_string("Sede") END AS sede,
    normalize_string("Macromateria") AS macromateria,
    normalize_string("Materia") AS materia,
    -- "Tribunali e Corti d'Appello" e "Giudici di Pace" hanno il doppio spazio
    -- nell'header ("Clearance  rate"): lo script lo normalizzava, qui si uniscono
    -- le due colonne.
    COALESCE(cast_double("Clearance rate"), cast_double("Clearance  rate")) AS clearance_rate,
    cast_double("Disposition time") AS disposition_time_gg
FROM raw_input
WHERE cast_int("Anno") IS NOT NULL
  AND COALESCE(cast_double("Clearance rate"), cast_double("Clearance  rate")) IS NOT NULL
