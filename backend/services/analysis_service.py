"""
Serviço de análise técnica - Indicadores para sinais de compra/venda
RSI, MACD, Bandas de Bollinger, Médias Móveis, etc
"""
import numpy as np
import pandas as pd
from typing import Dict, Tuple, Optional, List
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TechnicalAnalysisService:
    """Serviço de indicadores técnicos e análise de sinais"""

    @staticmethod
    def calculate_rsi(prices: List[float], period: int = 14) -> Tuple[float, str]:
        """
        Calcula RSI (Relative Strength Index)
        RSI > 70: Sobrecompra (VENDA)
        RSI < 30: Sobrevenda (COMPRA)
        """
        if len(prices) < period + 1:
            return 0.0, "NEUTRAL"

        deltas = np.diff(prices)
        seed = deltas[:period + 1]
        
        up = seed[seed >= 0].sum() / period
        down = -seed[seed < 0].sum() / period
        
        rs = up / down if down != 0 else 0
        rsi = 100.0 - (100.0 / (1.0 + rs))

        # Determinar sinal
        if rsi > 70:
            signal = "SELL"
        elif rsi < 30:
            signal = "BUY"
        else:
            signal = "NEUTRAL"

        return float(rsi), signal

    @staticmethod
    def calculate_macd(prices: List[float], fast: int = 12, slow: int = 26, signal_period: int = 9) -> Dict:
        """
        Calcula MACD (Moving Average Convergence Divergence)
        """
        if len(prices) < slow + signal_period:
            return {"macd": 0, "signal_line": 0, "histogram": 0, "signal": "NEUTRAL"}

        prices_arr = np.array(prices)
        
        ema_fast = TechnicalAnalysisService._calculate_ema(prices_arr, fast)
        ema_slow = TechnicalAnalysisService._calculate_ema(prices_arr, slow)
        
        macd = ema_fast - ema_slow
        macd_signal = TechnicalAnalysisService._calculate_ema(np.array([macd]), signal_period)
        histogram = macd - macd_signal

        # Determinar sinal
        if histogram > 0:
            signal_rec = "BUY"
        elif histogram < 0:
            signal_rec = "SELL"
        else:
            signal_rec = "NEUTRAL"

        return {
            "macd": float(macd),
            "signal_line": float(macd_signal),
            "histogram": float(histogram),
            "signal": signal_rec
        }

    @staticmethod
    def calculate_bollinger_bands(prices: List[float], period: int = 20, std_dev: float = 2.0) -> Dict:
        """
        Calcula Bandas de Bollinger
        """
        if len(prices) < period:
            return {"upper": 0, "middle": 0, "lower": 0, "signal": "NEUTRAL"}

        prices_arr = np.array(prices[-period:])
        middle = np.mean(prices_arr)
        std = np.std(prices_arr)
        
        upper = middle + (std * std_dev)
        lower = middle - (std * std_dev)

        current_price = prices[-1]

        # Determinar sinal
        if current_price > upper:
            signal = "SELL"  # Preço acima da banda superior
        elif current_price < lower:
            signal = "BUY"   # Preço abaixo da banda inferior
        else:
            signal = "NEUTRAL"

        return {
            "upper": float(upper),
            "middle": float(middle),
            "lower": float(lower),
            "signal": signal
        }

    @staticmethod
    def calculate_sma(prices: List[float], period: int = 20) -> float:
        """
        Calcula SMA (Simple Moving Average)
        """
        if len(prices) < period:
            return float(np.mean(prices))
        
        return float(np.mean(prices[-period:]))

    @staticmethod
    def calculate_ema(prices: List[float], period: int = 20) -> float:
        """
        Calcula EMA (Exponential Moving Average)
        """
        if len(prices) < period:
            return float(np.mean(prices))
        
        return float(TechnicalAnalysisService._calculate_ema(np.array(prices), period))

    @staticmethod
    def _calculate_ema(prices: np.ndarray, period: int) -> float:
        """Helper para calcular EMA"""
        multiplier = 2.0 / (period + 1)
        ema = np.mean(prices[:period])
        
        for price in prices[period:]:
            ema = (price - ema) * multiplier + ema
        
        return ema

    @staticmethod
    def calculate_stochastic(prices: List[float], period: int = 14) -> Dict:
        """
        Calcula Estocástico %K e %D
        """
        if len(prices) < period:
            return {"k": 0, "d": 0, "signal": "NEUTRAL"}

        high = max(prices[-period:])
        low = min(prices[-period:])
        close = prices[-1]

        if high == low:
            k = 50.0
        else:
            k = 100.0 * (close - low) / (high - low)

        d = np.mean([k])  # Simplified, normalmente seria SMA(3) do K

        # Determinar sinal
        if k > 80:
            signal = "SELL"  # Sobrecompra
        elif k < 20:
            signal = "BUY"   # Sobrevenda
        else:
            signal = "NEUTRAL"

        return {
            "k": float(k),
            "d": float(d),
            "signal": signal
        }

    @staticmethod
    def analyze_trend(prices: List[float], period: int = 50) -> str:
        """
        Analisa tendência: ALTA, BAIXA, LATERAL
        """
        if len(prices) < period:
            return "UNKNOWN"

        sma_fast = TechnicalAnalysisService.calculate_sma(prices, 20)
        sma_slow = TechnicalAnalysisService.calculate_sma(prices, period)

        current_price = prices[-1]

        if current_price > sma_fast > sma_slow:
            return "ALTA"
        elif current_price < sma_fast < sma_slow:
            return "BAIXA"
        else:
            return "LATERAL"

    @staticmethod
    def generate_trading_signal(prices: List[float]) -> Dict:
        """
        Gera sinal consolidado de múltiplos indicadores
        Retorna força do sinal (0-1) e recomendação (BUY/SELL/HOLD)
        """
        if len(prices) < 26:
            return {"signal": "HOLD", "strength": 0.0, "indicators": {}}

        prices_list = list(prices)
        indicators = {}

        # Calcular todos os indicadores
        rsi, rsi_signal = TechnicalAnalysisService.calculate_rsi(prices_list)
        macd = TechnicalAnalysisService.calculate_macd(prices_list)
        bb = TechnicalAnalysisService.calculate_bollinger_bands(prices_list)
        stoch = TechnicalAnalysisService.calculate_stochastic(prices_list)
        trend = TechnicalAnalysisService.analyze_trend(prices_list)

        indicators = {
            "rsi": {"value": rsi, "signal": rsi_signal},
            "macd": {"value": macd["macd"], "signal": macd["signal"]},
            "bollinger": bb,
            "stochastic": stoch,
            "trend": trend
        }

        # Contar votos para BUY/SELL
        buy_votes = 0
        sell_votes = 0
        total_indicators = 5

        if rsi_signal == "BUY":
            buy_votes += 1
        elif rsi_signal == "SELL":
            sell_votes += 1

        if macd["signal"] == "BUY":
            buy_votes += 1
        elif macd["signal"] == "SELL":
            sell_votes += 1

        if bb["signal"] == "BUY":
            buy_votes += 1
        elif bb["signal"] == "SELL":
            sell_votes += 1

        if stoch["signal"] == "BUY":
            buy_votes += 1
        elif stoch["signal"] == "SELL":
            sell_votes += 1

        if trend == "ALTA":
            buy_votes += 1
        elif trend == "BAIXA":
            sell_votes += 1

        # Determinar sinal final
        strength = max(buy_votes, sell_votes) / total_indicators

        if buy_votes > sell_votes:
            final_signal = "BUY"
        elif sell_votes > buy_votes:
            final_signal = "SELL"
        else:
            final_signal = "HOLD"

        return {
            "signal": final_signal,
            "strength": float(strength),
            "buy_votes": buy_votes,
            "sell_votes": sell_votes,
            "indicators": indicators
        }


