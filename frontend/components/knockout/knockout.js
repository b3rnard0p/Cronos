import { $, renderLoader, renderError, formatDate, formatTime, getFlagIcon, getShortName } from "../../shared/js/utils.js";
import { fetchJogos } from "../../shared/js/api.js";
import { state } from "../../shared/js/state.js";

// Removed getShieldIcon

function renderKOMatch(match) {
  if (!match) return `<div class="ko-match" style="opacity:0.3"><div class="ko-date">A definir</div></div>`;
  return `
    <div class="ko-match" ${!match.finished && match.disponivel ? `style="cursor:pointer;" onclick="window.openMatchModal('${match.id}')"` : ''}>
      <div class="ko-teams">
        <div class="ko-team">
          <div style="display:flex; align-items:center; gap:0.5rem;">
            <div class="ko-logo">${getFlagIcon(match.home)}</div>
            <span class="ko-name">${getShortName(match.home)}</span>
          </div>
          <span class="ko-score">${match.home_score !== null ? match.home_score : '-'}</span>
        </div>
        <div class="ko-team">
          <div style="display:flex; align-items:center; gap:0.5rem;">
            <div class="ko-logo">${getFlagIcon(match.away)}</div>
            <span class="ko-name">${getShortName(match.away)}</span>
          </div>
          <span class="ko-score">${match.away_score !== null ? match.away_score : '-'}</span>
        </div>
      </div>
      <div style="display:flex; gap:0.5rem; justify-content:center; width:100%;">
        <div class="ko-date">${formatDate(match.datetime)}</div>
        <div class="ko-date">${formatTime(match.datetime)}</div>
      </div>
    </div>
  `;
}

function renderKnockout() {
  const container = $("#knockout-content");
  if (!container) return;
  
  const koMatches = state.jogos.filter(m => m.fase !== 'Fase de Grupos');
  
  if (koMatches.length === 0) {
    container.innerHTML = `<div class="empty-state">Mata-Mata não disponível ainda.</div>`;
    return;
  }

  // Very simplified extraction just for demo (would ideally use bracket logic)
  const round32 = koMatches.filter(m => m.fase === '16 avos');
  const round16 = koMatches.filter(m => m.fase === 'Oitavas de Final');
  const quarters = koMatches.filter(m => m.fase === 'Quartas de Final');
  const semis = koMatches.filter(m => m.fase === 'Semifinal');
  const final = koMatches.filter(m => m.fase === 'Final')[0] || null;
  
  // Create vertical layout:
  // Top: 8 R32 -> 4 R16 -> 2 QF -> 1 SF -> 1 F <- 1 SF <- 2 QF <- 4 R16 <- 8 R32 (Bottom)
  
  let html = `<div class="bracket-container">`;
  
  // Top R32
  html += `<div class="bracket-title">16 avos de final</div><div class="bracket-round">`;
  for(let i=0; i<8; i++) html += renderKOMatch(round32[i]);
  html += `</div>`;

  // Top R16
  html += `<div class="bracket-title">Oitavas de final</div><div class="bracket-round">`;
  for(let i=0; i<4; i++) html += renderKOMatch(round16[i]);
  html += `</div>`;
  
  // Top QF
  html += `<div class="bracket-title">Quartas de final</div><div class="bracket-round">`;
  for(let i=0; i<2; i++) html += renderKOMatch(quarters[i]);
  html += `</div>`;
  
  // Top SF
  html += `<div class="bracket-title">Semifinais</div><div class="bracket-round">`;
  html += renderKOMatch(semis[0]);
  html += `</div>`;
  
  // FINAL
  html += `<div class="bracket-title">Final</div><div class="bracket-round" style="transform: scale(1.1); margin: 3rem 0;">`;
  html += renderKOMatch(final);
  html += `</div>`;
  
  // Bottom SF
  html += `<div class="bracket-title">Semifinais</div><div class="bracket-round">`;
  html += renderKOMatch(semis[1]);
  html += `</div>`;
  
  // Bottom QF
  html += `<div class="bracket-title">Quartas de final</div><div class="bracket-round">`;
  for(let i=2; i<4; i++) html += renderKOMatch(quarters[i]);
  html += `</div>`;
  
  // Bottom R16
  html += `<div class="bracket-title">Oitavas de final</div><div class="bracket-round">`;
  for(let i=4; i<8; i++) html += renderKOMatch(round16[i]);
  html += `</div>`;
  
  // Bottom R32
  html += `<div class="bracket-title">16 avos de final</div><div class="bracket-round">`;
  for(let i=8; i<16; i++) html += renderKOMatch(round32[i]);
  html += `</div>`;
  
  html += `</div>`;
  container.innerHTML = html;
}

export async function loadKnockout() {
  if (state.jogos.length > 0) {
    renderKnockout();
    return;
  }
  
  const container = $("#knockout-content");
  renderLoader(container);
  
  try {
    const res = await fetchJogos();
    state.jogos = res.jogos;
    state.grupos = res.grupos;
    renderKnockout();
  } catch (e) {
    renderError(container, "Erro ao carregar o mata-mata.");
  }
}
