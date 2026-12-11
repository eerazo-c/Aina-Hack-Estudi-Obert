"""Configura les rutes i la mida temporal compartides pel pipeline LSC."""
from pathlib import Path

RUTA_PAQUET = Path(__file__).resolve().parent
RUTA_DADES = RUTA_PAQUET / "data"
RUTA_CRUES = RUTA_DADES / "raw"
RUTA_PROCESSADES = RUTA_DADES / "processed"
RUTA_VOCABULARI = RUTA_DADES / "vocabulari.json"
RUTA_MODELS = RUTA_PAQUET / "models"
CODI_LLENGUA = "LSC"
NOM_LLENGUA = "Llengua de Signes Catalana"
MARC_TEMPORAL = 32
PUNTS_MA = 21
CARACTERISTIQUES_MA = PUNTS_MA * 3 + 4
LLINDAR_CONFIANCA = 0.55
