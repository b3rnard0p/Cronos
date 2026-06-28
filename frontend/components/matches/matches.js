import { $, renderLoader, renderError, formatDate, formatTime, getFlagIcon, getShortName } from "../../shared/js/utils.js";
import { fetchJogos } from "../../shared/js/api.js";
import { state } from "../../shared/js/state.js";

// Removed getShieldIcon

function renderMatchCard(match) {
  const isAvailable = match.disponivel;
  const isFinished = match.finished;
  
  let onclick = "";
  if (isAvailable && !isFinished) {
    onclick = `onclick="window.openMatchModal('${match.id}')"`;
  }
  
  let classes = "match-card";
  if (!isAvailable || isFinished) classes += " disabled";

  let liveBadge = "";
  let vsContent = "x";
  if (!isFinished && match.score_display) {
    liveBadge = `<span style="color: #ef4444; font-weight: bold; font-size: 0.8rem; margin-left: 0.5rem; padding: 2px 6px; border-radius: 4px; background: rgba(239, 68, 68, 0.1);">• Ao vivo ${match.time_elapsed !== 'notstarted' ? match.time_elapsed : ''}</span>`;
    vsContent = `<div style="font-size: 1.5rem; font-weight: bold; color: var(--accent);">${match.score_display}</div>`;
  }

  return `
    <div class="${classes}" ${onclick}>
      <div class="match-meta">
        <span style="display: flex; align-items: center;">${formatDate(match.datetime)} - ${formatTime(match.datetime)}${liveBadge}</span>
        <span>${match.fase}</span>
      </div>
        <div class="match-teams">
          <div class="team-block home">
            <div class="team-logo">${getFlagIcon(match.home)}</div>
            <span class="team-name">${getShortName(match.home)}</span>
          </div>
          <div class="match-vs">${vsContent}</div>
          <div class="team-block away">
            <div class="team-logo">${getFlagIcon(match.away)}</div>
            <span class="team-name">${getShortName(match.away)}</span>
          </div>
        </div>
    </div>
  `;
}

function renderMatches() {
  const container = $("#matches-content");
  if (!container) return;

  // Filter ONLY UNFINISHED MATCHES for this tab
  let filtered = state.jogos.filter(m => !m.finished);
  
  if (state.matchesFilter !== 'Todos') {
    filtered = filtered.filter(m => m.fase === state.matchesFilter);
  }

  if (filtered.length === 0) {
    container.innerHTML = `<div class="empty-state">Nenhum jogo futuro encontrado.</div>`;
    return;
  }

  let html = `<div class="copa-groups-grid">`;
  filtered.forEach(m => {
    html += renderMatchCard(m);
  });
  html += `</div>`;
  
  container.innerHTML = html;
}

export async function loadMatches() {
  if (state.jogos.length > 0) {
    renderMatches();
    return;
  }
  
  const container = $("#matches-content");
  renderLoader(container);
  try {
    const res = await fetchJogos();
    state.jogos = res.jogos;
    state.grupos = res.grupos;
    renderMatches();
  } catch (e) {
    renderError(container, "Erro ao carregar jogos.");
  }
}

export function initMatches() {
  renderMatches();
  
  const filterBtn = $("#matches-filter-btn");
  const optionsDiv = $("#matches-filter-options");
  if (filterBtn) {
    filterBtn.addEventListener("click", () => {
      optionsDiv.classList.toggle("expanded");
    });
  }

  const opts = document.querySelectorAll("#matches-filter-options .filter-opt");
  opts.forEach(btn => {
    btn.addEventListener("click", (e) => {
      opts.forEach(b => b.classList.remove("active"));
      e.target.classList.add("active");
      state.matchesFilter = e.target.dataset.val;
      renderMatches();
    });
  });
}

document.addEventListener("DOMContentLoaded", initMatches);
