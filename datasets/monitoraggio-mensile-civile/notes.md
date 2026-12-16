# Note tecniche — monitoraggio-mensile-civile

## Raw
- File XLSX unico multi-anno (2019–2026), ~1,5 MB
- 2 fogli: `Leggimi` (metadati) e `DATA` (148.127 righe × 12 colonne)
- Colonne: Fonte, Tipo ufficio, Anno, Mese, AnnoMese, Distretto, Sede, Materia, Iscritti, Definiti, Area, Dati

## Clean
- 148.127 righe raw → 148.127 righe clean (nessuna filtrata)
- `anno` INTEGER, `mese` INTEGER (1–12), `flag_dato` con valori `Consolidati` (129.979) e `Provvisori` (18.148)
- Copertura 2019–2026; il 2026 si ferma a ottobre (18.148 righe)

## Mart
- `monitoraggio_mensile_civile`: 2.444 righe (anno × mese × area × distretto), clearance rate mensile

## Da fare
- [x] Run completo 2019–2026 — 148.127 righe OK
- [ ] Notebook esplorativo con decomposizione stagionale
- [ ] Verificare distribuzione flag consolidati/provvisori nel tempo
