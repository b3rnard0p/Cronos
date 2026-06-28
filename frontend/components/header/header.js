import { $ } from "../../shared/js/utils.js";

export function initHeader() {
  const themeToggle = $("#theme-toggle");
  const moonIcon = themeToggle?.querySelector(".moon-icon");
  const sunIcon = themeToggle?.querySelector(".sun-icon");

  // Check saved theme
  const savedTheme = localStorage.getItem("cronos-theme") || "dark-mode";
  document.body.className = savedTheme;
  
  if (savedTheme === "light-mode") {
    moonIcon?.classList.add("hidden");
    sunIcon?.classList.remove("hidden");
  }

  themeToggle?.addEventListener("click", () => {
    const isDark = document.body.classList.contains("dark-mode");
    if (isDark) {
      document.body.className = "light-mode";
      localStorage.setItem("cronos-theme", "light-mode");
      moonIcon?.classList.add("hidden");
      sunIcon?.classList.remove("hidden");
    } else {
      document.body.className = "dark-mode";
      localStorage.setItem("cronos-theme", "dark-mode");
      moonIcon?.classList.remove("hidden");
      sunIcon?.classList.add("hidden");
    }
  });

  const openConfigBtn = $("#open-config");
  openConfigBtn?.addEventListener("click", () => {
    const modal = $("#config-modal");
    modal?.classList.add("open");
  });
}

document.addEventListener("DOMContentLoaded", initHeader);
