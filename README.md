# WorkSpace_Hachaton

Estudi Obert — AINA Hack 2026.

- Guía del flujo de Signa (F02), de grabar los vídeos a publicar: [`docs/flux-signa.md`](docs/flux-signa.md)
- Publicació: sortides, Pàgina Oberta i QR: [`docs/publicacio.md`](docs/publicacio.md)
- Escriu (F03) i llenguatge clar: [`docs/escriu.md`](docs/escriu.md)
- Reglas del equipo y arquitectura: [`agents.md`](agents.md)

## Entorn d'edició (VS Code)

El backend s'executa a Docker, però Pylance necessita un intèrpret local amb les
dependències per resoldre els imports. Es crea un cop:

```bash
python3.11 -m venv backend/.venv
backend/.venv/bin/pip install -r backend/requirements.txt
```

`.vscode/settings.json` ja apunta a aquest intèrpret i a les carpetes de `lsc`, i
exclou `.venv` de la cerca. Després de crear-lo, recarrega la finestra
(«Developer: Reload Window») perquè Pylance el faci servir.
