"""
Serviço de integração com APIs de dados financeiros
B3 via brapi.dev, CoinGecko para cripto, NewsAPI para notícias
"""
import requests
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import asyncio
import aiohttp
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MarketDataService:
    """Serviço centralizado de dados de mercado"""

    # URLs das APIs
    BRAPI_BASE_URL = "https://brapi.dev/api"
    COINGECKO_BASE_URL = "https://api.coingecko.com/api/v3"
    NEWSAPI_BASE_URL = "https://newsapi.org/v2"
    FINNHUB_BASE_URL = "https://finnhub.io/api/v1"

    def __init__(self):
        self.session = None
        self.brapi_key = ""  # brapi.dev permite sem chave
        self.newsapi_key = ""  # Deve ser preenchido no .env
        self.finnhub_key = ""  # Deve ser preenchido no .env

    async def init_session(self):
        """Inicializa sessão HTTP assíncrona"""
        if self.session is None:
            self.session = aiohttp.ClientSession()

    async def close_session(self):
        """Fecha sessão HTTP"""
        if self.session:
            await self.session.close()

    # ==================== B3 (Bovespa) ====================

    def search_b3_tickers(self, query: str) -> List[Dict]:
        """
        Busca tickers na B3 (ações, ETFs, fundos)
        """
        try:
            # Usando brapi.dev para buscar ações
            response = requests.get(
                f"{self.BRAPI_BASE_URL}/quote/search",
                params={"q": query, "type": "stock"},
                timeout=10
            )
            response.raise_for_status()
            data = response.json()

            results = []
            if data.get("stocks"):
                for stock in data["stocks"][:10]:  # Limita a 10 resultados
                    results.append({
                        "symbol": stock.get("stock"),
                        "name": stock.get("name", ""),
                        "type": "acao",
                        "exchange": "B3",
                        "logo_url": stock.get("logo")
                    })

            logger.info(f"✅ Encontrados {len(results)} tickers para '{query}'")
            return results

        except Exception as e:
            logger.error(f"❌ Erro ao buscar tickers B3: {e}")
            return []

    def get_b3_price(self, symbol: str) -> Optional[Dict]:
        """
        Obtém preço atual de um ticker B3
        """
        try:
            # Adiciona .SA para símbolos brasileiros se necessário
            if not symbol.endswith('.SA'):
                symbol_full = f"{symbol}.SA"
            else:
                symbol_full = symbol

            response = requests.get(
                f"{self.BRAPI_BASE_URL}/quote/{symbol}",
                timeout=10
            )
            response.raise_for_status()
            data = response.json()

            if data.get("results"):
                result = data["results"][0]
                return {
                    "symbol": result.get("symbol"),
                    "name": result.get("name", ""),
                    "current_price": result.get("regularMarketPrice"),
                    "change_24h": result.get("regularMarketChangePercent", 0),
                    "high": result.get("regularMarketDayHigh"),
                    "low": result.get("regularMarketDayLow"),
                    "volume": result.get("regularMarketVolume"),
                    "timestamp": datetime.now().isoformat()
                }

        except Exception as e:
            logger.error(f"❌ Erro ao buscar preço B3 {symbol}: {e}")
            return None

    def get_b3_historical_data(self, symbol: str, start_date: str = None, end_date: str = None, interval: str = "1d") -> pd.DataFrame:
        """
        Obtém dados históricos de um ticker B3 usando yfinance
        """
        try:
            if not symbol.endswith('.SA'):
                symbol = f"{symbol}.SA"

            if start_date is None:
                start_date = (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')
            if end_date is None:
                end_date = datetime.now().strftime('%Y-%m-%d')

            data = yf.download(
                symbol,
                start=start_date,
                end=end_date,
                interval=interval,
                progress=False,
                timeout=30
            )

            logger.info(f"✅ Histórico de {len(data)} candles obtido para {symbol}")
            return data

        except Exception as e:
            logger.error(f"❌ Erro ao buscar histórico B3 {symbol}: {e}")
            return pd.DataFrame()

    # ==================== Criptomoedas (CoinGecko) ====================

    def search_crypto_tickers(self, query: str) -> List[Dict]:
        """
        Busca criptomoedas usando CoinGecko (sem limite de requisições)
        """
        try:
            response = requests.get(
                f"{self.COINGECKO_BASE_URL}/search",
                params={"query": query},
                timeout=10
            )
            response.raise_for_status()
            data = response.json()

            results = []
            if data.get("coins"):
                for coin in data["coins"][:10]:
                    results.append({
                        "symbol": coin.get("symbol", "").upper(),
                        "name": coin.get("name", ""),
                        "type": "cripto",
                        "exchange": "CRYPTO",
                        "logo_url": coin.get("large")
                    })

            logger.info(f"✅ Encontradas {len(results)} criptos para '{query}'")
            return results

        except Exception as e:
            logger.error(f"❌ Erro ao buscar criptomoedas: {e}")
            return []

    def get_crypto_price(self, symbol: str) -> Optional[Dict]:
        """
        Obtém preço atual de uma criptomoeda em BRL
        """
        try:
            response = requests.get(
                f"{self.COINGECKO_BASE_URL}/coins/{symbol.lower()}",
                params={
                    "localization": False,
                    "market_data": True,
                    "community_data": False,
                    "developer_data": False
                },
                timeout=10
            )
            response.raise_for_status()
            data = response.json()

            market_data = data.get("market_data", {})
            return {
                "symbol": data.get("symbol", "").upper(),
                "name": data.get("name", ""),
                "current_price": market_data.get("current_price", {}).get("brl", 0),
                "change_24h": market_data.get("price_change_percentage_24h", 0),
                "high_24h": market_data.get("high_24h", {}).get("brl", 0),
                "low_24h": market_data.get("low_24h", {}).get("brl", 0),
                "market_cap": market_data.get("market_cap", {}).get("brl", 0),
                "timestamp": datetime.now().isoformat()
            }

        except Exception as e:
            logger.error(f"❌ Erro ao buscar preço cripto {symbol}: {e}")
            return None

    def get_crypto_historical_data(self, symbol: str, days: int = 365, vs_currency: str = "brl") -> pd.DataFrame:
        """
        Obtém dados históricos de uma criptomoeda
        """
        try:
            response = requests.get(
                f"{self.COINGECKO_BASE_URL}/coins/{symbol.lower()}/market_chart",
                params={
                    "vs_currency": vs_currency,
                    "days": str(days),
                    "interval": "daily"
                },
                timeout=10
            )
            response.raise_for_status()
            data = response.json()

            # Converter para DataFrame
            prices = data.get("prices", [])
            df = pd.DataFrame(prices, columns=["timestamp", "price"])
            df["timestamp"] = pd.to_datetime(df["timestamp"], unit='ms')
            df.set_index("timestamp", inplace=True)

            logger.info(f"✅ Histórico de {len(df)} dias obtido para {symbol}")
            return df

        except Exception as e:
            logger.error(f"❌ Erro ao buscar histórico cripto {symbol}: {e}")
            return pd.DataFrame()

    # ==================== Notícias ====================

    def search_news(self, query: str, limit: int = 10) -> List[Dict]:
        """
        Busca notícias sobre um ativo (requer NewsAPI key)
        Fallback para busca manual se chave não estiver disponível
        """
        try:
            # Primeiro tenta com NewsAPI
            if self.newsapi_key:
                response = requests.get(
                    f"{self.NEWSAPI_BASE_URL}/everything",
                    params={
                        "q": query,
                        "sortBy": "publishedAt",
                        "language": "pt",
                        "pageSize": limit,
                        "apiKey": self.newsapi_key
                    },
                    timeout=10
                )
                response.raise_for_status()
                data = response.json()

                results = []
                for article in data.get("articles", []):
                    results.append({
                        "title": article.get("title"),
                        "description": article.get("description"),
                        "url": article.get("url"),
                        "source": article.get("source", {}).get("name"),
                        "published_at": article.get("publishedAt"),
                        "relevance_score": 0.8
                    })

                logger.info(f"✅ Encontradas {len(results)} notícias para '{query}'")
                return results
            else:
                logger.warning("⚠️ NewsAPI key não configurada")
                return []

        except Exception as e:
            logger.error(f"❌ Erro ao buscar notícias: {e}")
            return []

    # ==================== Utilitários ====================

    def get_trending_stocks(self, exchange: str = "B3", limit: int = 10) -> List[Dict]:
        """
        Obtém stocks em alta (mais procuradas/variação)
        """
        try:
            response = requests.get(
                f"{self.BRAPI_BASE_URL}/quote/list",
                params={"sortBy": "change", "limit": limit},
                timeout=10
            )
            response.raise_for_status()
            data = response.json()

            results = []
            for stock in data.get("stocks", []):
                results.append({
                    "symbol": stock.get("stock"),
                    "name": stock.get("name"),
                    "change": stock.get("change"),
                    "current_price": stock.get("price")
                })

            return results

        except Exception as e:
            logger.error(f"❌ Erro ao buscar trending stocks: {e}")
            return []

    def get_market_summary(self) -> Dict:
        """
        Retorna resumo do mercado (índices principais)
        """
        try:
            summary = {
                "ibovespa": self.get_b3_price("IBOV11"),
                "btc": self.get_crypto_price("bitcoin"),
                "eth": self.get_crypto_price("ethereum"),
                "timestamp": datetime.now().isoformat()
            }
            return summary

        except Exception as e:
            logger.error(f"❌ Erro ao buscar resumo do mercado: {e}")
            return {}


# Instância global
market_service = MarketDataService()


if __name__ == "__main__":
    # Teste rápido
    print("🧪 Testando MarketDataService...")

    # Testar busca B3
    print("\n📊 Buscando ações B3:")
    b3_results = market_service.search_b3_tickers("petrobrás")
    for r in b3_results[:3]:
        print(f"  - {r['symbol']}: {r['name']}")

    # Testar busca Cripto
    print("\n💰 Buscando criptomoedas:")
    crypto_results = market_service.search_crypto_tickers("bitcoin")
    for r in crypto_results[:3]:
        print(f"  - {r['symbol']}: {r['name']}")

    # Testar preços
    print("\n💲 Preços atuais:")
    b3_price = market_service.get_b3_price("PETR4")
    if b3_price:
        print(f"  PETR4: R$ {b3_price['current_price']:.2f} ({b3_price['change_24h']:+.2f}%)")

    crypto_price = market_service.get_crypto_price("bitcoin")
    if crypto_price:
        print(f"  BTC: R$ {crypto_price['current_price']:.2f} ({crypto_price['change_24h']:+.2f}%)")
