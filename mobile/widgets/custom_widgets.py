"""
Widgets customizados para FinBrain
Design atrativo com cores semáforo (verde/vermelho) e dark mode
"""
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.image import Image
from kivy.uix.popup import Popup
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.metrics import dp, sp
from kivy.graphics import Color, RoundedRectangle, Line
from datetime import datetime


class ThemeColors:
    """Definição de cores por tema"""
    DARK_BG = (0.06, 0.09, 0.11, 1)  # #0f1419
    DARK_SURFACE = (0.1, 0.12, 0.15, 1)  # #1a1f26
    DARK_SURFACE_LIGHT = (0.15, 0.17, 0.2, 1)  # #282c33
    PRIMARY = (0, 0.66, 1, 1)  # #00a8ff - Azul
    POSITIVE = (0.06, 0.73, 0.51, 1)  # #10b981 - Verde
    NEGATIVE = (0.94, 0.27, 0.27, 1)  # #ef4444 - Vermelho
    NEUTRAL = (0.6, 0.65, 0.71, 1)  # #9aa5b5 - Cinza
    TEXT_PRIMARY = (1, 1, 1, 1)  # Branco
    TEXT_SECONDARY = (0.6, 0.65, 0.71, 1)  # Cinza claro


class TickerCard(BoxLayout):
    """Card para exibir informações de um ticker"""

    def __init__(self, symbol: str, name: str, price: float, change: float, 
                 is_favorite: bool = False, ticker_id: int = None, 
                 on_favorite_toggle=None, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'horizontal'
        self.size_hint_y = None
        self.height = dp(80)
        self.padding = dp(10)
        self.spacing = dp(10)
        self.ticker_id = ticker_id
        self.is_favorite = is_favorite
        self.on_favorite_toggle = on_favorite_toggle

        with self.canvas.before:
            Color(*ThemeColors.DARK_SURFACE)
            self.rect = RoundedRectangle(size=self.size, pos=self.pos, radius=[dp(10), dp(10), dp(10), dp(10)])

        self.bind(pos=self.update_rect, size=self.update_rect)

        # Informações do ticker
        info_layout = BoxLayout(orientation='vertical', size_hint_x=0.7)

        title_layout = BoxLayout(size_hint_y=0.5)
        self.favorite_btn = Button(
            text="⭐" if is_favorite else "☆",
            size_hint_x=0.15,
            font_size=sp(16),
            background_color=(0, 0, 0, 0),
            color=ThemeColors.PRIMARY if is_favorite else ThemeColors.TEXT_SECONDARY
        )
        self.favorite_btn.bind(on_press=self._toggle_favorite)
        symbol_label = Label(
            text=symbol,
            size_hint_x=0.4,
            font_size=sp(16),
            bold=True,
            color=ThemeColors.TEXT_PRIMARY
        )
        name_label = Label(
            text=name[:20],
            size_hint_x=0.45,
            font_size=sp(11),
            color=ThemeColors.TEXT_SECONDARY
        )
        title_layout.add_widget(self.favorite_btn)
        title_layout.add_widget(symbol_label)
        title_layout.add_widget(name_label)

        price_layout = BoxLayout(size_hint_y=0.5)
        price_label = Label(
            text=f"R$ {price:.2f}",
            font_size=sp(14),
            bold=True,
            color=ThemeColors.TEXT_PRIMARY,
            size_hint_x=0.6
        )
        change_color = ThemeColors.POSITIVE if change >= 0 else ThemeColors.NEGATIVE
        change_label = Label(
            text=f"{change:+.2f}%",
            font_size=sp(14),
            bold=True,
            color=change_color,
            size_hint_x=0.4
        )
        price_layout.add_widget(price_label)
        price_layout.add_widget(change_label)

        info_layout.add_widget(title_layout)
        info_layout.add_widget(price_layout)

        self.add_widget(info_layout)
    
    def _toggle_favorite(self, instance):
        """Toggle status de favorito"""
        self.is_favorite = not self.is_favorite
        self.favorite_btn.text = "⭐" if self.is_favorite else "☆"
        self.favorite_btn.color = ThemeColors.PRIMARY if self.is_favorite else ThemeColors.TEXT_SECONDARY
        
        if self.on_favorite_toggle and self.ticker_id:
            self.on_favorite_toggle(self.ticker_id, self.is_favorite)

    def update_rect(self, instance, value):
        self.rect.pos = instance.pos
        self.rect.size = instance.size


class StatsBox(BoxLayout):
    """Box para exibir estatísticas"""

    def __init__(self, label: str, value: str, sublabel: str = "", **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.size_hint_x = 0.33
        self.height = dp(100)
        self.padding = dp(10)

        with self.canvas.before:
            Color(*ThemeColors.DARK_SURFACE)
            self.rect = RoundedRectangle(size=self.size, pos=self.pos, radius=[dp(8)])

        self.bind(pos=self.update_rect, size=self.update_rect)

        label_widget = Label(
            text=label,
            font_size=sp(12),
            color=ThemeColors.TEXT_SECONDARY,
            size_hint_y=0.4
        )
        value_widget = Label(
            text=value,
            font_size=sp(18),
            bold=True,
            color=ThemeColors.PRIMARY,
            size_hint_y=0.4
        )
        sub_widget = Label(
            text=sublabel,
            font_size=sp(10),
            color=ThemeColors.TEXT_SECONDARY,
            size_hint_y=0.2
        )

        self.add_widget(label_widget)
        self.add_widget(value_widget)
        self.add_widget(sub_widget)

    def update_rect(self, instance, value):
        self.rect.pos = instance.pos
        self.rect.size = instance.size


class SignalBadge(BoxLayout):
    """Badge para exibir sinais de compra/venda"""

    def __init__(self, signal_type: str, strength: float, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.size_hint = (None, None)
        self.size = (dp(120), dp(80))
        self.padding = dp(8)

        # Cor baseada no sinal
        signal_color = ThemeColors.POSITIVE if signal_type == "BUY" else ThemeColors.NEGATIVE

        with self.canvas.before:
            Color(*signal_color)
            self.rect = RoundedRectangle(size=self.size, pos=self.pos, radius=[dp(8)])

        self.bind(pos=self.update_rect, size=self.update_rect)

        emoji = "🟢" if signal_type == "BUY" else "🔴"
        signal_label = Label(
            text=f"{emoji} {signal_type}",
            font_size=sp(14),
            bold=True,
            color=ThemeColors.TEXT_PRIMARY,
            size_hint_y=0.6
        )
        strength_label = Label(
            text=f"Força: {strength:.0%}",
            font_size=sp(11),
            color=ThemeColors.TEXT_PRIMARY,
            size_hint_y=0.4
        )

        self.add_widget(signal_label)
        self.add_widget(strength_label)

    def update_rect(self, instance, value):
        self.rect.pos = instance.pos
        self.rect.size = instance.size


class InfoBanner(BoxLayout):
    """Banner informativo no topo das telas"""

    def __init__(self, title: str, subtitle: str = "", **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.size_hint_y = 0.12
        self.padding = dp(15)
        self.spacing = dp(5)

        with self.canvas.before:
            Color(*ThemeColors.DARK_SURFACE_LIGHT)
            self.rect = RoundedRectangle(size=self.size, pos=self.pos, radius=[dp(8), dp(8), dp(8), dp(8)])

        self.bind(pos=self.update_rect, size=self.update_rect)

        title_label = Label(
            text=title,
            font_size=sp(16),
            bold=True,
            color=ThemeColors.PRIMARY,
            size_hint_y=0.6
        )
        if subtitle:
            subtitle_label = Label(
                text=subtitle,
                font_size=sp(12),
                color=ThemeColors.TEXT_SECONDARY,
                size_hint_y=0.4
            )
            self.add_widget(title_label)
            self.add_widget(subtitle_label)
        else:
            self.add_widget(title_label)

    def update_rect(self, instance, value):
        self.rect.pos = instance.pos
        self.rect.size = instance.size


class SearchBar(BoxLayout):
    """Barra de busca customizada"""

    def __init__(self, on_search=None, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'horizontal'
        self.size_hint_y = None
        self.height = dp(50)
        self.padding = dp(10)
        self.spacing = dp(10)
        self.on_search = on_search

        with self.canvas.before:
            Color(*ThemeColors.DARK_SURFACE)
            self.rect = RoundedRectangle(size=self.size, pos=self.pos, radius=[dp(25), dp(25), dp(25), dp(25)])

        self.bind(pos=self.update_rect, size=self.update_rect)

        self.search_input = TextInput(
            multiline=False,
            hint_text="Buscar ticker (PETR4, BTC, BOVA11...)",
            hint_text_color=ThemeColors.TEXT_SECONDARY,
            foreground_color=ThemeColors.TEXT_PRIMARY,
            background_color=ThemeColors.DARK_SURFACE,
            cursor_color=ThemeColors.PRIMARY,
            size_hint_x=0.85
        )
        self.search_input.bind(text=self._on_text_change)

        search_btn = Button(
            text="🔍",
            size_hint_x=0.15,
            background_color=ThemeColors.PRIMARY,
            font_size=sp(16)
        )
        search_btn.bind(on_press=self._on_search_press)

        self.add_widget(self.search_input)
        self.add_widget(search_btn)

    def _on_text_change(self, instance, value):
        if self.on_search and len(value) >= 2:
            self.on_search(value)

    def _on_search_press(self, instance):
        if self.on_search:
            self.on_search(self.search_input.text)

    def update_rect(self, instance, value):
        self.rect.pos = instance.pos
        self.rect.size = instance.size


class TabButton(Button):
    """Botão de aba customizado"""

    def __init__(self, text: str, is_active: bool = False, **kwargs):
        super().__init__(**kwargs)
        self.text = text
        self.is_active = is_active
        self.size_hint_y = None
        self.height = dp(50)
        self.background_color = ThemeColors.PRIMARY if is_active else ThemeColors.DARK_SURFACE
        self.color = ThemeColors.TEXT_PRIMARY
        self.font_size = sp(14)
        self.bold = is_active


class IndicatorRow(BoxLayout):
    """Linha para exibir um indicador técnico"""

    def __init__(self, name: str, value: float, status: str = "NEUTRAL", **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'horizontal'
        self.size_hint_y = None
        self.height = dp(40)
        self.padding = dp(10)
        self.spacing = dp(10)

        name_label = Label(
            text=name,
            font_size=sp(12),
            color=ThemeColors.TEXT_SECONDARY,
            size_hint_x=0.3
        )

        value_label = Label(
            text=f"{value:.2f}",
            font_size=sp(12),
            bold=True,
            color=ThemeColors.TEXT_PRIMARY,
            size_hint_x=0.4
        )

        status_colors = {
            "BUY": ThemeColors.POSITIVE,
            "SELL": ThemeColors.NEGATIVE,
            "NEUTRAL": ThemeColors.NEUTRAL
        }
        status_color = status_colors.get(status, ThemeColors.NEUTRAL)

        status_label = Label(
            text=f"🟢 {status}" if status == "BUY" else f"🔴 {status}" if status == "SELL" else f"⚪ {status}",
            font_size=sp(11),
            color=status_color,
            size_hint_x=0.3
        )

        self.add_widget(name_label)
        self.add_widget(value_label)
        self.add_widget(status_label)
