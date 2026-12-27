<h1 align="center">Cronos — O Oráculo do Futebol</h1>

O **Cronos** é uma plataforma de análise esportiva dedicada à Copa do Mundo de 2026. O sistema combina dados históricos de futebol, contexto climático, confrontos diretos, Elo Rating, mineração de padrões e inteligência artificial para apresentar probabilidades de resultado e curiosidades estatísticas sobre cada partida.

A aplicação é dividida em uma **API FastAPI** para processamento e um **Frontend web responsivo** feito com HTML, CSS e JavaScript, organizado em componentes independentes. A interface permite acompanhar os jogos da fase de grupos, consultar a tabela, analisar partidas em tempo real e visualizar métricas do modelo preditivo.

<h2 align="center">Sumário</h2>

* [Arquitetura & Funcionamento](#arquitetura--funcionamento)
  * [Fluxo de uma Análise](#fluxo-de-uma-análise)
  * [Estrutura do Projeto](#estrutura-do-projeto)
* [Backend](#backend)
  * [API & Rotas](#api--rotas)
  * [Orquestração da Análise](#orquestração-da-análise)
  * [Mineração de Dados](#mineração-de-dados)
  * [Motor Histórico](#motor-histórico)
  * [Modelo de Predição](#modelo-de-predição)
  * [Tecnologias & Dependências](#tecnologias--dependências)
* [Frontend](#frontend)
  * [Estrutura da Interface](#estrutura-da-interface)
  * [Componentes](#componentes)
  * [Recursos da Interface](#recursos-da-interface)
* [Configuração & Inicialização](#configuração--inicialização)
* [Endpoints da API](#endpoints-da-api)
* [Comandos Úteis](#comandos-úteis)

---

<h2 align="center" id="arquitetura--funcionamento">Arquitetura & Funcionamento</h2>

O Cronos utiliza uma arquitetura simples e modular em duas camadas:

* **Backend:** API construída com FastAPI, responsável por consultar dados externos, processar o histórico, executar o modelo preditivo e fornecer respostas JSON.
* **Frontend:** interface estática servida pelo próprio FastAPI, responsável pela navegação, renderização dos componentes e consumo dos endpoints.

A análise não depende de uma única fonte: o sistema cruza histórico do futebol internacional, características dos jogadores, clima, localização dos estádios e força relativa das seleções.

### Fluxo de uma Análise

Ao selecionar uma partida na interface:

1. A tela envia o identificador da partida para o endpoint `/api/copa2026/analise/{jogo_id}`.
2. A API consulta os jogos e estádios disponíveis na fonte externa da Copa do Mundo de 2026.
3. Os nomes das seleções são normalizados para corresponder aos registros históricos.
4. O motor histórico calcula retrospecto, confrontos diretos, forma recente e Elo Rating.
5. Os mineradores analisam clima, viagem, elenco, idade dos jogadores e padrões de gols.
6. O modelo XGBoost gera as probabilidades para vitória da seleção 1, empate ou vitória da seleção 2.
7. O resultado é convertido em uma resposta JSON organizada e exibido em um modal da interface.

### Estrutura do Projeto

```text
Cronos/
├── backend/
│   ├── app/
│   │   ├── mining/           # Mineração de padrões e dados de jogadores
│   │   ├── prediction/       # Preparação dos dados e modelo preditivo
│   │   ├── config.py         # Configurações e modelos de dados
│   │   ├── engine.py         # Orquestração da análise de partidas
│   │   ├── explorer.py       # EDA e relatórios exploratórios
│   │   ├── history_engine.py # Elo Rating e features históricas
│   │   ├── main.py           # Inicialização da aplicação FastAPI
│   │   ├── routes.py         # Endpoints da API
│   │   └── utils.py          # Normalização e utilitários
│   └── requirements.txt      # Dependências Python
├── data/
│   ├── results.csv           # Histórico de partidas internacionais
│   ├── goalscorers.csv       # Histórico de gols
│   ├── active_players.csv    # Elenco e atributos dos jogadores
│   ├── shootouts.csv         # Dados de disputas por pênaltis
│   └── wc_historical_weather.csv
├── frontend/
│   ├── components/           # Componentes visuais da interface
│   ├── shared/               # Estilos e scripts compartilhados
│   ├── index.html            # Página principal
│   └── analytics.html        # Painel analítico
└── run.sh                    # Inicialização automatizada
```

---

<h2 align="center" id="backend">Backend</h2>

O backend foi desenvolvido com **FastAPI** e organizado em módulos independentes. A separação mantém as rotas, a orquestração, a análise histórica, a mineração e o modelo preditivo desacoplados.

### API & Rotas

A aplicação expõe os serviços por meio de `backend/app/routes.py` e inicializa os templates e arquivos estáticos em `backend/app/main.py`.

#### Principais responsabilidades

* Servir a interface principal em `/` e o painel analítico em `/analytics`.
* Expor dados da Copa do Mundo de 2026.
* Disponibilizar análises completas de partidas.
* Retornar notícias esportivas consolidadas.
* Fornecer estatísticas do dataset e métricas do modelo.

As respostas são tipicamente estruturadas em JSON e os erros externos são tratados com mensagens HTTP apropriadas.

### Orquestração da Análise

`backend/app/engine.py` concentra o fluxo de uma análise completa:

* **`orchestrate_match_analysis()`**: reúne as previsões, features históricas e curiosidades geradas pelos diferentes módulos.
* **`_fetch_realtime_context()`**: consulta o contexto climático disponível para a localização da partida.
* **Paralelização:** utiliza threads para reduzir o tempo de execução da mineração de dados das duas seleções.

As respostas são unificadas em uma estrutura que contém probabilidades, informações históricas, curiosidades e contexto da partida.

### Mineração de Dados

Os arquivos em `backend/app/mining/` transformam dados brutos em informações compreensíveis:

#### `loader.py`

* Carrega os arquivos CSV históricos em memória.
* Utiliza cache com `lru_cache` para evitar leituras repetidas do disco.
* Disponibiliza listas de seleções e bases históricas aos demais módulos.

#### `pattern_miner.py`

* Identifica padrões históricos da seleção.
* Analisa sequências, retrospecto em confrontos diretos e resultados recentes.
* Relaciona desempenho, clima e deslocamento geográfico.
* Gera textos objetivos para apresentação no frontend.

#### `player_miner.py`

* Analisa o elenco ativo disponível no dataset.
* Identifica perfis de idade e características defensivas.
* Extrai padrões de momento dos gols em partidas anteriores.
* Converte esses padrões em curiosidades sobre pressão inicial e gols tardios.

### Motor Histórico

`backend/app/history_engine.py` é responsável pelas transformações mais relevantes do histórico:

* Calcula o Elo Rating atualizado de cada seleção.
* Gera features de forma recente e retrospecto.
* Analisa confrontos diretos entre as equipes.
* Produz indicadores históricos utilizados pelo modelo e pelos mineradores.
* Extrai resultados e contextos em uma estrutura pronta para inferência.

Cada partida é processada em ordem cronológica, evitando que o modelo utilize estatísticas de jogos posteriores no momento do treinamento.

### Modelo de Predição

Os arquivos em `backend/app/prediction/` implementam o pipeline de machine learning.

#### Preparação dos dados

`training_data.py` monta a matriz de características usada pelo modelo:

1. Ordena o histórico em ordem cronológica.
2. Calcula Elo Rating e features de forma sem vazamento de dados futuros.
3. Codifica nomes das seleções e classes de resultado.
4. Divide os dados em conjuntos de treino e teste.
5. Disponibiliza os nomes das features e o codificador usado na inferência.

#### Algoritmo

O modelo atual utiliza **XGBoost Classifier** para classificação multiclasse:

* Vitória da seleção da casa.
* Empate.
* Vitória da seleção visitante.

A busca de hiperparâmetros é realizada pelo **Optuna**, com validação cruzada. Os resultados do treinamento incluem:

* Acurácia.
* Precisão macro.
* Recall macro.
* F1-score macro.
* Matriz de confusão.
* Relatório de classificação.
* Importância das features.

A inferência monta as características da partida atual e converte os vetores de probabilidade em porcentagens exibidas pela interface.

### Tecnologias & Dependências

| Biblioteca | Finalidade Técnica |
| :--- | :--- |
| **FastAPI** | Framework da API e documentação OpenAPI. |
| **Uvicorn** | Servidor ASGI para desenvolvimento e execução. |
| **Pandas** | Manipulação e transformação dos datasets. |
| **NumPy** | Operações numéricas e vetorização. |
| **Scikit-learn** | Pré-processamento, métricas e validação cruzada. |
| **XGBoost** | Modelo de classificação baseado em gradient boosting. |
| **Optuna** | Otimização bayesiana dos hiperparâmetros. |
| **Matplotlib / Seaborn** | Gráficos do painel exploratório. |
| **HTTPX** | Consumo assíncrono das APIs externas. |
| **GeoPy** | Cálculo de distância geográfica entre cidades. |
| **Joblib** | Persistência e carregamento do modelo treinado. |

---

<h2 align="center" id="frontend">Frontend</h2>

A interface é construída com **HTML, CSS e JavaScript puro**, sem dependência de framework. Os componentes são separados em arquivos e carregados pela página principal, facilitando manutenção e permitindo renderização dinâmica.

### Estrutura da Interface

```text
frontend/
├── components/
│   ├── header/       # Cabeçalho e título da aplicação
│   ├── tabs/         # Navegação por abas
│   ├── matches/      # Lista de partidas
│   ├── standings/    # Tabela dos grupos
│   ├── results/      # Resultados disponíveis
│   ├── knockout/     # Estrutura da fase eliminatória
│   ├── news/         # Notícias esportivas
│   ├── match_modal/  # Detalhes e análise da partida
│   └── config_modal/ # Configurações da aplicação
├── shared/
│   ├── css/          # Estilos compartilhados
│   └── js/           # Scripts e integrações comuns
├── index.html        # Página principal
└── analytics.html    # Página de análise exploratória
```

### Componentes

* **Cabeçalho:** identifica a aplicação e apresenta a navegação principal.
* **Abas:** alternam entre partidas, tabela, resultados, mata-mata e notícias.
* **Jogos:** renderiza a programação da Copa do Mundo obtida pela API.
* **Tabela:** organiza os grupos e pontuações das seleções.
* **Mata-mata:** apresenta confrontos eliminatórios disponíveis.
* **Notícias:** mostra manchetes públicas agregadas por RSS.
* **Modal da partida:** reúne probabilidades, contexto histórico e curiosidades.
* **Painel analítico:** apresenta resumos do dataset e relatórios do modelo.

### Recursos da Interface

* Layout responsivo para desktop e dispositivos móveis.
* Temas visualmente distintos para cada tipo de informação.
* Consumo das rotas REST da aplicação.
* Estados de carregamento e tratamento de falhas.
* Visualização das probabilidades em barras e gráficos.
* Navegação entre módulos da Copa sem recarregamento completo da página.

---

<h2 align="center" id="configuração--inicialização">Configuração & Inicialização</h2>

### Requisitos

* Python 3.10 ou superior.
* Linux, macOS ou Windows via WSL.
* Conexão com a internet para APIs externas e notícias.

### Execução automatizada

Na raiz do projeto:

```bash
./run.sh
```

O script cria o ambiente virtual em `backend/.venv`, instala as dependências e inicia o servidor FastAPI com recarregamento automático.

### Execução manual

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

No Windows/PowerShell, a ativação do ambiente virtual pode ser feita com:

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Depois da inicialização:

* **Aplicação:** `http://127.0.0.1:8000/`
* **Painel analítico:** `http://127.0.0.1:8000/analytics`
* **Documentação OpenAPI:** `http://127.0.0.1:8000/docs`
* **Documentação alternativa:** `http://127.0.0.1:8000/redoc`

> Na primeira execução, o backend pode carregar o histórico e treinar o modelo XGBoost automaticamente. Esse processo pode levar alguns minutos dependendo dos recursos da máquina.

---

<h2 align="center" id="endpoints-da-api">Endpoints da API</h2>

| Método | Endpoint | Descrição |
| :--- | :--- | :--- |
| `GET` | `/api/dataset/summary` | Retorna um resumo geral do dataset histórico. |
| `GET` | `/api/eda` | Retorna dados e gráficos de análise exploratória. |
| `GET` | `/api/model` | Retorna métricas e informações do modelo treinado. |
| `GET` | `/api/copa2026/jogos` | Lista os jogos disponíveis da Copa de 2026. |
| `GET` | `/api/copa2026/tabela` | Retorna a tabela atual dos grupos. |
| `GET` | `/api/copa2026/news` | Busca notícias esportivas recentes. |
| `GET` | `/api/copa2026/analise/{jogo_id}` | Executa a análise completa de uma partida. |

---

<h2 align="center" id="comandos-úteis">Comandos Úteis</h2>

```bash
# Instalar dependências manualmente
cd backend && pip install -r requirements.txt

# Iniciar o servidor
cd backend && uvicorn app.main:app --reload --port 8000

# Executar o script de inicialização completo
./run.sh

# Verificar todos os endpoints interativamente
# Acesse http://127.0.0.1:8000/docs
```
