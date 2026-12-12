# Proves unitàries i d'endpoints per a la generació i exportació de subtítols SRT i VTT.

import json
import re
import unittest

from app.sortides.subtitols import (
    dividir_text_subtitols,
    generar_srt,
    generar_vtt,
    normalitzar_blocs_subtitols,
)


class ProvesSubtitols(unittest.TestCase):
    """Valida les restriccions de format SRT, WebVTT i límits de línies/caràcters."""

    def test_maxim_caracters_i_linies_per_bloc(self):
        text_llarg = (
            "Avui prepararem un pa de pagès tradicional amb massa mare natural, "
            "farina de força molta lentament i una fermentació molt llarga en fred "
            "per aconseguir una crosta cruixent i una molla ben alveolada."
        )
        blocs = dividir_text_subtitols(text_llarg)
        self.assertGreater(len(blocs), 1)
        for bloc in blocs:
            linies = bloc.split("\n")
            self.assertLessEqual(len(linies), 2)
            for linia in linies:
                self.assertLessEqual(len(linia), 37)

    def test_paraula_llarga_es_talla_a_37_caracters(self):
        paraula = "a" * 80
        blocs = dividir_text_subtitols(paraula)
        for bloc in blocs:
            linies = bloc.split("\n")
            self.assertLessEqual(len(linies), 2)
            for linia in linies:
                self.assertLessEqual(len(linia), 37)

    def test_temps_monotonics_en_subdivisio(self):
        segments = [
            {
                "id": 1,
                "inici": 1.0,
                "fi": 11.0,
                "text": (
                    "Aquest és un segment prou llarg perquè s'hagi de dividir en "
                    "múltiples blocs de dues línies amb un màxim de trenta-set caràcters."
                ),
            }
        ]
        blocs = normalitzar_blocs_subtitols(segments)
        self.assertGreater(len(blocs), 1)
        self.assertEqual(blocs[0]["inici"], 1.0)
        self.assertEqual(blocs[-1]["fi"], 11.0)
        for i, bloc in enumerate(blocs):
            self.assertLessEqual(bloc["inici"], bloc["fi"])
            if i > 0:
                self.assertGreaterEqual(bloc["inici"], blocs[i - 1]["fi"])

    def test_format_srt_i_vtt(self):
        resultat = {
            "idioma": "ca",
            "segments": [
                {"id": 1, "inici": 0.5, "fi": 3.25, "text": "Bon dia a tothom."},
                {"id": 2, "inici": 4.0, "fi": 7.125, "text": "Comencem el taller."},
            ],
        }

        srt = generar_srt(resultat)
        blocs_srt = srt.strip().split("\n\n")
        self.assertEqual(len(blocs_srt), 2)
        self.assertTrue(blocs_srt[0].startswith("1\n00:00:00,500 --> 00:00:03,250\n"))
        self.assertTrue(blocs_srt[1].startswith("2\n00:00:04,000 --> 00:00:07,125\n"))

        vtt = generar_vtt(resultat)
        self.assertTrue(vtt.startswith("WEBVTT\n\n"))
        self.assertIn("00:00:00.500 --> 00:00:03.250", vtt)
        self.assertIn("00:00:04.000 --> 00:00:07.125", vtt)
        self.assertIsNone(re.search(r"\d{2}:\d{2}:\d{2},\d{3}", vtt))


class ProvesEndpointsSubtitols(unittest.TestCase):
    """Valida els endpoints HTTP d'exportació SRT i VTT amb FastAPI TestClient."""

    def test_endpoints_exportacio_srt_i_vtt(self):
        from fastapi.testclient import TestClient
        from app.dades import Projecte, SessioLocal, inicialitzar_bd
        from app.main import app

        inicialitzar_bd()
        client = TestClient(app)

        # 404 per a projecte inexistent
        r_404 = client.get("/api/projectes/no-existeix/exportar/srt")
        self.assertEqual(r_404.status_code, 404)

        # Creem projecte en estat 'creat' -> 400 en exportar
        bd = SessioLocal()
        projecte = Projecte(titol="Pa de pagès català", mode="parla", estat="creat")
        bd.add(projecte)
        bd.commit()
        bd.refresh(projecte)
        projecte_id = projecte.id
        bd.close()

        try:
            r_400 = client.get(f"/api/projectes/{projecte_id}/exportar/vtt")
            self.assertEqual(r_400.status_code, 400)

            # Simulem transcripció completada
            bd = SessioLocal()
            p = bd.query(Projecte).filter(Projecte.id == projecte_id).first()
            p.estat = "llest"
            p.resultat_json = json.dumps(
                {
                    "idioma": "ca",
                    "segments": [
                        {
                            "id": 1,
                            "inici": 0.0,
                            "fi": 3.5,
                            "text": "Benvinguts a la demostració d'Estudi Obert.",
                        }
                    ],
                },
                ensure_ascii=False,
            )
            bd.commit()
            bd.close()

            r_srt = client.get(f"/api/projectes/{projecte_id}/exportar/srt")
            self.assertEqual(r_srt.status_code, 200)
            self.assertIn("application/x-subrip", r_srt.headers["content-type"])
            self.assertEqual(
                r_srt.headers["content-disposition"],
                'attachment; filename="pa_de_pages_catala.srt"',
            )
            self.assertIn("00:00:00,000 --> 00:00:03,500", r_srt.text)

            r_vtt = client.get(f"/api/projectes/{projecte_id}/exportar/vtt")
            self.assertEqual(r_vtt.status_code, 200)
            self.assertIn("text/vtt", r_vtt.headers["content-type"])
            self.assertEqual(
                r_vtt.headers["content-disposition"],
                'attachment; filename="pa_de_pages_catala.vtt"',
            )
            self.assertTrue(r_vtt.text.startswith("WEBVTT\n\n"))
        finally:
            bd = SessioLocal()
            p = bd.query(Projecte).filter(Projecte.id == projecte_id).first()
            if p is not None:
                bd.delete(p)
                bd.commit()
            bd.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
