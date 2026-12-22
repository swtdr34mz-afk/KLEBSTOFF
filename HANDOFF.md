# HANDOFF - KLEBSTOFF (and the FX series)

Stand 22.12.2026: nur der GUI-Entwurf aller 20 FX-Plugins (`design/fx-series/`), noch kein Plugin-Code.
Optik freigegeben: minimale Fassung (`design/fx-series/minimal/`), je 4-5 Regler, PRO-Knopf blendet die uebrigen Regler ein (Beispiel klebstoff_pro.jpg). Naechster Schritt: Build- und Auto-Merge-Ablaeufe auf `main`, dann KLEBSTOFF bauen, danach FETTNAPF.
Vorher in D4WN pruefen, was vom Glue-Kompressor und der Pult-Faerbung wiederverwendbar ist (Branch spec/channel-assistant).
Layout: ein Raster fuer alle 20 (`design/fx-series/minimal/grid.py`): Raender, Fenster, Regler, Kopfzeile, Logo. Beim Bauen diese Werte nehmen, nichts per Auge schieben.
