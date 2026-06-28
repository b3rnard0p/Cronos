import { $, renderError, getShortName } from "../../shared/js/utils.js";
import { fetchAnalise } from "../../shared/js/api.js";
import { state } from "../../shared/js/state.js";

async function loadMatchPrediction(matchId) {
  try {
    const data = await fetchAnalise(matchId);
    return data;
  } catch (e) {
    return { error: e.message };
  }
}

window.openMatchModal = async (matchId) => {
  const modal = $("#match-modal");
  const content = $("#match-modal-content");
  if (!modal || !content) return;
  
  modal.classList.add("open");
  content.innerHTML = '<div class="loader" style="margin: 4rem auto;"></div>';

  try {
    const match = state.jogos.find(m => m.id === matchId);
    if (!match) {
      content.innerHTML = '<div class="empty-state">Partida não encontrada.</div>';
      return;
    }

    const data = await loadMatchPrediction(matchId);
    if (data.error) {
      content.innerHTML = `<div class="empty-state">Falha ao carregar predição: ${data.error}</div>`;
      return;
    }

    const pred = data.cronos;
    if (!pred) throw new Error("Dados da predição não encontrados.");
    
    const isHomeWinner = pred.predicted === "home_win";
    const isDraw = pred.predicted === "draw";
    
    const homeName = getShortName(pred.home_team);
    const awayName = getShortName(pred.away_team);
    const winnerTeam = isHomeWinner ? homeName : (isDraw ? "Empate" : awayName);
    
    const probHome = (pred.probabilities.home_win * 100).toFixed(1);
    const probDraw = (pred.probabilities.draw * 100).toFixed(1);
    const probAway = (pred.probabilities.away_win * 100).toFixed(1);

    const curiosidades = data.curiosidades || {};
    const curHome = curiosidades.home || [];
    const curAway = curiosidades.away || [];

    content.innerHTML = `
      <div class="prediction-hero">
        <div style="font-size: 0.85rem; color: var(--muted); margin-bottom: 0.5rem; text-transform: uppercase; font-weight: 600; letter-spacing: 2px;">
          Vencedor Previsto
        </div>
        <div class="prediction-winner">
          ${winnerTeam}
        </div>
      </div>
      
      <div class="prediction-bars">
        <div class="prob-bar-container">
          <div class="prob-label">
            <span>Vitória ${homeName}</span>
            <span>${probHome}%</span>
          </div>
          <div class="prob-track">
            <div class="prob-fill home" style="width: 0%"></div>
          </div>
        </div>
        <div class="prob-bar-container">
          <div class="prob-label">
            <span>Empate</span>
            <span>${probDraw}%</span>
          </div>
          <div class="prob-track">
            <div class="prob-fill draw" style="width: 0%"></div>
          </div>
        </div>
        <div class="prob-bar-container">
          <div class="prob-label">
            <span>Vitória ${awayName}</span>
            <span>${probAway}%</span>
          </div>
          <div class="prob-track">
            <div class="prob-fill away" style="width: 0%"></div>
          </div>
        </div>
      </div>

      <div class="curiosities-split">
        <div class="curiosities-col">
          <h4>${homeName}</h4>
          <ul>
            ${curHome.length ? curHome.map(c => `<li>${c.description || c}</li>`).join('') : '<li>Sem dados específicos.</li>'}
          </ul>
        </div>
        <div class="curiosities-col away-col">
          <h4>${awayName}</h4>
          <ul>
            ${curAway.length ? curAway.map(c => `<li>${c.description || c}</li>`).join('') : '<li>Sem dados específicos.</li>'}
          </ul>
        </div>
      </div>
    `;
    
    setTimeout(() => {
      const bars = content.querySelectorAll(".prob-fill");
      if(bars[0]) bars[0].style.width = probHome + "%";
      if(bars[1]) bars[1].style.width = probDraw + "%";
      if(bars[2]) bars[2].style.width = probAway + "%";
    }, 100);
  } catch (err) {
    console.error(err);
    content.innerHTML = `<div class="empty-state">Erro inesperado: ${err.message}</div>`;
  }
};

document.addEventListener("DOMContentLoaded", () => {
  $("#close-match-modal")?.addEventListener("click", () => {
    $("#match-modal")?.classList.remove("open");
  });
});
