# La Tierra es plana (pero no)

Voz del vídeo ya montada: dos narradores intercalados, 92,5 s, en bucle.

- `audio/`: los dos audios originales y sus palabras con tiempos.
- `public/voz.wav`: la conversación montada, solo voz.
- `src/tiempos.json`: inicio y fin de cada diálogo y de cada palabra, para escenas y subtítulos.
- `python3 tools/repartir.py`: rehace el montaje; las pausas se cambian en `PAUSA`.
