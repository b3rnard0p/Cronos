import { $, renderLoader, renderError } from "../../shared/js/utils.js";
import { fetchTabela } from "../../shared/js/api.js";
import { state } from "../../shared/js/state.js";

function renderStandings() {
  const container = $("#standings-content");
  if (!container) return;
  
  if (!state.tabela || state.tabela.length === 0) {
    container.innerHTML = `<div class="empty-state">Tabela não disponível.</div>`;
    return;
  }

  let html = `<div class="copa-groups-grid">`;
  
  state.tabela.forEach(g => {
    html += `
      <div class="group-block">
        <div class="group-block-header">
          <h4>${g.grupo}</h4>
        </div>
        <div class="table-wrap">
          <table class="data-table">
            <thead>
              <tr>
                <th>Seleção</th>
                <th>Pts</th>
                <th>J</th>
                <th>V</th>
                <th>E</th>
                <th>D</th>
                <th>SG</th>
              </tr>
            </thead>
            <tbody>
    `;
    
    // Sort by pts desc, then gd desc, then gf desc
    const teams = [...g.equipes].sort((a,b) => {
      if (b.pts !== a.pts) return b.pts - a.pts;
      if (b.gd !== a.gd) return b.gd - a.gd;
      return b.gf - a.gf;
    });
    
    teams.forEach(t => {
      html += `
        <tr>
          <td style="font-weight: 500;">${t.team}</td>
          <td style="font-weight: 700; color: var(--accent);">${t.pts}</td>
          <td>${t.mp}</td>
          <td>${t.w}</td>
          <td>${t.d}</td>
          <td>${t.l}</td>
          <td>${t.gd}</td>
        </tr>
      `;
    });
    
    html += `</tbody></table></div></div>`;
  });
  
  html += `</div>`;
  container.innerHTML = html;
}

export async function loadStandings() {
  if (state.tabela && state.tabela.length > 0) {
    renderStandings();
    return;
  }
  
  const container = $("#standings-content");
  renderLoader(container);
  
  try {
    const res = await fetchTabela();
    state.tabela = res.tabela;
    renderStandings();
  } catch (e) {
    renderError(container, "Erro ao carregar a tabela.");
  }
}
