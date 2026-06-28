import { $, $$ } from "../../shared/js/utils.js";
import { state } from "../../shared/js/state.js";
import { loadMatches } from "../matches/matches.js";
import { loadResults } from "../results/results.js";
import { loadStandings } from "../standings/standings.js";
import { loadKnockout } from "../knockout/knockout.js";

export function initTabs() {
  const btns = $$(".copa-subnav-btn");
  const panes = $$(".copa-tab-pane");

  btns.forEach(btn => {
    btn.addEventListener("click", () => {
      const target = btn.dataset.tab;
      state.activeTab = target;
      
      // Update buttons
      btns.forEach(b => b.classList.remove("active"));
      btn.classList.add("active");

      // Update panes
      panes.forEach(p => p.classList.remove("active"));
      $(`#tab-${target}`)?.classList.add("active");

      // Load data if needed
      if (target === "matches") loadMatches();
      if (target === "results") loadResults();
      if (target === "standings") loadStandings();
      if (target === "knockout") loadKnockout();
    });
  });
}

document.addEventListener("DOMContentLoaded", initTabs);
