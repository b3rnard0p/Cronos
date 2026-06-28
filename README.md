# Cronos — O Oráculo do Futebol ⏳⚽

Bem-vindo ao **Cronos**, um sistema inteligente projetado para ler o passado e prever o futuro dos jogos da Copa do Mundo de 2026. 

Muito além de um simples "chutômetro", o Cronos age como um Analista Esportivo profissional: ele não só diz quem tem mais chances de ganhar usando **Inteligência Artificial (Machine Learning)**, mas também vasculha milhares de jogos passados para entregar **Curiosidades e Tabus** escritos de forma super natural (ex: *"O Brasil está invicto há 15 jogos quando joga no calor"*).

---

## 🧭 Como a Mágica Acontece?

Se você clicar no jogo **Brasil x Argentina** lá na tela, eis o que acontece nos bastidores em frações de segundo:

1. **O Porteiro (`routes.py`)** recebe o seu clique e anota quem vai jogar.
2. **O Maestro (`engine.py`)** assume o controle. Ele busca qual a temperatura da cidade onde o jogo vai acontecer naquele momento.
3. **O Maestro** pede para o **Cérebro Matemático (`model.py`)** usar a Inteligência Artificial para calcular as porcentagens (Ex: 60% Brasil, 30% Empate, 10% Argentina).
4. Ao mesmo tempo, o Maestro manda **duas Threads (Trabalhadores simultâneos)** correrem até os arquivos históricos do Brasil e da Argentina.
5. Lá, os **Jornalistas e Olheiros (`pattern_miner.py` e `player_miner.py`)** fuçam tudo: idade dos jogadores, retrospecto de vitórias no calor, fuso horário, distância de voo. Tudo é transformado em frases humanas.
6. O Maestro empacota as Porcentagens e as Curiosidades e devolve para a tela. Você lê tudo mastigado!

---

## 📂 Dicionário Completo do Sistema (O Coração do Código)

Para deixar tudo extremamente fácil de entender, nós dividimos o sistema em "módulos" baseados no que eles fazem. Aqui está a explicação humana de cada arquivo e função.

### 🌐 Módulo de Entrada (A Recepção)
Estes arquivos lidam com a internet, requisições e a organização geral.

#### `app/routes.py` (O Porteiro)
É a porta da frente do sistema (o servidor FastAPI). Ele conversa com a internet e devolve os dados para o FrontEnd (HTML).
- **`api_copa2026_jogos()`**: Vai na API oficial iraniana da FIFA, puxa todos os jogos marcados para a Copa e guarda no nosso sistema para você poder clicar.
- **`api_copa2026_analise()`**: É a rota principal. Quando você clica em um jogo na tela, é essa função que recebe o seu clique e aciona o resto do sistema.
- **`api_copa2026_news()`**: Vasculha portais de notícias (RSS) para mostrar as manchetes atuais de esportes.

#### `app/engine.py` (O Maestro)
Ele não faz o trabalho braçal, mas é ele quem coordena quem faz o quê e junta as peças do quebra-cabeça.
- **`orchestrate_match_analysis()`**: A função chefe. Ela acorda a Inteligência Artificial para gerar os números, puxa o clima local e manda os mineradores caçarem as curiosidades usando *Threads* paralelas (para não te fazer esperar).
- **`_fetch_realtime_context()`**: Vai na internet perguntar: *"Ei, qual a temperatura exata e a localização da cidade onde esse jogo vai acontecer agora?"*.

#### `app/utils.py` (O Tradutor / Faxineiro)
Lida com dados bagunçados que vêm de fora e arruma a casa.
- **`normalize_team_name()`**: Arruma nomes esquisitos. Se a API de fora mandar "USA" ou "US", ele corrige silenciosamente para "United States", garantindo que o banco de dados entenda.
- **`format_api_match_data()`**: Pega aquele JSON gigante e feio que vem da API do Irã e recorta só o que a gente precisa (time da casa, visitante, data e estádio) deixando bonitinho.

#### `app/config.py` (O Dicionário)
- Não tem funções. Ele apenas guarda o **`CURIOSITY_MAP`**: uma lista gigante com os esqueletos (templates) das frases que o sistema fala. É lá que escrevemos *"A Muralha Intransponível"* ou *"Fator Logístico"*.

