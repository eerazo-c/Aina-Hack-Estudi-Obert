// client de l'API. totes les crides al backend passen per ací.
// No crisquis el backend directament des dels components; fes servir aquests funcionas.

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

/**
 * Crida un endpoint i retorna la resposta JSON.
 * Lanza un error amb missatge en català si falla.
 */
async function cridar(metode, ruta, cos) {
  const opcions = {
    method: metode,
    headers: { "Content-Type": "application/json" },
  };
  if (cos) {
    opcions.body = JSON.stringify(cos);
  }
  const resposta = await fetch(`${API_URL}${ruta}`, opcions);
  if (!resposta.ok) {
    const error = await resposta.json().catch(() => ({}));
    const missatge = error.detail || error.error || `Error ${resposta.status}`;
    throw new Error(missatge);
  }
  return resposta.status === 204 ? null : resposta.json();
}

async function cridarFitxer(ruta, dades) {
  const resposta = await fetch(`${API_URL}${ruta}`, {
    method: 'POST',
    body: dades,
  });
  if (!resposta.ok) {
    const error = await resposta.json().catch(() => ({}));
    throw new Error(error.detail || error.error || `Error ${resposta.status}`);
  }
  return resposta.json();
}

// ── Projectes ────────────────────────────────────────────────────────────────

export async function crearProjecte(mode, titol) {
  return cridar("POST", "/api/projectes", { mode, titol });
}

export async function obtenirProjecte(id) {
  return cridar("GET", `/api/projectes/${id}`);
}

export async function llistarProjectes() {
  return cridar("GET", "/api/projectes");
}

// ── Fitxer / Procesament ─────────────────────────────────────────────────────

export async function pujaFitxer(idProjecte, fitxer) {
  const dades = new FormData();
  dades.append('fitxer', fitxer, fitxer.name || 'gravacio.webm');
  return cridarFitxer(`/api/projectes/${idProjecte}/fitxer`, dades);
}

export async function obtenirEstat(idProjecte) {
  return cridar("GET", `/api/projectes/${idProjecte}/estat`);
}

// ── Segments ─────────────────────────────────────────────────────────────────

export async function obtenirSegments(idProjecte) {
  return cridar("GET", `/api/projectes/${idProjecte}/segments`);
}

export async function editarSegment(idProjecte, idSegment, dades) {
  return cridar("PATCH", `/api/projectes/${idProjecte}/segments/${idSegment}`, dades);
}

export function obtenirUrlExportacio(idProjecte, format = 'srt') {
  return `${API_URL}/api/projectes/${idProjecte}/exportar/${format}`;
}

export function obtenirUrlAudio(idProjecte) {
  return `${API_URL}/api/projectes/${idProjecte}/audio`;
}

export function obtenirUrlSubtitols(idProjecte, format = 'srt') {
  return obtenirUrlExportacio(idProjecte, format);
}

// ── Signes ───────────────────────────────────────────────────────────────────

export async function editarSigne(idProjecte, idSigne, triat) {
  return cridar("PATCH", `/api/projectes/${idProjecte}/signes/${idSigne}`, { triat });
}

// ── Publicar ─────────────────────────────────────────────────────────────────

export async function publicarProjecte(idProjecte, sortides, variant, veu) {
  return cridar("POST", `/api/projectes/${idProjecte}/publica`, {
    sortides,
    variant: variant || null,
    veu: veu || null,
  });
}

// ── Informe ──────────────────────────────────────────────────────────────────

export async function obtenirInforme(idProjecte) {
  return cridar("GET", `/api/projectes/${idProjecte}/informe`);
}

export async function arreglaIndicador(idProjecte, indicador) {
  return cridar("POST", `/api/projectes/${idProjecte}/informe/${indicador}/arregla`);
}
