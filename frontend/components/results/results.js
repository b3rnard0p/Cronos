import { $, renderLoader, renderError, formatDate, formatTime, getFlagIcon, getShortName } from "../../shared/js/utils.js";
import { fetchJogos } from "../../shared/js/api.js";
import { state } from "../../shared/js/state.js";

// Removed getShieldIcon

function renderResultCard(match) {
  const isHomeWinner = match.home_score > match.away_score;
  const isAwayWinner = match.away_score > match.home_score;
  
  return `
    <div class="match-card">
      <div class="match-meta">
        <span>${formatDate(match.datetime)} - ${formatTime(match.datetime)}</span>
        <span>${match.fase}</span>
      </div>
        <div class="match-teams">
          <div class="team-block home">
            <div class="team-logo">${getFlagIcon(match.home)}</div>
            <span class="team-name ${isHomeWinner ? 'winner' : ''}">${getShortName(match.home)}</span>
            <span class="team-score ${isHomeWinner ? 'winner' : ''}">${match.home_score !== null ? match.home_score : '-'}</span>
          </div>
          <div class="match-vs">x</div>
          <div class="team-block away">
            <span class="team-score ${isAwayWinner ? 'winner' : ''}">${match.away_score !== null ? match.away_score : '-'}</span>
            <div class="team-logo">${getFlagIcon(match.away)}</div>
            <span class="team-name ${isAwayWinner ? 'winner' : ''}">${getShortName(match.away)}</span>
          </div>
        </div>
    </div>
  `;
}

function renderResults() {
  const container = $("#results-content");
  if (!container) return;

  // Filter ONLY FINISHED MATCHES for this tab
  let filtered = state.jogos.filter(m => m.finished);
  
  if (state.resultsFilter !== 'Todos') {
    filtered = filtered.filter(m => m.fase === state.resultsFilter);
  }

  if (filtered.length === 0) {
    container.innerHTML = `<div class="empty-state">Nenhum resultado encontrado.</div>`;
    return;
  }

  let html = `<div class="copa-groups-grid">`;
  filtered.forEach(m => {
    html += renderResultCard(m);
  });
  html += `</div>`;
  
  container.innerHTML = html;
}

export async function loadResults() {
  if (state.jogos.length > 0) {
    renderResults();
    return;
  }
  
  const container = $("#results-content");
  renderLoader(container);
  try {
    const res = await fetchJogos();
    state.jogos = res.jogos;
    state.grupos = res.grupos;
    renderResults();
  } catch (e) {
    renderError(container, "Erro ao carregar resultados.");
  }
}

export function initResults() {
  renderResults();
  
  const filterBtn = $("#results-filter-btn");
  const optionsDiv = $("#results-filter-options");
  if (filterBtn) {
    filterBtn.addEventListener("click", () => {
      optionsDiv.classList.toggle("expanded");
    });
  }

  const opts = document.querySelectorAll("#results-filter-options .filter-opt");
  opts.forEach(btn => {
    btn.addEventListener("click", (e) => {
      opts.forEach(b => b.classList.remove("active"));
      e.target.classList.add("active");
      state.resultsFilter = e.target.dataset.val;
      renderResults();
    });
  });
}

document.addEventListener("DOMContentLoaded", initResults);
