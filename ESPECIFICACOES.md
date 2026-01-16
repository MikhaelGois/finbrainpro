# 🔧 Especificações Técnicas - FinBrain

## Stack Tecnológico

### Frontend
- **Kivy 2.2.1** - Framework Python para UI multiplataforma
  - Android (via Buildozer)
  - iOS (via Buildozer + Xcode)
  - Desktop (Windows, Mac, Linux)
- **Python 3.11+** - Linguagem de programação
- **CustomTkinter** - Widgets customizados (alternativa)

### Backend
- **Python 3.11+**
- **FastAPI** - Framework web (opcional para API REST)
- **SQLAlchemy 2.0+** - ORM para banco de dados
- **Pandas + NumPy** - Análise de dados
- **Matplotlib** - Gráficos (opcional)

### Banco de Dados
- **SQLite** - Banco local (sem servidor)
- **Estrutura relacional** com índices otimizados
- Suporta 10+ tickers por usuário
- **30 dias de retenção** de histórico

### APIs Externas (Gratuitas)

#### B3 / Ações Brasileiras
- **brapi.dev**
  - Limite: Sem limite rigoroso
  - Autenticação: Sem chave necessária (começo)
  - Dados: Ações, ETFs, fundos B3
  - Latência: ~500ms

#### Criptomoedas
- **CoinGecko**
  - Limite: Ilimitado
  - Autenticação: Sem chave necessária
  - Dados: 10k+ criptos, histórico
  - Latência: ~800ms

#### Histórico de Preços
- **yfinance** (Yahoo Finance)
  - Limite: Ilimitado
  - Dados: B3, Cripto, Forex, Índices
  - Latência: ~1s por requisição

#### Notícias
- **NewsAPI** (opcional)
  - Limite: 100 req/dia (free)
  - Dados: Notícias em português
  
- **Finnhub** (opcional)
  - Limite: 60 req/min (free)
  - Dados: Notícias, calendário econômico

---

## Arquitetura de Dados

### Banco de Dados SQLite

```
finbrain.db (10MB)
├── tickers (1k registros)
├── price_history (500k registros)
├── favorites (100 registros)
├── simulations (1k registros)
├── simulation_trades (5k registros)
├── alerts (500 registros)
├── news_cache (10k registros)
├── technical_indicators (50k registros)
├── signals (5k registros)
└── user_settings (1 registro)
```

### Tamanho Típico
- Vazio: ~1MB
- Com 1 ano de histórico: ~50MB
- Com 5 anos: ~200MB

### Compressão de Histórico
- Daily (padrão): ~200 bytes/dia/ticker
- Weekly: ~50 bytes/semana/ticker (após 1 ano)

---

## Performance

### Tempos de Resposta

| Operação | Tempo | Cache |
|----------|-------|-------|
| Buscar ticker | 400-800ms | 1 hora |
| Obter preço atual | 200-500ms | 5 min |
| Histórico 365d | 1-2s | 1 hora |
| Análise técnica | 100-300ms | - |
| Simular investimento | 50-100ms | - |
| Search texto | 10-50ms | RAM |

### Otimizações
- Índices em `ticker_id`, `date`, `created_at`
- Cache de preços em memória (5 min)
- Lazy loading de histórico
- Paginação de resultados (20 itens)

---

## Segurança

### Dados Locais
- ✅ Sem envio de dados pessoais
- ✅ Tudo em SQLite local
- ✅ Criptografia opcional (AES-256)

### APIs Externas
- ✅ HTTPS em todas as conexões
- ✅ Rate limiting interno
- ⚠️ NewsAPI e Finnhub precisam de chaves (gratuitas)

### Autenticação
- 🔒 Suporta login futuro (com backend)
- 🔒 PIN/Biometria (Android/iOS)
- 🔒 Criptografia de dados locais

---

## Escalabilidade

### Atualmente Suporta
- ✅ 1k+ tickers monitorados
- ✅ 365 dias de histórico
- ✅ 10 alertas simultâneos
- ✅ 100 simulações salvas
- ✅ 1 usuário local

### Futuro (Com Backend)
- ✅ Múltiplos usuários
- ✅ Sincronização cloud
- ✅ Notificações push
- ✅ Trading real integrado

---

## Requisitos de Sistema

