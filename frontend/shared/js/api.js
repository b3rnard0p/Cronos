export async function fetchJSON(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`Erro na API: ${res.status}`);
  return res.json();
}

export async function fetchJogos() {
  const data = await fetchJSON('/api/copa2026/jogos');
  return data;
}

export async function fetchTabela() {
  const data = await fetchJSON('/api/copa2026/tabela');
  return data;
}

export async function fetchAnalise(jogoId) {
  const data = await fetchJSON(`/api/copa2026/analise/${jogoId}`);
  return data;
}
