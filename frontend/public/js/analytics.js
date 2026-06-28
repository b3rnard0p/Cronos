import { $, $$, renderLoader, renderError } from "../../shared/js/utils.js";
import { fetchJSON } from "../../shared/js/api.js";

function renderTable(data, container) {
  if (!data || data.length === 0) return;
  const cols = Object.keys(data[0]);
  let html = '<table class="data-table"><thead><tr>';
  cols.forEach(c => html += `<th>${c}</th>`);
  html += '</tr></thead><tbody>';
  data.forEach(row => {
    html += '<tr>';
    cols.forEach(c => {
      let val = row[c];
      if (typeof val === 'number') val = val.toFixed(3);
      html += `<td>${val}</td>`;
    });
    html += '</tr>';
  });
  html += '</tbody></table>';
  container.innerHTML = html;
}

function renderCharts(chartsObj, explanationsObj, container) {
  if (!chartsObj) return;
  let html = "";
  for (const [name, b64] of Object.entries(chartsObj)) {
    const text = (explanationsObj && explanationsObj[name]) ? `<p style="margin-top: 1rem; font-size: 0.9rem; color: var(--muted); text-align: justify; line-height: 1.5; padding: 0 1rem;">${explanationsObj[name]}</p>` : "";
    html += `
      <div style="text-align: center; margin-bottom: 2.5rem; background: var(--surface); padding: 1.5rem; border-radius: 8px; border: 1px solid var(--border);">
        <img src="data:image/png;base64,${b64}" alt="${name}" style="max-width: 100%; border-radius: 4px; box-shadow: 0 4px 12px rgba(0,0,0,0.15);" />
        ${text}
      </div>
    `;
  }
  container.innerHTML = html;
}

export function initAnalytics() {
  const navBtns = $$(".analytics-nav-btn");
  navBtns.forEach(btn => {
    btn.addEventListener("click", () => {
      navBtns.forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      
      $$(".analytics-section").forEach(sec => sec.classList.remove("active"));
      $(`#sec-${btn.dataset.section}`)?.classList.add("active");
      
      if (btn.dataset.section === "eda" && !window._edaLoaded) loadEda();
      if (btn.dataset.section === "predictive" && !window._predictiveLoaded) loadPredictive();
    });
  });

  // Load Predictive (default active tab)
  if (!window._predictiveLoaded) {
    loadPredictive();
  }
}

async function loadEda() {
  const headContainer = $("#eda-head");
  const tailContainer = $("#eda-tail");
  const dtypesContainer = $("#eda-dtypes");
  const descContainer = $("#eda-desc");
  const summaryContainer = $("#eda-summary");
  try {
    if (summaryContainer) renderLoader(summaryContainer);
    renderLoader(headContainer);
    if (tailContainer) renderLoader(tailContainer);
    if (dtypesContainer) renderLoader(dtypesContainer);
    if (descContainer) renderLoader(descContainer);
    
    const summary = await fetchJSON("/api/dataset/summary");
    if (summaryContainer) {
      summaryContainer.innerHTML = `
        <div style="display: flex; flex-direction: column; gap: 1.5rem; color: var(--text);">
          <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem;">
            <div><strong style="color: var(--accent);">Nome:</strong><br><span style="color: var(--muted); display: inline-block; margin-top: 0.25rem;">${summary.name}</span></div>
            <div><strong style="color: var(--accent);">Problema:</strong><br><span style="color: var(--muted); display: inline-block; margin-top: 0.25rem;">${summary.problem_type}</span></div>
          </div>
          
          <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 1rem; background: var(--surface-hover); padding: 1rem; border-radius: 8px;">
            <div><strong style="color: var(--text);">Linhas:</strong><br><span style="color: var(--muted); display: inline-block; margin-top: 0.25rem;">${summary.rows}</span></div>
            <div><strong style="color: var(--text);">Colunas:</strong><br><span style="color: var(--muted); display: inline-block; margin-top: 0.25rem;">${summary.columns}</span></div>
            <div><strong style="color: var(--text);">Período:</strong><br><span style="color: var(--muted); display: inline-block; margin-top: 0.25rem;">${summary.date_range.min} até ${summary.date_range.max}</span></div>
            <div><strong style="color: var(--text);">Total de Times:</strong><br><span style="color: var(--muted); display: inline-block; margin-top: 0.25rem;">${summary.teams_count}</span></div>
          </div>

          <div><strong style="color: var(--accent);">Variável Alvo:</strong><br><span style="color: var(--muted); display: inline-block; margin-top: 0.25rem;">${summary.target_variable}</span></div>
        </div>
        <div style="margin-top: 1.5rem; font-size: 0.85rem; color: var(--muted); border-top: 1px solid var(--border); padding-top: 1rem;">
          <strong>Fonte dos Dados:</strong> <a href="${summary.source.split(' ')[0]}" target="_blank" style="color: var(--accent); text-decoration: none;">${summary.source}</a>
        </div>
      `;
    }

    const eda = await fetchJSON("/api/eda");
    renderTable(eda.head, headContainer);
    if (tailContainer) renderTable(eda.tail, tailContainer);

    if (dtypesContainer) {
      const dtypesData = Object.keys(eda.dtypes).map(col => ({
        "Coluna": col,
        "Tipo de Dado": eda.dtypes[col],
        "Valores Nulos": eda.null_counts[col] || 0
      }));
      renderTable(dtypesData, dtypesContainer);
    }

    if (descContainer) {
      const descData = Object.keys(eda.descriptive_stats).map(col => {
        return { "Coluna": col, ...eda.descriptive_stats[col] };
      });
      renderTable(descData, descContainer);
    }

    renderCharts(eda.charts_base64, eda.text_explanations, $("#eda-charts"));
    
    window._edaLoaded = true;
  } catch (e) {
    if (summaryContainer) renderError(summaryContainer, "Erro ao carregar Resumo: " + e.message);
    renderError(headContainer, "Erro ao carregar EDA: " + e.message);
    if (tailContainer) renderError(tailContainer, "Erro: " + e.message);
    if (dtypesContainer) renderError(dtypesContainer, "Erro: " + e.message);
    if (descContainer) renderError(descContainer, "Erro: " + e.message);
  }
}

async function loadPredictive() {
  const container = $("#metrics-grid");
  const textContainer = $("#predictive-text");
  try {
    renderLoader(container);
    const model = await fetchJSON("/api/model");
    const m = model.metrics;
    
    if (textContainer) {
      textContainer.innerHTML = model.text_explanations?.metrics || "O modelo Cronos avalia dezenas de features usando Random Forest.";
    }

    container.innerHTML = `
      <div class="stat-card"><div class="stat-value">${(m.accuracy * 100).toFixed(1)}%</div><div class="stat-label">Acurácia</div></div>
      <div class="stat-card"><div class="stat-value">${(m.precision_macro * 100).toFixed(1)}%</div><div class="stat-label">Precisão</div></div>
      <div class="stat-card"><div class="stat-value">${(m.recall_macro * 100).toFixed(1)}%</div><div class="stat-label">Recall</div></div>
      <div class="stat-card"><div class="stat-value">${(m.f1_macro * 100).toFixed(1)}%</div><div class="stat-label">F1 Score</div></div>
    `;
    
    renderCharts(model.charts_base64, model.text_explanations, $("#predictive-charts"));
    window._predictiveLoaded = true;
  } catch (e) {
    renderError(container, "Erro ao carregar métricas");
  }
}

document.addEventListener("DOMContentLoaded", initAnalytics);
