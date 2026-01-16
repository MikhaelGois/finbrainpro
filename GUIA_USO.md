# 🚀 Guia Rápido de Uso - FinBrain

## Iniciar a Aplicação

### Desktop (Windows/Mac/Linux)
```bash
cd mobile
python main.py
```

A aplicação abrirá em uma janela com 5 abas principais:
1. **Home** - Dashboard com resumo
2. **Busca** - Procurar tickers
3. **Simular** - Simulador de investimentos
4. **Favoritos** - Ativos favoritados
5. **Alertas** - Notificações e alertas

---

## 📱 Como Usar Cada Tela

### 1️⃣ Home (Dashboard)
- **Saudação personalizada** por horário
- **Resumo da carteira**: Capital investido, valor atual, retorno
- **Ativos em alta**: Top 3 com maior valorização
- **Sinais recentes**: Últimas recomendações de compra/venda
- **Notícias destaque**: Principais notícias financeiras

### 2️⃣ Busca de Tickers
- **Search bar**: Digite parte do nome ou símbolo
  - Ex: `PETR4`, `VALE`, `BTC`, `BOVA`
- **Filtros**:
  - Tipo: Todos, Ações, Criptos, Fundos, ETFs
  - Ordenar: Relevância, Preço, Variação, Favoritos
- **Card do Ticker**: Mostra
  - Símbolo e nome
  - Preço atual
  - Variação % (verde/vermelho)
  - ⭐ Botão favoritar

### 3️⃣ Simulador de Investimentos
1. **Preencha o formulário**:
   - Capital Inicial: Ex `10000`
   - Ticker: Ex `PETR4`
   - Preço Entrada: Ex `25.50`
   - Preço Saída: Ex `30.75`
   - Dividendos: Ex `1.50` (por ação)

2. **Clique "Simular"**
3. **Veja o resultado**:
   - Quantidade de ações
   - Valor de saída
   - Dividendos recebidos
   - Retorno em R$ e %

4. **Simulações Salvas**: List com históricos anteriores

### 4️⃣ Favoritos
- Lista de todos os ativos que você favoritou
- Preços live atualizados
- Clique para ver detalhes
- ⭐ para remover dos favoritos

### 5️⃣ Alertas & Notificações
**Alertas Ativos (5)**:
- 🚨 Preço: Quando atingir R$ 30.00
- 📈 RSI: Quando RSI < 30 (Sobrevenda)
- 📊 MACD: Cruzamento MACD
- 📰 Notícia: Notícia importante
- 🎯 Sinal: Sinal de COMPRA

**Notificações Recentes**:
- 🟢 Sinais de COMPRA com força
- 📈 Notícias importantes
- 🚨 Alertas acionados

---

## 🔧 Usar Programaticamente (Backend)

### Buscar Tickers
```python
from backend.services.api_service import market_service

# Ações B3
ações = market_service.search_b3_tickers("petrobrás")
for ação in ações:
    print(f"{ação['symbol']}: {ação['name']}")

# Criptomoedas
cryptos = market_service.search_crypto_tickers("bitcoin")
```

### Obter Preços Atuais
```python
# Preço B3
petr4 = market_service.get_b3_price("PETR4")
print(f"PETR4: R$ {petr4['current_price']:.2f} ({petr4['change_24h']:+.2f}%)")

# Preço Cripto
btc = market_service.get_crypto_price("bitcoin")
print(f"BTC: R$ {btc['current_price']:.2f}")
```

### Histórico de Preços
```python
# Ações B3 (últimos 365 dias)
hist_b3 = market_service.get_b3_historical_data("PETR4", days=365)
print(hist_b3.tail())  # Últimas linhas

# Criptomoedas (últimos 30 dias)
hist_crypto = market_service.get_crypto_historical_data("bitcoin", days=30)
```

### Análise Técnica
```python
from backend.services.analysis_service import TechnicalAnalysisService

prices = [100, 102, 101, 103, 105, 104, 106, 108, ...]

# RSI
rsi, signal = TechnicalAnalysisService.calculate_rsi(prices)
print(f"RSI: {rsi:.2f} → {signal}")  # RSI > 70 = SELL, < 30 = BUY

# MACD
macd = TechnicalAnalysisService.calculate_macd(prices)
print(f"MACD: {macd['macd']:.4f} (Signal: {macd['signal_line']:.4f})")

# Bandas de Bollinger
bb = TechnicalAnalysisService.calculate_bollinger_bands(prices)
print(f"Bollinger: {bb['lower']:.2f} - {bb['middle']:.2f} - {bb['upper']:.2f}")

# Sinal Consolidado (melhor!)
signal = TechnicalAnalysisService.generate_trading_signal(prices)
print(f"Recomendação: {signal['signal']}")
print(f"Força: {signal['strength']:.0%}")
print(f"Votos: {signal['buy_votes']} COMPRA, {signal['sell_votes']} VENDA")
```

