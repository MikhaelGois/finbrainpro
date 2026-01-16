"""
Serviço de notificações e alertas
"""
import logging
from datetime import datetime
from typing import Dict, List, Optional
from enum import Enum

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AlertType(Enum):
    """Tipos de alertas disponíveis"""
    PRICE_ALERT = "price"  # Preço acima/abaixo de limite
    RSI_ALERT = "rsi"      # RSI > 70 ou < 30
    MACD_ALERT = "macd"    # Cruzamento MACD
    MA_ALERT = "ma"        # Cruzamento de médias móveis
    NEWS_ALERT = "news"    # Notícia importante
    SIGNAL_ALERT = "signal"  # Sinal de compra/venda


class NotificationService:
    """Serviço de gerenciamento de notificações e alertas"""

    def __init__(self):
        self.notifications: List[Dict] = []
        self.active_alerts: Dict[int, Dict] = {}

    def create_price_alert(
        self,
        ticker_id: int,
        target_price: float,
        alert_type: str = "above"  # 'above' ou 'below'
    ) -> Dict:
        """
        Cria um alerta de preço
        """
        alert = {
            "id": len(self.active_alerts) + 1,
            "ticker_id": ticker_id,
            "alert_type": AlertType.PRICE_ALERT.value,
            "target_price": target_price,
            "condition": f"price {'>' if alert_type == 'above' else '<'} {target_price}",
            "is_active": True,
            "triggered": False,
            "created_at": datetime.now().isoformat()
        }
        self.active_alerts[alert["id"]] = alert
        logger.info(f"✅ Alerta de preço criado: {ticker_id} @ {target_price}")
        return alert

    def create_technical_alert(
        self,
        ticker_id: int,
        indicator: str,
        condition: str,
        target_value: Optional[float] = None
    ) -> Dict:
        """
        Cria um alerta técnico (RSI, MACD, MA)
        """
        alert_type_map = {
            "rsi": AlertType.RSI_ALERT.value,
            "macd": AlertType.MACD_ALERT.value,
            "ma": AlertType.MA_ALERT.value
        }

        alert = {
            "id": len(self.active_alerts) + 1,
            "ticker_id": ticker_id,
            "alert_type": alert_type_map.get(indicator, AlertType.RSI_ALERT.value),
            "indicator": indicator,
            "condition": condition,
            "target_value": target_value,
            "is_active": True,
            "triggered": False,
            "created_at": datetime.now().isoformat()
        }
        self.active_alerts[alert["id"]] = alert
        logger.info(f"✅ Alerta técnico criado: {indicator} para {ticker_id}")
        return alert

    def check_price_alert(
        self,
        alert_id: int,
        current_price: float
    ) -> Optional[Dict]:
        """
        Verifica se um alerta de preço foi acionado
        """
        if alert_id not in self.active_alerts:
            return None

        alert = self.active_alerts[alert_id]
        target = alert["target_price"]

        triggered = False
        if ">" in alert["condition"] and current_price > target:
            triggered = True
        elif "<" in alert["condition"] and current_price < target:
            triggered = True

        if triggered and not alert["triggered"]:
            alert["triggered"] = True
            alert["triggered_at"] = datetime.now().isoformat()
            
            notification = self._create_notification(
                f"🚨 Alerta de Preço",
                f"Ticker {alert['ticker_id']}: Preço atingiu R$ {current_price:.2f}",
                alert
            )
            return notification

        return None

    def check_signal_alert(
        self,
        ticker_id: int,
        signal: str,
        strength: float,
        price: float
    ) -> Optional[Dict]:
        """
        Cria notificação para sinal de compra/venda
        """
        title = f"🟢 Sinal de COMPRA" if signal == "BUY" else f"🔴 Sinal de VENDA"
        message = f"{title}: {ticker_id} @ R$ {price:.2f} (Força: {strength:.0%})"

        notification = {
            "id": len(self.notifications) + 1,
            "title": title,
            "message": message,
            "type": AlertType.SIGNAL_ALERT.value,
            "ticker_id": ticker_id,
            "data": {
                "signal": signal,
                "strength": strength,
                "price": price
            },
            "created_at": datetime.now().isoformat(),
            "read": False
        }

        self.notifications.append(notification)
        logger.info(f"🔔 {message}")
        return notification

    def check_news_alert(
        self,
        ticker_id: int,
        news_title: str,
        relevance: float,
        sentiment: str = "neutral"  # 'positive', 'negative', 'neutral'
    ) -> Optional[Dict]:
        """
        Cria notificação para notícia relevante
        """
        emoji = "📈" if sentiment == "positive" else "📉" if sentiment == "negative" else "📰"
        
        title = f"{emoji} Notícia sobre {ticker_id}"
        message = f"{news_title} (Relevância: {relevance:.0%})"

        notification = {
            "id": len(self.notifications) + 1,
            "title": title,
            "message": message,
            "type": AlertType.NEWS_ALERT.value,
            "ticker_id": ticker_id,
            "data": {
                "news_title": news_title,
                "relevance": relevance,
                "sentiment": sentiment
            },
            "created_at": datetime.now().isoformat(),
            "read": False
        }

        self.notifications.append(notification)
        logger.info(f"🔔 {message}")
        return notification

    def _create_notification(
        self,
        title: str,
        message: str,
        alert: Dict
    ) -> Dict:
        """
        Cria uma notificação a partir de um alerta
        """
        notification = {
            "id": len(self.notifications) + 1,
            "title": title,
            "message": message,
            "type": alert.get("alert_type"),
            "alert_id": alert.get("id"),
            "created_at": datetime.now().isoformat(),
            "read": False
        }

        self.notifications.append(notification)
        logger.info(f"🔔 {message}")
        return notification

    def get_unread_notifications(self) -> List[Dict]:
        """
        Retorna todas as notificações não lidas
        """
        return [n for n in self.notifications if not n.get("read")]

    def get_notifications(self, limit: int = 20) -> List[Dict]:
        """
        Retorna últimas notificações
        """
        return sorted(
            self.notifications,
            key=lambda x: x["created_at"],
            reverse=True
        )[:limit]

    def mark_as_read(self, notification_id: int) -> bool:
        """
        Marca notificação como lida
        """
        for notification in self.notifications:
            if notification["id"] == notification_id:
                notification["read"] = True
                return True
        return False

    def mark_all_as_read(self) -> None:
        """
        Marca todas as notificações como lidas
        """
        for notification in self.notifications:
            notification["read"] = True

    def delete_notification(self, notification_id: int) -> bool:
        """
        Deleta uma notificação
        """
        self.notifications = [
            n for n in self.notifications if n["id"] != notification_id
        ]
        return True

    def deactivate_alert(self, alert_id: int) -> bool:
        """
        Desativa um alerta
        """
        if alert_id in self.active_alerts:
            self.active_alerts[alert_id]["is_active"] = False
            logger.info(f"✅ Alerta {alert_id} desativado")
            return True
        return False

    def get_active_alerts(self) -> List[Dict]:
        """
        Retorna todos os alertas ativos
        """
        return [a for a in self.active_alerts.values() if a.get("is_active")]

    def get_triggered_alerts(self) -> List[Dict]:
        """
        Retorna alertas que foram acionados
        """
        return [a for a in self.active_alerts.values() if a.get("triggered")]

    def create_monitoring_summary(self) -> Dict:
        """
        Cria resumo do monitoramento
        """
        active = self.get_active_alerts()
        triggered = self.get_triggered_alerts()
        unread_notifications = self.get_unread_notifications()

        return {
            "active_alerts": len(active),
            "triggered_alerts": len(triggered),
            "unread_notifications": len(unread_notifications),
            "summary": f"📊 {len(active)} alertas ativos | {len(triggered)} acionados | {len(unread_notifications)} notificações",
            "timestamp": datetime.now().isoformat()
        }


# Instância global
notification_service = NotificationService()


if __name__ == "__main__":
    print("🧪 Testando NotificationService...")

    # Criar alertas
    alert1 = notification_service.create_price_alert(
        ticker_id=1,
        target_price=100.0,
        alert_type="above"
    )
    print(f"\n✅ Alerta criado: {alert1['id']}")

    alert2 = notification_service.create_technical_alert(
        ticker_id=1,
        indicator="rsi",
        condition="rsi > 70",
        target_value=70.0
    )
    print(f"✅ Alerta técnico criado: {alert2['id']}")

    # Testar notificações
    notif1 = notification_service.check_signal_alert(
        ticker_id=1,
        signal="BUY",
        strength=0.85,
        price=98.50
    )
    print(f"\n🔔 Notificação: {notif1['title']}")

    notif2 = notification_service.check_news_alert(
        ticker_id=1,
        news_title="Empresa anuncia dividendos positivos",
        relevance=0.95,
        sentiment="positive"
    )
    print(f"🔔 Notificação: {notif2['title']}")

    # Resumo
    summary = notification_service.create_monitoring_summary()
    print(f"\n{summary['summary']}")
    print(f"Total de notificações: {len(notification_service.get_notifications())}")
