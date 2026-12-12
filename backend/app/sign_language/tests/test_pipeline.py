"""Proves d'integració del vocabulari, el processament i la interfície FastAPI."""
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import cv2
import mediapipe as mp
import numpy as np
from fastapi.testclient import TestClient

from app.main import app
from app.sign_language.configuracio import RUTA_CRUES, RUTA_MODELS, RUTA_VOCABULARI
from app.sign_language.entrenament import avalua_dades, compta_mostres, entrena
from app.sign_language.lsc_reconeixement.lsc.album import Album
from app.sign_language.lsc_reconeixement.lsc.classificador import Classificador
from app.sign_language.lsc_reconeixement.lsc.punts import analitzar_fotograma, extreure_punts
from app.sign_language.prediccio import ReconeixedorLSC, adapta_resultat
from app.sign_language.processament import carrega_vocabulari, processa_carpeta, prepara_carpetes


class ProvesPipeline(unittest.TestCase):
    def test_vocabulari_i_carpetes_coincideixen(self):
        vocabulari = carrega_vocabulari()
        carpetes = {ruta.name for ruta in RUTA_CRUES.iterdir() if ruta.is_dir()}
        self.assertGreaterEqual(len(vocabulari), 20)  # la mida acordada pot créixer
        self.assertTrue(all(identificador.startswith("LSC_") for identificador in vocabulari))
        self.assertEqual(set(vocabulari), carpetes)
        self.assertEqual(vocabulari["LSC_DRETA"], "Dreta")
        self.assertEqual(vocabulari["LSC_HOLA"], "Hola")

    def test_mediapipe_s_importa_i_inicialitza_a_docker(self):
        detector = mp.solutions.hands.Hands(static_image_mode=True, max_num_hands=2)
        detector.close()

    def test_opencv_extreu_fotogrames_i_accepta_cap_ma_detectada(self):
        class DetectorSenseMans:
            def detect_for_video(self, _imatge, _moment):
                return SimpleNamespace(hand_landmarks=[], handedness=[])

        class DetectorSenseCos:
            def detect_for_video(self, _imatge, _moment):
                return SimpleNamespace(pose_landmarks=[])

        with tempfile.TemporaryDirectory() as directori:
            ruta = Path(directori) / "mostra.avi"
            escriptor = cv2.VideoWriter(str(ruta), cv2.VideoWriter_fourcc(*"MJPG"), 5, (32, 32))
            escriptor.write(np.zeros((32, 32, 3), dtype=np.uint8))
            escriptor.release()
            punts, visibles = extreure_punts(ruta, (DetectorSenseMans(), DetectorSenseCos()))
        self.assertEqual(punts.shape, (1, 150))
        self.assertFalse(visibles.any())

    def test_mediapipe_landmarks_es_converteixen_a_150_caracteristiques(self):
        punts_cos = [SimpleNamespace(x=0.5, y=0.5, z=0.0) for _ in range(33)]
        punts_cos[11] = SimpleNamespace(x=0.25, y=0.5, z=0.0)
        punts_cos[12] = SimpleNamespace(x=0.75, y=0.5, z=0.0)
        landmarks = [SimpleNamespace(x=0.5 + i * 0.001, y=0.5 + i * 0.001, z=0.0) for i in range(21)]
        mans = SimpleNamespace(hand_landmarks=[landmarks], handedness=[[SimpleNamespace(category_name="Right")]])
        cos = SimpleNamespace(pose_landmarks=[punts_cos])

        class DetectorMans:
            def detect_for_video(self, _imatge, _moment):
                return mans

        class DetectorCos:
            def detect_for_video(self, _imatge, _moment):
                return cos

        resultat = analitzar_fotograma(np.zeros((64, 64, 3), dtype=np.uint8), 0, DetectorMans(), DetectorCos())
        self.assertEqual(resultat.fila.shape, (150,))
        self.assertTrue(resultat.hi_ha_mans)
        self.assertTrue(resultat.fila[:63].any())
        self.assertTrue(resultat.fila[126:].any())

    def test_recorrer_vocabulari_compta_categories_buides_sense_inventar_dades(self):
        vocabulari = {"LSC_HOLA": "Hola", "LSC_NO": "No"}
        with tempfile.TemporaryDirectory() as directori:
            arrel = Path(directori)
            ruta_vocabulari = arrel / "vocabulari.json"
            ruta_vocabulari.write_text(json.dumps(vocabulari), encoding="utf-8")
            carpetes = prepara_carpetes(arrel / "raw", vocabulari)
            resultat = compta_mostres(arrel / "processed", vocabulari)
            with self.assertRaisesRegex(ValueError, "No hi ha vídeos"):
                processa_carpeta(arrel / "raw", arrel / "processed", ruta_vocabulari)
            informe = json.loads((arrel / "processed" / "informe.json").read_text(encoding="utf-8"))
        self.assertEqual(set(carpetes), set(vocabulari))
        self.assertEqual(resultat, {"LSC_HOLA": 0, "LSC_NO": 0})
        self.assertEqual(informe["gravacions_processades"], 0)

    def test_entrenar_sense_punts_no_crea_cap_model(self):
        with tempfile.TemporaryDirectory() as directori:
            arrel = Path(directori)
            ruta_vocabulari = arrel / "vocabulari.json"
            ruta_vocabulari.write_text(json.dumps({"LSC_HOLA": "Hola"}), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Falten vídeos processats"):
                entrena(arrel / "processed", arrel / "models", ruta_vocabulari)
            self.assertFalse((arrel / "models" / "model_lsc.npz").exists())

    def test_avaluacio_demana_persones_reals_diferents(self):
        album = Album(np.zeros((2, 32, 150), dtype=np.float32), np.array(["LSC_HOLA", "LSC_NO"]), np.array(["P01", "P01"]))
        resultat = avalua_dades(album)
        self.assertEqual(resultat["estat"], "dades_insuficients")
        self.assertNotIn("precisio_top1", resultat)

    def test_carrega_el_model_i_adapta_la_resposta(self):
        with tempfile.TemporaryDirectory() as directori:
            ruta = Path(directori)
            ejemplos = np.zeros((2, 32, 150), dtype=np.float32)
            ejemplos[:, :, 0] = 0.1
            ejemplos[1, :, 3] = 0.2
            Classificador(ejemplos, np.array(["LSC_HOLA", "LSC_NO"])).desar(ruta / "model_lsc.npz")
            (ruta / "vocabulari.json").write_text('{"LSC_HOLA": "Hola", "LSC_NO": "No"}', encoding="utf-8")
            reconeixedor = ReconeixedorLSC(ruta)
        resultat = adapta_resultat({"durada": 2.0, "mans_visibles": 1.0, "signes": [{
            "glosa": "LSC_HOLA", "inici": 0.1, "fi": 1.2, "confianca": 0.9,
            "revisar": False, "alternatives": [],
        }]}, reconeixedor.vocabulari)
        self.assertEqual(resultat["estat"], "reconegut")
        self.assertEqual(resultat["segments"][0]["text"], "Hola")
        self.assertEqual(resultat["segments"][0]["signes"][0]["glosa"], "LSC_HOLA")

    def test_adaptador_marca_signes_no_reconeguts(self):
        resultat = adapta_resultat({"durada": 1.0, "mans_visibles": 0.5, "signes": [{
            "glosa": "?", "inici": 0.0, "fi": 0.8, "confianca": 0.0,
            "revisar": True, "motiu": "no reconegut", "alternatives": [],
        }]}, {"LSC_HOLA": "Hola"})
        self.assertEqual(resultat["estat"], "revisar")
        self.assertEqual(resultat["segments"][0]["estat"], "no_reconegut")
        self.assertEqual(resultat["segments"][0]["dubte"], "confianca_baixa")

    def test_api_estat_retorna_el_vocabulari_i_cap_model(self):
        # Es força una carpeta de models buida: la prova no ha de dependre de si
        # en aquest ordinador hi ha un model entrenat.
        with tempfile.TemporaryDirectory() as directori, patch(
            "app.sign_language.rutes.RUTA_MODELS", Path(directori)
        ):
            resposta = TestClient(app).get("/api/signa/estat")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json()["codi_llengua"], "LSC")
        self.assertEqual(
            len(resposta.json()["gravacions_per_signe"]), len(carrega_vocabulari())
        )
        self.assertFalse(resposta.json()["model_disponible"])

    def test_api_consulta_vocabulari_catala(self):
        resposta = TestClient(app).get("/api/signa/vocabulari")
        self.assertEqual(resposta.status_code, 200)
        dades = resposta.json()
        self.assertEqual(dades["codi_llengua"], "LSC")
        self.assertEqual(dades["nom_llengua"], "Llengua de Signes Catalana")
        self.assertEqual(len(dades["signes"]), len(carrega_vocabulari()))
        self.assertIn({"id": "LSC_ADEU", "text": "Adéu"}, dades["signes"])

    def test_api_rebutja_format_no_valid(self):
        resposta = TestClient(app).post("/api/signa/prediccions", files={"fitxer": ("mostra.txt", b"no es video", "text/plain")})
        self.assertEqual(resposta.status_code, 400)

    def test_api_sense_model_retorna_no_disponible(self):
        with patch("app.sign_language.rutes.ReconeixedorLSC",
                   side_effect=FileNotFoundError("El model LSC encara no està entrenat.")):
            resposta = TestClient(app).post("/api/signa/prediccions",
                                            files={"fitxer": ("mostra.mp4", b"video", "video/mp4")})
        self.assertEqual(resposta.status_code, 503)


if __name__ == "__main__":
    unittest.main()
