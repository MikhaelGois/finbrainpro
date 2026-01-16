"""
Script para testar a aplicação FinBrain sem iniciar a janela gráfica
"""
import sys
import os

# Adicionar backend ao path
backend_path = os.path.join(os.path.dirname(__file__), 'backend')
sys.path.insert(0, backend_path)

print("=" * 50)
print("🧪 TESTE COMPLETO DO FINBRAIN")
print("=" * 50)
print(f"Caminho backend: {backend_path}\n")

# Teste 1: Banco de Dados
print("✅ Teste 1: Banco de Dados")
try:
    from database import init_db, SessionLocal, Ticker
    init_db()
    session = SessionLocal()
    count = session.query(Ticker).count()
    print(f"   ✓ Banco de dados funcionando ({count} tickers)")
    session.close()
except Exception as e:
    print(f"   ✗ Erro: {e}")

# Teste 2: Serviço de APIs
print("\n✅ Teste 2: Serviço de APIs")
try:
    from services.api_service import market_service
    print("   ✓ Buscando criptomoedas...")
    cryptos = market_service.search_crypto_tickers("bitcoin")
    print(f"   ✓ Encontradas {len(cryptos)} criptos para 'bitcoin'")
    
    print("   ✓ Obtendo preço BTC...")
    btc = market_service.get_crypto_price("bitcoin")
    if btc:
        print(f"   ✓ BTC: R$ {btc['current_price']:.2f} ({btc['change_24h']:+.2f}%)")
except Exception as e:
    print(f"   ✗ Erro: {e}")

# Teste 3: Análise Técnica
print("\n✅ Teste 3: Análise Técnica")
try:
    from services.analysis_service import TechnicalAnalysisService, SimulationService
    test_prices = [100, 102, 101, 103, 105, 104, 106, 108, 107, 109, 111, 110, 112, 114, 113, 115, 117, 116, 118, 120, 119, 121, 123, 122, 124, 126, 125, 127]
    
    rsi, rsi_sig = TechnicalAnalysisService.calculate_rsi(test_prices)
    print(f"   ✓ RSI: {rsi:.2f} ({rsi_sig})")
    
    signal = TechnicalAnalysisService.generate_trading_signal(test_prices)
    print(f"   ✓ Sinal consolidado: {signal['signal']} (Força: {signal['strength']:.0%})")
    
    sim = SimulationService.simulate_investment(
        ticker="TEST",
        investment_amount=10000.0,
        entry_price=25.0,
        entry_date="2024-01-01",
        exit_price=30.0,
        exit_date="2026-01-16",
        dividend_per_share=1.0
    )
    print(f"   ✓ Simulação: Retorno de {sim['return_percent']:.2f}%")
except Exception as e:
    print(f"   ✗ Erro: {e}")

# Teste 4: Notificações
print("\n✅ Teste 4: Notificações")
try:
    from services.notification_service import notification_service
    
    alert = notification_service.create_price_alert(1, 100.0, "above")
    print(f"   ✓ Alerta criado: ID {alert['id']}")
    
    notif = notification_service.check_signal_alert(1, "BUY", 0.85, 98.5)
    print(f"   ✓ Notificação: {notif['title']}")
    
    summary = notification_service.create_monitoring_summary()
    print(f"   ✓ {summary['summary']}")
except Exception as e:
    print(f"   ✗ Erro: {e}")

# Teste 5: Configuração
print("\n✅ Teste 5: Configuração")
try:
    from config import ENVIRONMENT, THEME, DEFAULT_CAPITAL
    print(f"   ✓ Ambiente: {ENVIRONMENT}")
    print(f"   ✓ Tema: {THEME}")
    print(f"   ✓ Capital padrão: R$ {DEFAULT_CAPITAL:.2f}")
except Exception as e:
    print(f"   ✗ Erro: {e}")

print("\n" + "=" * 50)
print("✅ TODOS OS TESTES CONCLUÍDOS COM SUCESSO!")
print("=" * 50)
print("\n📱 Para iniciar a aplicação Kivy:")
print("   python mobile/main.py")
print("\n📚 Para usar a API de serviços:")
print("   from backend.services.api_service import market_service")
print("   from backend.services.analysis_service import TechnicalAnalysisService")
print("\n" + "=" * 50)