class SimulationService:
    """Serviço para simulação de investimentos"""

    @staticmethod
    def simulate_investment(
        ticker: str,
        investment_amount: float,
        entry_price: float,
        entry_date: str,
        exit_price: float,
        exit_date: str,
        dividend_per_share: float = 0.0,
        dividend_frequency: int = 12  # meses
    ) -> Dict:
        """
        Simula um investimento e calcula retornos
        """
        try:
            shares = investment_amount / entry_price
            total_value = shares * exit_price
            
            # Calcular dividendos
            dividends = shares * dividend_per_share
            total_with_dividends = total_value + dividends
            
            # Calcular retornos
            return_amount = total_with_dividends - investment_amount
            return_percent = (return_amount / investment_amount) * 100

            return {
                "ticker": ticker,
                "investment_amount": float(investment_amount),
                "entry_price": float(entry_price),
                "exit_price": float(exit_price),
                "shares": float(shares),
                "exit_value": float(total_value),
                "dividends": float(dividends),
                "total_value": float(total_with_dividends),
                "return_amount": float(return_amount),
                "return_percent": float(return_percent),
                "status": "PROFIT" if return_percent > 0 else "LOSS" if return_percent < 0 else "EVEN"
            }

        except Exception as e:
            logger.error(f"❌ Erro ao simular investimento: {e}")
            return {}

    @staticmethod
    def compare_scenarios(scenarios: List[Dict]) -> Dict:
        """
        Compara múltiplos cenários de investimento
        """
        if not scenarios:
            return {}

        best = max(scenarios, key=lambda x: x.get("return_percent", -float('inf')))
        worst = min(scenarios, key=lambda x: x.get("return_percent", float('inf')))
        avg_return = np.mean([s.get("return_percent", 0) for s in scenarios])

        return {
            "best_scenario": best,
            "worst_scenario": worst,
            "average_return": float(avg_return),
            "total_scenarios": len(scenarios),
            "all_scenarios": scenarios
        }


