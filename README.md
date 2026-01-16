# FinBrain 📈

Aplicativo multiplataforma (Android, iOS, Desktop) para **simulação de investimentos** com análise técnica em tempo real.

## 🚀 Características Principais

### 📊 Busca e Monitoramento
- **Ações B3**: PETR4, VALE3, ITSA4, etc.
- **Criptomoedas**: Bitcoin, Ethereum, etc.
- **Fundos Imobiliários**: VGIR11, BOVA11, etc.
- **Fundos Multimercado**: Diversos ativos
- Sistema de **Favoritos** para fácil acesso
- Search inteligente com autocomplete

### 💰 Simulador de Investimentos
- Simule retornos baseado em **histórico real** dos preços
- Configuração de períodos customizáveis
- Cálculo automático de:
  - **Ganhos/Perdas** em valor e percentual
  - **Dividendos** por ação
  - Cenários comparativos

### 📈 Análise Técnica
- **Indicadores em Tempo Real**:
  - RSI (Relative Strength Index)
  - MACD (Moving Average Convergence Divergence)
  - Bandas de Bollinger
  - Médias Móveis (SMA)
  - Estocástico

### 🎯 Sinais de Compra e Venda
- Sinais consolidados de múltiplos indicadores
- Força do sinal (0-100%)
- Recomendações: BUY, SELL, HOLD

### 🔔 Notificações e Alertas
- Alertas de preço (acima/abaixo de limite)
- Alertas técnicos (RSI, MACD)
- Notificações de notícias relevantes
- Monitoramento contínuo em background

### 📰 Integração com Notícias
- Notícias financeiras em tempo real
- Análise de sentimento
- Relevância de notícias por ativo

## 🛠️ Stack Técnico

### Backend
- **Python 3.11+**
- **FastAPI** (opcional para API REST)
- **SQLAlchemy + SQLite** (banco local)
- **Pandas + NumPy** (análise de dados)

### Frontend Mobile
- **Kivy 2.2** (Python puro, multiplataforma)
- **Dark Mode** otimizado para finanças
- Design responsivo para Android/iOS

### APIs Gratuitas
- **brapi.dev**: Ações B3 (sem limite)
- **CoinGecko**: Criptomoedas (sem limite)
- **yfinance**: Histórico de preços (ilimitado)
- **NewsAPI**: Notícias (100 req/dia)
- **Finnhub**: Dados reais-time (60 req/min)

## 📦 Instalação

### 1. Clonar/Preparar Projeto
```bash
cd FinBrain
```

### 2. Instalar Dependências
```bash
pip install -r requirements.txt
```

### 3. Configurar Variáveis de Ambiente
```bash
# Copiar e editar .env
cp .env .env.local
# Adicionar APIs keys (opcional, algumas funcionam sem chave)
```

### 4. Inicializar Banco de Dados
```bash
python backend/database.py
```

## 🚀 Executando a Aplicação

### Desktop (Windows/Mac/Linux)
```bash
cd mobile
python main.py
```

### Android (via Buildozer)
```bash
# Instalar Buildozer (primeira vez)
pip install buildozer cython

# Buildar APK
buildozer android debug

# Instalar no dispositivo
adb install -r bin/FinBrain-0.1-debug.apk
```

### iOS (Mac requerido)
```bash
buildozer ios debug
```

## 📂 Estrutura do Projeto

```
FinBrain/
├── backend/
│   ├── database.py          # Modelos SQLAlchemy
│   ├── config.py            # Configurações
│   ├── services/
│   │   ├── api_service.py   # Integração com APIs
│   │   ├── analysis_service.py  # Análise técnica
│   │   └── notification_service.py  # Alertas
│   └── main.py              # API REST (FastAPI)
│
├── mobile/
│   ├── main.py              # Aplicação Kivy
│   ├── screens/             # Telas da aplicação
│   │   ├── home_screen.py
│   │   ├── search_screen.py
│   │   ├── simulation_screen.py
│   │   └── favorites_screen.py
│   ├── widgets/             # Componentes customizados
│   │   └── custom_widgets.py
│   └── data/
│       └── finbrain.db      # Banco SQLite local
│
├── requirements.txt
├── .env
└── README.md
```

## 🎨 Tema e Design