### Mínimo
- **Android**: 5.0+ (API 21), 100MB RAM
- **iOS**: 12.0+, 100MB RAM
- **Desktop**: Windows 7+, Mac 10.12+, Linux Ubuntu 16.04+
- **Espaço**: 200MB livre

### Recomendado
- **Android**: 8.0+ (API 26), 500MB RAM
- **iOS**: 13.0+, 500MB RAM
- **Desktop**: Windows 10+, Macbook M1+, Linux Ubuntu 20.04+
- **Internet**: 2G+ contínua

### Conexão
- Mínima: 50Kbps (basicamente funciona)
- Ótima: 4G+ (atualizações em tempo real)
- WiFi recomendada para download de histórico

---

## Build para Mobile

### Android (APK)
```bash
# Requisitos
pip install buildozer cython

# Build debug
buildozer android debug

# Resultado
# bin/FinBrain-0.1-debug.apk (~40MB)

# Deploy
adb install -r bin/FinBrain-0.1-debug.apk
```

### iOS (IPA)
```bash
# Requisitos (Mac apenas)
pip install buildozer

# Build
buildozer ios debug

# Deploy via Xcode
# bin/FinBrain/build/FinBrain.xcodeproj
```

---

## Monitoramento

### Logs
- Local: `~/.finbrain/logs/` (futuro)
- Verbosity: DEBUG, INFO, WARNING, ERROR
- Rotação: 10MB ou 7 dias

### Métricas
- Requisições API por hora
- Tempo de resposta por operação
- Taxa de erro
- Uso de memória

### Health Check
```python
GET /health
{
  "status": "OK",
  "timestamp": "2026-01-16T10:30:00Z",
  "db": "OK",
  "apis": {
    "brapi": "OK",
    "coingecko": "OK",
    "yfinance": "OK"
  }
}
```

---

## Configuração Avançada

### Variáveis de Ambiente (.env)
```
# Backend
ENVIRONMENT=production
DEBUG=False
BACKEND_URL=https://api.finbrain.io
BACKEND_PORT=8000

# APIs Keys (se usar backends pagos)
BRAPI_API_KEY=seu_token
NEWSAPI_KEY=sua_chave
FINNHUB_API_KEY=sua_chave

# Database
DATABASE_URL=sqlite:///finbrain.db

# Cache
CACHE_DURATION=3600  # segundos
UPDATE_FREQUENCY=300  # 5 min

# Indicadores
RSI_PERIOD=14
MACD_FAST=12
MACD_SLOW=26
BB_PERIOD=20

# UI
THEME=dark
LANGUAGE=pt_BR
```

---

## Testes Automatizados

### Teste Unitário
```bash
python -m pytest backend/tests/ -v
```

### Teste de Integração
```bash
python test_finbrain.py
```

### Teste de Carga
```bash
# Simular 100 requisições simultâneas
ab -n 100 -c 10 http://localhost:8000/api/health
```

---

## Troubleshooting Técnico

### Problema: "SQLite database is locked"
**Solução**: Fechar todas as instâncias da app
```bash
lsof | grep finbrain.db  # Listar processos
kill -9 PID  # Matar processo
```

### Problema: "Too many requests" das APIs
**Solução**: Aumentar cache duration
```python
# Em config.py
CACHE_DURATION = 7200  # 2 horas em vez de 1
```

### Problema: Kivy não inicia no Docker
**Solução**: Usar Xvfb virtual display
```bash
xvfb-run -a python mobile/main.py
```

### Problema: Histórico muito grande
**Solução**: Arquivar dados antigos
```python
# Mover para arquivo local
db.compress_history(days=365)
```

---

## Roadmap Futuro

### V1.2 (Fevereiro 2026)
- [ ] API REST com FastAPI
- [ ] Autenticação via email/senha
- [ ] Sincronização cloud
- [ ] Notificações push

### V1.5 (Março 2026)
- [ ] Análise de portfólio
- [ ] Backtesting de estratégias
- [ ] Integração com broker real
- [ ] Charts interativas

### V2.0 (Q2 2026)
- [ ] Web app com React
- [ ] Multi-usuário
- [ ] Machine learning para sinais
- [ ] Trading automático (paper trading)

---

## Contato Técnico

Para questões técnicas:
- 📧 tech@finbrain.io
- 💻 GitHub: github.com/finbrain/finbrain
- 📖 Docs: docs.finbrain.io

---

**Mantido com ❤️ pelo time FinBrain**
