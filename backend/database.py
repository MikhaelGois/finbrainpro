"""
Configuração do banco de dados SQLite com SQLAlchemy
"""
from sqlalchemy import create_engine, Column, Integer, String, Float, Date, DateTime, Boolean, ForeignKey, Index, JSON, Text
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from sqlalchemy.sql import func
from datetime import datetime
import os

# Caminho do banco de dados
DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'mobile', 'data', 'finbrain.db')
DATABASE_URL = f"sqlite:///{DB_PATH}"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=False,
    pool_pre_ping=True
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class Ticker(Base):
    """Modelo para Tickers (Ações, Criptomoedas, Fundos)"""
    __tablename__ = 'tickers'

    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String, unique=True, nullable=False, index=True)
    name = Column(String, nullable=False)
    type = Column(String, nullable=False)  # 'stock', 'crypto', 'fund', 'reit', 'etf'
    exchange = Column(String, default='B3')  # B3, CRYPTO, etc
    sector = Column(String, index=True)  # Setor principal (ex: Financeiro, Petróleo, etc)
    subsector = Column(String)  # Subsetor (ex: Bancos, Exploração, etc)
    category = Column(String)  # Categoria de capitalização: SMALL_CAP, MID_CAP, LARGE_CAP
    market_cap = Column(Float)  # Capitalização de mercado em R$
    logo_url = Column(String)
    current_price = Column(Float, default=0.0)
    change_24h = Column(Float, default=0.0)
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        Index('idx_symbol_type', 'symbol', 'type'),
        Index('idx_exchange', 'exchange'),
        Index('idx_sector', 'sector'),
        Index('idx_category', 'category'),
    )


class PriceHistory(Base):
    """Histórico de preços dos tickers"""
    __tablename__ = 'price_history'

    id = Column(Integer, primary_key=True, index=True)
    ticker_id = Column(Integer, ForeignKey('tickers.id', ondelete='CASCADE'), nullable=False)
    date = Column(Date, nullable=False)
    open = Column(Float)
    high = Column(Float)
    low = Column(Float)
    close = Column(Float)
    volume = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        Index('idx_ticker_date', 'ticker_id', 'date'),
    )


class Favorite(Base):
    """Tickers favoritados pelo usuário"""
    __tablename__ = 'favorites'

    id = Column(Integer, primary_key=True, index=True)
    ticker_id = Column(Integer, ForeignKey('tickers.id', ondelete='CASCADE'), nullable=False)
    user_id = Column(String, default='local_user')
    added_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        Index('idx_user_ticker', 'user_id', 'ticker_id'),
    )


class Simulation(Base):
    """Simulações de investimento salvas"""
    __tablename__ = 'simulations'

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, default='local_user')
    name = Column(String, nullable=False)
    description = Column(Text)
    initial_capital = Column(Float, nullable=False)
    current_total = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        Index('idx_user_sim', 'user_id', 'created_at'),
    )


class SimulationTrade(Base):
    """Trades dentro de uma simulação"""
    __tablename__ = 'simulation_trades'

    id = Column(Integer, primary_key=True, index=True)
    simulation_id = Column(Integer, ForeignKey('simulations.id', ondelete='CASCADE'), nullable=False)
    ticker_id = Column(Integer, ForeignKey('tickers.id'), nullable=False)
    quantity = Column(Float, nullable=False)
    entry_price = Column(Float, nullable=False)
    entry_date = Column(Date, nullable=False)
    exit_price = Column(Float)
    exit_date = Column(Date)
    profit_loss = Column(Float)
    profit_loss_percent = Column(Float)
    status = Column(String, default='open')  # 'open', 'closed'
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        Index('idx_sim_ticker', 'simulation_id', 'ticker_id'),
    )


class Alert(Base):
    """Alertas e monitoramento de ativos"""
    __tablename__ = 'alerts'

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, default='local_user')
    ticker_id = Column(Integer, ForeignKey('tickers.id', ondelete='CASCADE'), nullable=False)
    alert_type = Column(String, nullable=False)  # 'price', 'rsi', 'ma', 'news'
    condition = Column(String, nullable=False)  # ex: "price > 100"
    target_value = Column(Float)
    is_active = Column(Boolean, default=True)
    triggered = Column(Boolean, default=False)
    triggered_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        Index('idx_user_alert', 'user_id', 'is_active'),
        Index('idx_ticker_alert', 'ticker_id', 'is_active'),
    )


class NewsCache(Base):
    """Cache de notícias financeiras"""
    __tablename__ = 'news_cache'

    id = Column(Integer, primary_key=True, index=True)
    ticker_id = Column(Integer, ForeignKey('tickers.id', ondelete='SET NULL'))
    title = Column(String, nullable=False)
    description = Column(Text)
    url = Column(String, unique=True)
    source = Column(String)
    published_at = Column(DateTime)
    relevance_score = Column(Float, default=0.0)  # 0-1
    cached_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        Index('idx_ticker_news', 'ticker_id', 'published_at'),
        Index('idx_cached_time', 'cached_at'),
    )


class TechnicalIndicator(Base):
    """Indicadores técnicos calculados (cache)"""
    __tablename__ = 'technical_indicators'

    id = Column(Integer, primary_key=True, index=True)
    ticker_id = Column(Integer, ForeignKey('tickers.id', ondelete='CASCADE'), nullable=False)
    date = Column(Date, nullable=False)
    sma_20 = Column(Float)
    sma_50 = Column(Float)
    sma_200 = Column(Float)
    rsi_14 = Column(Float)
    macd = Column(Float)
    signal_line = Column(Float)
    histogram = Column(Float)
    bollinger_upper = Column(Float)
    bollinger_middle = Column(Float)
    bollinger_lower = Column(Float)
    buy_signal = Column(Boolean, default=False)
    sell_signal = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        Index('idx_ticker_indicator', 'ticker_id', 'date'),
    )


class Signal(Base):
    """Sinais de compra e venda gerados"""
    __tablename__ = 'signals'

    id = Column(Integer, primary_key=True, index=True)
    ticker_id = Column(Integer, ForeignKey('tickers.id'), nullable=False)
    signal_type = Column(String, nullable=False)  # 'BUY', 'SELL'
    indicator = Column(String, nullable=False)  # 'RSI', 'MACD', 'MA', etc
    strength = Column(Float)  # 0-1 (força do sinal)
    price = Column(Float)
    reason = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        Index('idx_ticker_signal', 'ticker_id', 'signal_type'),
        Index('idx_signal_time', 'created_at'),
    )


class UserSettings(Base):
    """Configurações do usuário"""
    __tablename__ = 'user_settings'

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, unique=True, default='local_user')
    dark_mode = Column(Boolean, default=True)
    currency = Column(String, default='BRL')
    notification_enabled = Column(Boolean, default=True)
    update_frequency = Column(Integer, default=300)  # segundos
    default_capital = Column(Float, default=10000.0)
    settings_json = Column(JSON)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


def init_db():
    """Inicializa o banco de dados"""
    Base.metadata.create_all(bind=engine)
    print(f"✅ Banco de dados inicializado em: {DB_PATH}")


def get_db():
    """Retorna uma sessão do banco de dados"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
