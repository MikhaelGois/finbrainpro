"""
Configurações da aplicação FinBrain
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Ambiente
ENVIRONMENT = os.getenv('ENVIRONMENT', 'development')
DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'

# Banco de dados
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./finbrain.db')

# Backend
BACKEND_URL = os.getenv('BACKEND_URL', 'http://localhost:8000')
BACKEND_PORT = int(os.getenv('BACKEND_PORT', '8000'))

# APIs (Free/Opensource)
BRAPI_API_KEY = os.getenv('BRAPI_API_KEY', '')  # brapi.dev - sem chave necessária
NEWSAPI_KEY = os.getenv('NEWSAPI_KEY', '')  # NewsAPI - 100 req/dia
FINNHUB_API_KEY = os.getenv('FINNHUB_API_KEY', '')  # Finnhub - 60 req/min

# Market Data
UPDATE_FREQUENCY = int(os.getenv('UPDATE_FREQUENCY', '300'))  # 5 minutos
CACHE_DURATION = int(os.getenv('CACHE_DURATION', '3600'))  # 1 hora

# UI
THEME = os.getenv('THEME', 'dark')
LANGUAGE = os.getenv('LANGUAGE', 'pt_BR')

# Logging
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

# Defaults para simulador
DEFAULT_CAPITAL = 10000.0
DEFAULT_CURRENCY = 'BRL'

# Indicadores técnicos
RSI_PERIOD = 14
MACD_FAST = 12
MACD_SLOW = 26
MACD_SIGNAL = 9
BB_PERIOD = 20
BB_STD_DEV = 2.0
SMA_FAST = 20
SMA_SLOW = 200

# Sinais de trading
SIGNAL_STRENGTH_THRESHOLD = 0.6  # 60% de força mínima para sinal

# Alertas
MAX_ALERTS_PER_USER = 10
ALERT_CHECK_INTERVAL = 300  # 5 minutos
NOTIFICATION_RETENTION_DAYS = 30

print(f"""
╔═══════════════════════════════════════╗
║        FinBrain - Configurações       ║
╠═══════════════════════════════════════╣
║ Ambiente: {ENVIRONMENT:^27} ║
║ Debug: {str(DEBUG):^32} ║
║ Tema: {THEME:^34} ║
║ Idioma: {LANGUAGE:^32} ║
╚═══════════════════════════════════════╝
""")
