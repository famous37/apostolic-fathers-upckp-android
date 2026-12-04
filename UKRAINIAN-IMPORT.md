# Offline corpus

The user-supplied archive is the reference. Run `python3 tools/import_ukrainian.py --archive Apologety_UA_TXT.zip` (requires beautifulsoup4), or use the prepared data.js. CI can reconstruct the exact reference from its original source URLs using `--reproduce`. All 17 source SHA-256 values and the final data.js hash are validated. Navigation, repeated headings, translator lines and separate editorial prefaces/footnotes are excluded from primary reading; two supplementary pieces are grouped separately. Attribution appears in About. No translation generated.
