"""
Tela de Favoritos
"""
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.metrics import dp, sp
from kivy.graphics import Color, RoundedRectangle
import sys
sys.path.insert(0, '/backend')

from widgets.custom_widgets import ThemeColors, TickerCard, InfoBanner


class FavoritesScreen(BoxLayout):
    """Tela de ativos favoritos"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.padding = dp(0)
        self.spacing = dp(10)

        with self.canvas.before:
            Color(*ThemeColors.DARK_BG)
            self.rect = RoundedRectangle(size=self.size, pos=self.pos)

        self.bind(pos=self.update_rect, size=self.update_rect)

        # Header
        header = InfoBanner(
            title="Favoritos",
            subtitle="Seus ativos em monitoramento",
            size_hint_y=0.1
        )
        self.add_widget(header)

        # Scroll com favoritos
        scroll = ScrollView()
        self.favorites_layout = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            spacing=dp(10),
            padding=dp(15)
        )
        self.favorites_layout.bind(minimum_height=self.favorites_layout.setter('height'))

        # Ativos favoritos (exemplo)
        favorites = [
            ("PETR4", "Petrobras S.A.", 28.50, 5.2),
            ("BOVA11", "Išares Bovespa ETF", 85.60, 2.8),
            ("ITSA4", "Itaúsa Investimentos", 9.50, 2.1),
            ("BTC", "Bitcoin", 125000, 18.5),
        ]

        if not favorites:
            empty_label = Label(
                text="Nenhum favorito adicionado\n\nVá para Busca para favoritar ativos",
                font_size=sp(13),
                color=ThemeColors.TEXT_SECONDARY,
                size_hint_y=None,
                height=dp(100)
            )
            self.favorites_layout.add_widget(empty_label)
        else:
            for symbol, name, price, change in favorites:
                card = TickerCard(
                    symbol=symbol,
                    name=name,
                    price=price,
                    change=change,
                    is_favorite=True,
                    size_hint_y=None,
                    height=dp(80)
                )
                self.favorites_layout.add_widget(card)

        scroll.add_widget(self.favorites_layout)
        self.add_widget(scroll)

    def update_rect(self, instance, value):
        self.rect.pos = instance.pos
        self.rect.size = instance.size


class AlertsScreen(BoxLayout):
    """Tela de alertas e notificações"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.padding = dp(0)
        self.spacing = dp(10)

        with self.canvas.before:
            Color(*ThemeColors.DARK_BG)
            self.rect = RoundedRectangle(size=self.size, pos=self.pos)

        self.bind(pos=self.update_rect, size=self.update_rect)

        # Header
        header = InfoBanner(
            title="Alertas 🔔",
            subtitle="Notificações de ativos monitorados",
            size_hint_y=0.1
        )
        self.add_widget(header)

        # Scroll com alertas
        scroll = ScrollView()
        self.alerts_layout = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            spacing=dp(10),
            padding=dp(15)
        )
        self.alerts_layout.bind(minimum_height=self.alerts_layout.setter('height'))

        # Seção de alertas ativos
        active_label = Label(
            text="Alertas Ativos (5)",
            font_size=sp(14),
            bold=True,
            color=ThemeColors.PRIMARY,
            size_hint_y=None,
            height=dp(40)
        )
        self.alerts_layout.add_widget(active_label)

        # Alertas (exemplo)
        alerts = [
            {
                "ticker": "PETR4",
                "type": "🚨 Preço",
                "condition": "Preço > R$ 30.00",
                "status": "Ativo"
            },
            {
                "ticker": "VALE3",
                "type": "📈 RSI",
                "condition": "RSI < 30 (Sobrevenda)",
                "status": "Ativo"
            },
            {
                "ticker": "BOVA11",
                "type": "📊 MACD",
                "condition": "Cruzamento MACD",
                "status": "Acionado"
            },
            {
                "ticker": "BTC",
                "type": "📰 Notícia",
                "condition": "Notícia importante",
                "status": "Ativo"
            },
            {
                "ticker": "ITSA4",
                "type": "🎯 Sinal",
                "condition": "Sinal de COMPRA",
                "status": "Acionado"
            },
        ]

        for alert in alerts:
            self._add_alert_card(alert)

        # Seção de notificações recentes
        notif_label = Label(
            text="Notificações Recentes",
            font_size=sp(14),
            bold=True,
            color=ThemeColors.PRIMARY,
            size_hint_y=None,
            height=dp(40),
            pos_hint={'top': 1}
        )
        self.alerts_layout.add_widget(notif_label)

        notifications = [
            {
                "title": "🟢 Sinal de COMPRA - PETR4",
                "message": "PETR4 apresenta sinal forte de compra (RSI: 28)",
                "time": "5 min atrás"
            },
            {
                "title": "📈 Notícia - Banco Central",
                "message": "Taxa Selic reduzida em 0,5%",
                "time": "1 hora atrás"
            },
            {
                "title": "🚨 Alerta Acionado - BTC",
                "message": "Bitcoin atingiu R$ 125.000",
                "time": "2 horas atrás"
            },
        ]

        for notif in notifications:
            self._add_notification_card(notif)

        scroll.add_widget(self.alerts_layout)
        self.add_widget(scroll)

    def _add_alert_card(self, alert):
        """Adiciona card de alerta"""
        card = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            height=dp(80),
            padding=dp(10),
            spacing=dp(5)
        )

        with card.canvas.before:
            Color(*ThemeColors.DARK_SURFACE)
            card.rect = RoundedRectangle(size=card.size, pos=card.pos, radius=[dp(10), dp(10), dp(10), dp(10)])

        card.bind(pos=lambda i, v, r=card: setattr(r, 'rect', RoundedRectangle(size=r.size, pos=r.pos, radius=[dp(10), dp(10), dp(10), dp(10)])))

        # Título
        title_layout = BoxLayout(size_hint_y=0.5)
        title_layout.add_widget(Label(
            text=f"{alert['type']} {alert['ticker']}",
            font_size=sp(12),
            bold=True,
            color=ThemeColors.PRIMARY,
            size_hint_x=0.7
        ))

        status_color = ThemeColors.POSITIVE if alert['status'] == 'Ativo' else ThemeColors.NEGATIVE
        title_layout.add_widget(Label(
            text=alert['status'],
            font_size=sp(11),
            color=status_color,
            size_hint_x=0.3
        ))
        card.add_widget(title_layout)

        # Condition
        card.add_widget(Label(
            text=alert['condition'],
            font_size=sp(11),
            color=ThemeColors.TEXT_SECONDARY,
            size_hint_y=0.5
        ))

        self.alerts_layout.add_widget(card)

    def _add_notification_card(self, notif):
        """Adiciona card de notificação"""
        card = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            height=dp(75),
            padding=dp(10),
            spacing=dp(3)
        )

        with card.canvas.before:
            Color(*ThemeColors.DARK_SURFACE_LIGHT)
            card.rect = RoundedRectangle(size=card.size, pos=card.pos, radius=[dp(8), dp(8), dp(8), dp(8)])

        card.bind(pos=lambda i, v, r=card: setattr(r, 'rect', RoundedRectangle(size=r.size, pos=r.pos, radius=[dp(8), dp(8), dp(8), dp(8)])))

        card.add_widget(Label(
            text=notif['title'],
            font_size=sp(11),
            bold=True,
            color=ThemeColors.TEXT_PRIMARY,
            size_hint_y=0.45
        ))

        card.add_widget(Label(
            text=notif['message'],
            font_size=sp(10),
            color=ThemeColors.TEXT_SECONDARY,
            size_hint_y=0.35
        ))

        card.add_widget(Label(
            text=notif['time'],
            font_size=sp(9),
            color=ThemeColors.TEXT_SECONDARY,
            size_hint_y=0.2
        ))

        self.alerts_layout.add_widget(card)

    def update_rect(self, instance, value):
        self.rect.pos = instance.pos
        self.rect.size = instance.size
