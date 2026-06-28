import { fetchJSON } from '../../shared/js/api.js';

document.addEventListener('DOMContentLoaded', () => {
    const newsLoading = document.getElementById('news-loading');
    const newsContainer = document.getElementById('news-container');

    async function loadNews() {
        if (!newsLoading || !newsContainer) return;
        
        try {
            const data = await fetchJSON('/api/copa2026/news');
            const news = data.news || [];
            
            if (news.length === 0) {
                newsLoading.textContent = "Nenhuma notícia encontrada no momento.";
                return;
            }
            
            newsLoading.style.display = 'none';
            newsContainer.style.display = 'grid';
            
            newsContainer.innerHTML = '';
            
            news.forEach(item => {
                const card = document.createElement('a');
                card.href = item.link;
                card.target = "_blank";
                card.className = "news-card";
                card.style.display = "flex";
                card.style.flexDirection = "column";
                card.style.textDecoration = "none";
                card.style.color = "inherit";
                card.style.background = "var(--surface)";
                card.style.borderRadius = "8px";
                card.style.overflow = "hidden";
                card.style.transition = "transform 0.2s, box-shadow 0.2s";
                
                card.addEventListener('mouseenter', () => {
                    card.style.transform = "translateY(-4px)";
                    card.style.boxShadow = "0 8px 16px rgba(0,0,0,0.2)";
                });
                card.addEventListener('mouseleave', () => {
                    card.style.transform = "translateY(0)";
                    card.style.boxShadow = "none";
                });
                
                let imageHtml = '';
                if (item.thumbnail) {
                    imageHtml = `<img src="${item.thumbnail}" alt="Notícia" style="width: 100%; height: 160px; object-fit: cover;">`;
                } else {
                    imageHtml = `<div style="width: 100%; height: 160px; background: var(--surface-hover); display: flex; align-items: center; justify-content: center; color: var(--muted);">⚽</div>`;
                }
                
                let dateStr = "";
                if (item.pubDate) {
                    const d = new Date(item.pubDate);
                    if (!isNaN(d.getTime())) {
                        dateStr = d.toLocaleDateString('pt-BR', { day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit' });
                    }
                }
                
                card.innerHTML = `
                    ${imageHtml}
                    <div style="padding: 1rem; flex: 1; display: flex; flex-direction: column;">
                        <h3 style="font-size: 1rem; margin-bottom: 0.5rem; line-height: 1.3;">${item.title}</h3>
                        <div style="font-size: 0.75rem; color: var(--muted); margin-top: auto;">
                            ${dateStr} • ESPN Soccer
                        </div>
                    </div>
                `;
                
                newsContainer.appendChild(card);
            });
            
        } catch (error) {
            console.error("Erro ao carregar notícias:", error);
            newsLoading.textContent = "Falha ao carregar as notícias. Tente novamente mais tarde.";
        }
    }
    
    loadNews();
});