### Cores
- **Fundo**: #0f1419 (Escuro)
- **Surface**: #1a1f26 (Cinza escuro)
- **Primária**: #00a8ff (Azul)
- **Positiva**: #10b981 (Verde) - Ganho
- **Negativa**: #ef4444 (Vermelho) - Perda
- **Neutra**: #9aa5b5 (Cinza) - Neutro

### Tipografia
- **Títulos**: Fonts grandes, bold, cor primária
- **Subtítulos**: Fontes menores, cor secundária
- **Body**: Confortável para leitura, branco

## 📊 Telas Principais

### 1. Home (Dashboard)
- Saudação por horário
- Resumo da carteira
- Ativos em alta
- Sinais recentes
- Notícias destaque

### 2. Busca
- Search com autocomplete
- Filtros por tipo (Ações/Cripto/Fundos)
- Ordenação (Relevância/Preço/Variação)
- Cards informativos dos tickers

### 3. Simulador
- Formulário intuitivo de entrada
- Cálculo automático de retornos
- Histórico de simulações
- Comparação de cenários

### 4. Favoritos
- List dos ativos favoritados
- Preços live atualizados
- Quick access

### 5. Alertas
- Alertas ativos e acionados
- Histórico de notificações
- Gerenciamento de alertas

## 🔧 Usando a API de Serviços

### Buscar Tickers
```python
from backend.services.api_service import market_service

# Ações B3
tickers = market_service.search_b3_tickers("petrobrás")

# Criptomoedas
cryptos = market_service.search_crypto_tickers("bitcoin")
```

### Análise Técnica
```python
from backend.services.analysis_service import TechnicalAnalysisService

prices = [100, 102, 101, 103, 105, ...]

# RSI
rsi, signal = TechnicalAnalysisService.calculate_rsi(prices)
print(f"RSI: {rsi} ({signal})")  # RSI: 65.2 (SELL)

# Sinal Consolidado
signal = TechnicalAnalysisService.generate_trading_signal(prices)
print(f"Sinal: {signal['signal']} - Força: {signal['strength']:.0%}")
```

### Simular Investimento
```python
from backend.services.analysis_service import SimulationService

result = SimulationService.simulate_investment(
    ticker="PETR4",
    investment_amount=10000.0,
    entry_price=25.50,
    entry_date="2024-01-01",
    exit_price=30.75,
    exit_date="2026-01-16",
    dividend_per_share=1.50
)

print(f"Retorno: {result['return_percent']:.2f}%")
```

## 🧪 Testes

```bash
# Testar serviço de APIs
python backend/services/api_service.py

# Testar análise técnica
python backend/services/analysis_service.py

# Testar notificações
python backend/services/notification_service.py
```

## 📝 Exemplo de Uso

```python
# 1. Buscar um ativo
tickers = market_service.search_b3_tickers("vale")

# 2. Obter preço atual
price = market_service.get_b3_price("VALE3")

# 3. Histórico de preços
hist = market_service.get_b3_historical_data("VALE3", days=365)

# 4. Análise técnica
signal = TechnicalAnalysisService.generate_trading_signal(hist['close'])

# 5. Simular investimento
sim = SimulationService.simulate_investment(
    ticker="VALE3",
    investment_amount=5000.0,
    entry_price=45.00,
    entry_date="2024-01-01",
    exit_price=55.00,
    exit_date="2026-01-16"
)

print(f"Ganho estimado: R$ {sim['return_amount']:.2f} ({sim['return_percent']:.2f}%)")
```

## ⚠️ Aviso Legal

**FinBrain é um aplicativo de SIMULAÇÃO e EDUCAÇÃO financeira.**

- ❌ NÃO faz transações reais
- ❌ NÃO tem suporte a brokers reais
- ✅ Use APENAS para aprender análise técnica
- ✅ Use APENAS para treinar estratégias

**Disclaimer**: Simulações passadas não garantem resultados futuros. Sempre consulte um assessor financeiro antes de investir.

## 🤝 Contribuindo

Sugestões e melhorias são bem-vindas! Por favor, abra uma issue ou pull request.

## 📄 Licença

MIT License - Veja LICENSE.md para detalhes

## 📞 Suporte

Para dúvidas ou problemas:
- 📧 Email: support@finbrain.com
- 💬 Issues: GitHub Issues
- 📱 Telegram: @finbrain_support

---

**Made with ❤️ by FinBrain Team**