if __name__ == "__main__":
    # Teste rápido
    print("🧪 Testando TechnicalAnalysisService...")

    # Gerar preços de teste
    test_prices = [
        100, 102, 101, 103, 105, 104, 106, 108, 107, 109,
        111, 110, 112, 114, 113, 115, 117, 116, 118, 120,
        119, 121, 123, 122, 124, 126, 125, 127
    ]

    print("\n📊 Indicadores Técnicos:")
    rsi, rsi_sig = TechnicalAnalysisService.calculate_rsi(test_prices)
    print(f"  RSI: {rsi:.2f} ({rsi_sig})")

    macd = TechnicalAnalysisService.calculate_macd(test_prices)
    print(f"  MACD: {macd['macd']:.4f} (Signal: {macd['signal_line']:.4f})")

    bb = TechnicalAnalysisService.calculate_bollinger_bands(test_prices)
    print(f"  Bollinger: {bb['lower']:.2f} - {bb['middle']:.2f} - {bb['upper']:.2f}")

    signal = TechnicalAnalysisService.generate_trading_signal(test_prices)
    print(f"\n🎯 Sinal Consolidado: {signal['signal']} (Força: {signal['strength']:.2%})")

    # Teste de simulação
    print("\n💰 Simulação de Investimento:")
    sim = SimulationService.simulate_investment(
        ticker="PETR4",
        investment_amount=10000.0,
        entry_price=25.50,
        entry_date="2024-01-01",
        exit_price=30.75,
        exit_date="2026-01-16",
        dividend_per_share=1.50
    )
    print(f"  Investimento: R$ {sim['investment_amount']:.2f}")
    print(f"  Retorno: R$ {sim['return_amount']:.2f} ({sim['return_percent']:+.2f}%)")
    print(f"  Dividendos: R$ {sim['dividends']:.2f}")
