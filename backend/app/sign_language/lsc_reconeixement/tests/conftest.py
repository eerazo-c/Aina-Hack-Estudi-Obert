"""Peces compartides per totes les proves."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))  # per poder importar sintetics
from sintetics import GLOSSES, signe_sintetic


@pytest.fixture
def carpeta_album(tmp_path):
    """5 glosses x 3 persones x 4 repeticions desades com ho fa eines/extreure.py."""
    rng = np.random.default_rng(7)
    for glosa in GLOSSES:
        (tmp_path / glosa).mkdir()
        for persona in range(3):
            for repeticio in range(4):
                fotogrames = int(rng.integers(25, 45))
                np.save(tmp_path / glosa / f"p{persona}_{repeticio:02d}.npy",
                        signe_sintetic(glosa, fotogrames, persona, repeticio))
    return tmp_path