#### `history_engine.py` (O Matemático de Tabus)
Processa números rápidos para achar coisas fora da curva (como uma sequência imensa de vitórias).
- **`get_team_curiosity_state()`**: Em vez de ler 45 mil jogos lentos, ele filtra só os jogos do time exato (ex: Brasil) e gera um estado instantâneo (O(1)) do time de forma extremamente rápida.
- **`compute_anomaly_flags()`**: Pega o histórico filtrado e responde perguntas binárias (SIM ou NÃO): *"Eles ganharam os últimos 3 jogos seguidos?"* *"Tomaram 3 gols no último jogo?"*. Se a resposta for sim, ele levanta uma "bandeira" (flag).

---

### ⛏️ Módulo de Mineração (Os Jornalistas e Olheiros)
Eles vasculham o passado para contar histórias interessantes. Ficam na pasta `app/mining/`.

#### `pattern_miner.py` (O Jornalista Contextual)
Junta os números frios com o ambiente (Clima e Geografia) para gerar frases de impacto.
- **`mine_team_insights()`**: Lê as "bandeiras" levantadas pelo `history_engine.py`, sorteia as mais interessantes e transforma nos textos que você lê.
- **`_get_contextual_curiosities()`**: Presta atenção no espaço físico. Ele calcula se a equipe precisou pegar um voo de mais de 1.000 km (usando a distância geodésica do `geopy`), ou se a temperatura daquele dia é um extremo para a história da equipe, gerando as curiosidades climáticas e de fadiga.

#### `player_miner.py` (O Olheiro de Campo)
Foca apenas nos seres humanos: os jogadores.
- **`get_active_player_curiosities()`**: Olha o elenco atual do time e deduz se é um "Elenco Veterano" (média alta de idade), ou elogia um goleiro que tem taxa de defesa acima de 75%.
- **`get_goal_timing_curiosities()`**: Vasculha os relógios dos jogos passados. Se o time costuma fazer gol antes dos 20 minutos, ele avisa sobre a "Pressão Inicial". Se faz gols depois dos 75 min, avisa sobre o "Relógio Fatal".

#### `loader.py` (O Bibliotecário)
- Funções como **`get_historical_dataset()`** ou **`get_historical_weather()`**: Elas apenas abrem os arquivos CSV gigantes da pasta `data/` e os carregam na memória RAM rapidamente (`@lru_cache`) para ninguém precisar acessar o disco rígido toda hora.

---

### 🧠 Módulo de Machine Learning (A Bola de Cristal)
Responsável pelas probabilidades percentuais matemáticas de quem vence o jogo. Fica na pasta `app/prediction/`.

#### Decisões Arquiteturais e Ferramentas Modernas:
1. **O Algoritmo de Ponta (XGBoost):**
   Substituímos o Random Forest pelo **XGBoost Classifier**. Enquanto florestas aleatórias criam árvores independentes que votam entre si, o *Gradient Boosting* do XGBoost cria uma árvore por vez, focando implacavelmente nos **erros (resíduos)** da árvore anterior. Ele é o rei das competições do Kaggle para dados tabulares esportivos.

2. **Força Nominal via Elo Rating (O Sistema do Xadrez):**
   Futebol não se resume a estatísticas brutas. O peso da "camisa" importa. Para evitar o vazamento de dados do futuro e a falta de *Ratings Históricos do FIFA*, nós programamos um sistema de **Elo Rating** imbutido em `history_engine.py`. 
   Toda seleção do planeta (desde 1940) começou com 1500 pontos. O motor cruza todos os mais de 37.000 jogos e transfere os pontos do perdedor para o vencedor (quanto maior a zebra, maior a transferência). Assim, o modelo sabe instantaneamente que enfrentar a Itália em 1938 era um pesadelo (Elo 1900+) e enfrentar a Itália hoje não causa tanto pavor.

3. **Inteligência Artificial Bayesiana (Optuna):**
   Ao invés de tentar adivinhar a quantidade de árvores ou a profundidade máxima, implementamos o **Optuna**. Antes de treinar o modelo final, o Optuna faz um "Tuning de Hiperparâmetros", rodando dezenas de testes virtuais de validação cruzada para encontrar a combinação matemática matematicamente perfeita para a nossa base de dados.

