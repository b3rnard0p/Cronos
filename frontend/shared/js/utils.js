export const $ = (sel) => document.querySelector(sel);
export const $$ = (sel) => document.querySelectorAll(sel);

export function renderLoader(container) {
  if(container) container.innerHTML = '<div class="loader"></div>';
}

export function renderError(container, message) {
  if(container) container.innerHTML = `<div class="empty-state">${message}</div>`;
}

export function formatDate(isoString) {
  if (!isoString) return '';
  const date = new Date(isoString);
  return date.toLocaleDateString('pt-BR', { day: '2-digit', month: '2-digit', year: '2-digit' });
}

export function formatTime(isoString) {
  if (!isoString) return '';
  const date = new Date(isoString);
  return date.toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' });
}

export function renderEmpty(container, message = "Nenhum dado encontrado.") {
  if(container) container.innerHTML = `<div class="empty-state">${message}</div>`;
}

const COUNTRY_FLAGS = {
  "Algeria": "dz", "Argentina": "ar", "Australia": "au", "Austria": "at",
  "Belgium": "be", "Bosnia and Herzegovina": "ba", "Brazil": "br", "Canada": "ca",
  "Cape Verde": "cv", "Colombia": "co", "Croatia": "hr", "Curaçao": "cw",
  "Czech Republic": "cz", "Democratic Republic of the Congo": "cd", "Ecuador": "ec",
  "Egypt": "eg", "England": "gb-eng", "France": "fr", "Germany": "de", "Ghana": "gh",
  "Haiti": "ht", "Iran": "ir", "Iraq": "iq", "Ivory Coast": "ci", "Japan": "jp",
  "Jordan": "jo", "Mexico": "mx", "Morocco": "ma", "Netherlands": "nl",
  "New Zealand": "nz", "Norway": "no", "Panama": "pa", "Paraguay": "py",
  "Portugal": "pt", "Qatar": "qa", "Saudi Arabia": "sa", "Scotland": "gb-sct",
  "Senegal": "sn", "South Africa": "za", "South Korea": "kr", "Spain": "es",
  "Sweden": "se", "Switzerland": "ch", "Tunisia": "tn", "Turkey": "tr",
  "United States": "us", "Uruguay": "uy", "Uzbekistan": "uz"
};

export function getFlagIcon(countryName) {
  const code = COUNTRY_FLAGS[countryName];
  if (code) {
    return `<img src="https://flagcdn.com/w40/${code}.png" alt="${countryName}" style="width:24px; border-radius:2px;">`;
  }
  return `<svg viewBox="0 0 24 24"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"></path></svg>`;
}

const COUNTRY_PT = {
  "Algeria": "Argélia", "Argentina": "Argentina", "Australia": "Austrália", "Austria": "Áustria",
  "Belgium": "Bélgica", "Bosnia and Herzegovina": "Bósnia e Herz.", "Brazil": "Brasil", "Canada": "Canadá",
  "Cape Verde": "Cabo Verde", "Colombia": "Colômbia", "Croatia": "Croácia", "Curaçao": "Curaçao",
  "Czech Republic": "Rep. Tcheca", "Democratic Republic of the Congo": "RD Congo", "Ecuador": "Equador",
  "Egypt": "Egito", "England": "Inglaterra", "France": "França", "Germany": "Alemanha", "Ghana": "Gana",
  "Haiti": "Haiti", "Iran": "Irã", "Iraq": "Iraque", "Ivory Coast": "Costa do Marfim", "Japan": "Japão",
  "Jordan": "Jordânia", "Mexico": "México", "Morocco": "Marrocos", "Netherlands": "Holanda",
  "New Zealand": "Nova Zelândia", "Norway": "Noruega", "Panama": "Panamá", "Paraguay": "Paraguai",
  "Portugal": "Portugal", "Qatar": "Catar", "Saudi Arabia": "Arábia Saudita", "Scotland": "Escócia",
  "Senegal": "Senegal", "South Africa": "África do Sul", "South Korea": "Coreia do Sul", "Spain": "Espanha",
  "Sweden": "Suécia", "Switzerland": "Suíça", "Tunisia": "Tunísia", "Turkey": "Turquia",
  "United States": "EUA", "Uruguay": "Uruguai", "Uzbekistan": "Uzbequistão", "Wales": "País de Gales",
  "Denmark": "Dinamarca", "Poland": "Polônia", "Serbia": "Sérvia", "Cameroon": "Camarões", 
  "Estonia": "Estônia", "Finland": "Finlândia", "Greece": "Grécia", "Hungary": "Hungria",
  "Iceland": "Islândia", "Ireland": "Irlanda", "Israel": "Israel", "Italy": "Itália",
  "Jamaica": "Jamaica", "Mali": "Mali", "Nigeria": "Nigéria", "Peru": "Peru",
  "Romania": "Romênia", "Russia": "Rússia", "Slovakia": "Eslováquia", "Slovenia": "Eslovênia",
  "Ukraine": "Ucrânia", "Venezuela": "Venezuela", "Chile": "Chile", "Bolivia": "Bolívia",
  "Costa Rica": "Costa Rica", "Honduras": "Honduras", "North Korea": "Coreia do Norte",
  "United Arab Emirates": "Emirados Árabes"
};

export function getShortName(countryName) {
  if (!countryName) return "";
  if (COUNTRY_PT[countryName]) return COUNTRY_PT[countryName];
  
  // Truncate fallback for anything extremely long just in case
  if (countryName.length > 15) return countryName.substring(0, 12) + "...";
  return countryName;
}