### Simular Investimento
```python
from backend.services.analysis_service import SimulationService

resultado = SimulationService.simulate_investment(
    ticker="PETR4",
    investment_amount=10000.0,
    entry_price=25.50,
    entry_date="2024-01-01",
    exit_price=30.75,
    exit_date="2026-01-16",
    dividend_per_share=1.50
)

print(f"Investimento: R$ {resultado['investment_amount']:.2f}")
print(f"Ações: {resultado['shares']:.2f}")
print(f"Valor Saída: R$ {resultado['exit_value']:.2f}")
print(f"Dividendos: R$ {resultado['dividends']:.2f}")
print(f"Retorno: {resultado['return_percent']:.2f}%")
print(f"Status: {resultado['status']}")
```

### Alertas e Notificações
```python
from backend.services.notification_service import notification_service

# Criar alerta de preço
alert = notification_service.create_price_alert(
    ticker_id=1,
    target_price=100.0,
    alert_type="above"  # 'above' ou 'below'
)

# Criar alerta técnico
alert_rsi = notification_service.create_technical_alert(
    ticker_id=1,
    indicator="rsi",
    condition="rsi > 70",
    target_value=70.0
)

# Verificar alerta
notif = notification_service.check_price_alert(alert['id'], 101.5)  # Acionado!

# Sinal de compra/venda
notif_signal = notification_service.check_signal_alert(
    ticker_id=1,
    signal="BUY",
    strength=0.85,
    price=98.50
)

# Ver notificações
notificacoes = notification_service.get_notifications(limit=10)
print(f"Notificações não lidas: {len(notification_service.get_unread_notifications())}")

# Resumo de monitoramento
summary = notification_service.create_monitoring_summary()
print(summary['summary'])
```

---

## 📊 Entender os Indicadores

### RSI (Relative Strength Index)
- **0-30**: Sobrevenda → 🟢 COMPRA
- **30-70**: Neutro → ⚪ HOLD
- **70-100**: Sobrecompra → 🔴 VENDA

### MACD (Moving Average Convergence Divergence)
- Linha MACD acima de Signal → 🟢 COMPRA
- Linha MACD abaixo de Signal → 🔴 VENDA
- Histograma positivo e crescente → 🟢 Força de compra

### Bandas de Bollinger
- Preço acima da banda superior → 🔴 Possível VENDA
- Preço abaixo da banda inferior → 🟢 Possível COMPRA
- Preço no meio → ⚪ Neutro

### Médias Móveis (SMA)
- Preço acima de SMA200 → 🟢 Tendência de alta
- Preço abaixo de SMA200 → 🔴 Tendência de baixa
- SMA20 cruzando SMA50 → Sinal importante

---

## 🎨 Entender as Cores

| Cor | Significado | Exemplo |
|-----|-------------|---------|
| 🟢 Verde | Ganho/COMPRA | +5.2% ou BUY |
| 🔴 Vermelho | Perda/VENDA | -2.1% ou SELL |
| 🔵 Azul | Primária/Info | Títulos e destaque |
| ⚪ Cinza | Neutro/Secundário | Subtítulos, HOLD |

---

## 📝 Exemplos de Simulação

### Exemplo 1: Ação Que Subiu
```
Capital Inicial: R$ 10.000
Ticker: PETR4
Entrada: R$ 25.50
Saída: R$ 30.75
Dividendos: R$ 1.50/ação

Resultado:
- Ações: 392.16
- Valor Final: R$ 12.061
- Dividendos: R$ 588
- RETORNO: +26.47% 🟢
```

### Exemplo 2: Criptodaytrade
```
Capital: R$ 5.000
Ticker: BTC
Entrada: R$ 115.000
Saída: R$ 135.000

Resultado:
- Ações: 0.0435
- Valor Final: R$ 5.870
- RETORNO: +17.40% 🟢
```

### Exemplo 3: Fundo Que Caiu
```
Capital: R$ 8.000
Ticker: BOVA11
Entrada: R$ 100
Saída: R$ 95

Resultado:
- Ações: 80
- Valor Final: R$ 7.600
- RETORNO: -5.00% 🔴
```

---

## ⚠️ Dicas Importantes

✅ **Faça**:
- Simule diferentes cenários
- Monitore múltiplos ativos
- Use alertas para não perder oportunidades
- Estude os indicadores técnicos
- Baseie decisões em análise

❌ **Não Faça**:
- Tome decisões apenas por gráficos
- Invista tudo em um único ativo
- Ignore notícias importantes
- Trade com emoção
- Ignore gerenciamento de risco

---

## 🆘 Troubleshooting

### "Erro ao conectar com APIs"
- Verifique sua conexão com internet
- Tente novamente em alguns minutos
- Algumas APIs têm limite de requisições

### "Banco de dados não encontrado"
```bash
python backend/database.py  # Reinicializar BD
```

### "Kivy não inicia"
```bash
pip install --upgrade kivy
python mobile/main.py
```

### "Módulo não encontrado"
```bash
pip install -r requirements.txt  # Reinstalar dependências
```

---

## 📞 Próximos Passos

1. **Explore as APIs**: Use o `test_finbrain.py` como exemplo
2. **Crie alertas personalizados**: Monitore seus ativos favoritos
3. **Simule estratégias**: Teste diferentes combinações
4. **Compartilhe**: Mostre para amigos interessados em investimentos

---

**FinBrain - Seu Simulador de Investimentos Inteligente** 📈💡
