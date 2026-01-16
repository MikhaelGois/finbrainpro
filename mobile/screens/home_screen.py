"""
Tela Home (Dashboard) - Primeira tela do aplicativo
"""
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.metrics import dp, sp
from kivy.graphics import Color, RoundedRectangle
from datetime import datetime
import sys
sys.path.insert(0, '/backend')

from widgets.custom_widgets import (
    ThemeColors, InfoBanner, StatsBox, TickerCard, SignalBadge
)


class HomeScreen(BoxLayout):
    """Tela inicial com dashboard resumido"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.padding = dp(0)
        self.spacing = dp(0)

        with self.canvas.before:
            Color(*ThemeColors.DARK_BG)
            self.rect = RoundedRectangle(size=self.size, pos=self.pos)

        self.bind(pos=self.update_rect, size=self.update_rect)

        # Banner superior
        self._create_header()

        # Scroll com conteúdo
        scroll = ScrollView(size_hint=(1, 0.88))
        self.main_content = BoxLayout(orientation='vertical', size_hint_y=None, spacing=dp(15), padding=dp(15))
        self.main_content.bind(minimum_height=self.main_content.setter('height'))

        # Resumo de carteira
        self._add_portfolio_summary()

        # Ativos em alta
        self._add_trending_section()

        # Últimos sinais
        self._add_recent_signals()

        # Notícias destaque
        self._add_featured_news()

        scroll.add_widget(self.main_content)
        self.add_widget(scroll)

    def _create_header(self):
        """Cria o header com saudação e resumo do dia"""
        header = BoxLayout(orientation='vertical', size_hint_y=0.12, padding=dp(15), spacing=dp(5))

        with header.canvas.before:
            Color(*ThemeColors.DARK_SURFACE_LIGHT)
            self.header_rect = RoundedRectangle(size=header.size, pos=header.pos)

        header.bind(pos=lambda i, v: setattr(self, 'header_rect', RoundedRectangle(size=header.size, pos=header.pos)))

        hour = datetime.now().hour
        if hour < 12:
            greeting = "Bom dia"
        elif hour < 18:
            greeting = "Boa tarde"
        else:
            greeting = "Boa noite"

        greeting_label = Label(
            text=f"{greeting}! 👋",
            font_size=sp(20),
            bold=True,
            color=ThemeColors.PRIMARY,
            size_hint_y=0.5
        )

        date_label = Label(
            text=datetime.now().strftime("%d de %B de %Y"),
            font_size=sp(12),
            color=ThemeColors.TEXT_SECONDARY,
            size_hint_y=0.5
        )

        header.add_widget(greeting_label)
        header.add_widget(date_label)
        self.add_widget(header)

    def _add_portfolio_summary(self):
        """Adiciona resumo da carteira"""
        banner = InfoBanner(
            title="Sua Carteira",
            subtitle="Simulação de investimentos"
        )
        self.main_content.add_widget(banner)

        stats_layout = GridLayout(cols=3, spacing=dp(10), size_hint_y=None, height=dp(100))

        stats_layout.add_widget(StatsBox(
            label="Investido",
            value="R$ 50.000",
            sublabel="Capital inicial"
        ))

        stats_layout.add_widget(StatsBox(
            label="Valor Atual",
            value="R$ 56.200",
            sublabel="Posição aberta"
        ))

        change_color = ThemeColors.POSITIVE
        stats_layout.add_widget(StatsBox(
            label="Retorno",
            value="+12.4%",
            sublabel="R$ +6.200"
        ))

        self.main_content.add_widget(stats_layout)

    def _add_trending_section(self):
        """Adiciona seção de ativos em alta"""
        banner = InfoBanner(
            title="Em Alta 📈",
            subtitle="Ativos com maior valorização"
        )
        self.main_content.add_widget(banner)

        # Exemplo de ativos em alta
        tickers_trending = [
            ("PETR4", "Petrobras S.A.", 28.50, 5.2),
            ("VALE3", "Vale S.A.", 45.30, 3.8),
            ("ITSA4", "Itaúsa Investimentos", 9.50, 2.1),
        ]

        for symbol, name, price, change in tickers_trending:
            self.main_content.add_widget(TickerCard(
                symbol=symbol,
                name=name,
                price=price,
                change=change,
                size_hint_y=None,
                height=dp(80)
            ))

    def _add_recent_signals(self):
        """Adiciona seção de sinais recentes"""
        banner = InfoBanner(
            title="Sinais Recentes 🎯",
            subtitle="Últimas recomendações de compra/venda"
        )
        self.main_content.add_widget(banner)

        signals_layout = GridLayout(cols=2, spacing=dp(10), size_hint_y=None, height=dp(100))

        signals_layout.add_widget(SignalBadge(
            signal_type="BUY",
            strength=0.85
        ))

        signals_layout.add_widget(SignalBadge(
            signal_type="SELL",
            strength=0.72
        ))

        self.main_content.add_widget(signals_layout)

    def _add_featured_news(self):
        """Adiciona seção de notícias destaque"""
        banner = InfoBanner(
            title="Notícias 📰",
            subtitle="Acontecimentos importantes"
        )
        self.main_content.add_widget(banner)

        # Exemplo de notícias
        news_items = [
            "Banco Central reduz taxa de juros em 0,5%",
            "Petrobras anuncia novos dividendos",
            "Mercado fecha em alta de 2,3%",
        ]

        for news in news_items:
            news_label = Label(
                text=f"• {news}",
                font_size=sp(12),
                color=ThemeColors.TEXT_PRIMARY,
                size_hint_y=None,
                height=dp(35),
                text_size=(self.width - dp(30), None)
            )
            self.main_content.add_widget(news_label)

    def update_rect(self, instance, value):
        self.rect.pos = instance.pos
        self.rect.size = instance.size