#### `model.py` (O Cérebro)
- **`execute_model_inference()`**: Chama o XGBoost já treinado, alimenta ele com as "curiosidades" da partida atual (incluindo o clima real capturado na web e o Elo Rating atual das equipes) e pergunta: *"Quem ganha?"*.
- **`train_xgboost()`**: (Usada nos bastidores) Aqui é onde o **Optuna** roda seus *trials* mágicos e onde o **XGBoost** aprende toda a história da humanidade no futebol.

#### A Preparação dos Dados (`training_data.py` e `history_engine.py`)
Antes que qualquer inteligência artificial possa prever o futuro, o sistema executa um rigoroso pipeline de preparação e engenharia de *features* (variáveis), essencial para o funcionamento do algoritmo:
1. **Viagem no Tempo Ordenada:** Todos os 40.000+ jogos são ordenados cronologicamente. Isso é vital para garantir que não haja vazamento de dados (*Data Leakage*) — ou seja, o modelo não pode usar estatísticas de 2022 para tentar adivinhar um jogo de 1994.
2. **Cálculo do Contexto Histórico (`history_engine.py`):** O motor varre partida por partida calculando a força da camisa (*Elo Rating*) e extraindo instantaneamente todas as *features* matemáticas, como taxa de vitória (winrate), tabus em confrontos diretos (H2H) e dezenas de curiosidades dinâmicas do momento daquele exato jogo.
3. **Tradução para Máquina (Label Encoding):** Inteligências Artificiais não sabem ler textos. A função `build_feature_matrix` usa o `LabelEncoder` (do scikit-learn) para transformar classes de texto puro (como "Vitória do Time 1", "Empate", "Vitória do Time 2") e nomes de seleções ("Brasil", "Argentina") em identificadores numéricos absolutos. *(Nota: Na Copa do Mundo quase todos os jogos são em campo neutro, então "Mandante/Visitante" no código significa apenas Time 1 e Time 2 no placar).*
4. **Divisão de Provas (Treino/Teste):** Por fim, separa-se 80% do banco de dados para o modelo estudar e aprender, e esconde-se os 20% restantes para aplicar uma prova cega, validando se ele realmente aprendeu ou apenas decorou os resultados.

#### 📊 Como Avaliamos o Robô (Métricas de Avaliação)
Depois do treinamento, aplicamos uma prova cega (testando jogos reais que o modelo nunca viu) para descobrir se a Inteligência Artificial é realmente boa. O sistema utiliza 4 métricas clássicas de Machine Learning que dizem a verdade absoluta sobre o desempenho:
- **Acurácia (A taxa de acerto no alvo):** É a métrica mais simples. De todos os jogos da história que o modelo tentou adivinhar, qual foi a porcentagem exata que ele cravou o resultado (vitória, empate ou derrota). No futebol, acertar perto de 60% já é incrível, já que o acaso de cartões vermelhos e lesões repentinas sempre existe.
- **Precisão (A confiança no "chute"):** Quando a Inteligência Artificial crava um resultado, qual é a chance real dela estar falando a verdade? A precisão mede se o modelo está dando muito "alarme falso". *(Nota: Exibimos a **Média Macro**, ou seja, calculamos a precisão isolada para Vitória, Empate e Derrota, e tiramos a média dessas 3).*
- **Recall (A capacidade de não deixar nada passar):** De todos os resultados que *realmente* aconteceram no mundo real, quantos o modelo conseguiu prever com antecedência? Um recall alto significa que o robô é atento e raramente é pego de surpresa. *(Também usamos a Média Macro entre as 3 categorias).*
- **F1 Score (A Média de Ouro):** Como no futebol as vitórias são muito mais comuns que os empates, focar só na Acurácia é perigoso. O F1 Score (aqui exibido como Média Macro) é uma nota geral e equilibrada que mistura a *Precisão* e o *Recall*. Se o F1 Score for alto, significa que o modelo é estável, maduro, e consegue prever até mesmo os empates mais difíceis, sem apenas chutar a opção mais óbvia.

---

## 🚀 Como Ligar os Motores

Se precisar instalar ou ligar o projeto no seu computador (Linux/WSL):

**1. Instalar a gasolina (Dependências):**
```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**2. Ligar o Motor (Servidor):**
```bash
./run.sh
```

- **Acesse a Mágica:** `http://127.0.0.1:8000/`
- **Acesse o Painel para Desenvolvedores:** `http://127.0.0.1:8000/docs`
