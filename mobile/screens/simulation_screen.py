"""
Tela de Simulador de Investimentos
"""
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.popup import Popup
from kivy.metrics import dp, sp
from kivy.graphics import Color, RoundedRectangle
import sys
sys.path.insert(0, '/backend')

from widgets.custom_widgets import ThemeColors, InfoBanner, StatsBox


class SimulationScreen(BoxLayout):
    """Tela de simulação de investimentos"""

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
            title="Simulador",
            subtitle="Simule seus investimentos e retornos",
            size_hint_y=0.1
        )
        self.add_widget(header)

        # Scroll com conteúdo
        scroll = ScrollView()
        main_layout = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            spacing=dp(15),
            padding=dp(15)
        )
        main_layout.bind(minimum_height=main_layout.setter('height'))

        # Seção: Nova Simulação
        self._add_new_simulation_section(main_layout)

        # Seção: Simulações Salvas
        self._add_saved_simulations_section(main_layout)

        scroll.add_widget(main_layout)
        self.add_widget(scroll)

    def _add_new_simulation_section(self, parent):
        """Adiciona seção para nova simulação"""
        banner = InfoBanner(
            title="Nova Simulação",
            subtitle="Configure seu investimento"
        )
        parent.add_widget(banner)

        # Form de entrada
        form_layout = BoxLayout(orientation='vertical', size_hint_y=None, height=dp(300), spacing=dp(10))

        # Capital inicial
        capital_layout = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        capital_layout.add_widget(Label(
            text="Capital Inicial:",
            size_hint_x=0.4,
            font_size=sp(12),
            color=ThemeColors.TEXT_PRIMARY
        ))
        capital_input = TextInput(
            text="10000",
            multiline=False,
            input_filter="float",
            size_hint_x=0.6,
            background_color=ThemeColors.DARK_SURFACE
        )
        capital_layout.add_widget(capital_input)
        form_layout.add_widget(capital_layout)

        # Ticker
        ticker_layout = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        ticker_layout.add_widget(Label(
            text="Ticker:",
            size_hint_x=0.4,
            font_size=sp(12),
            color=ThemeColors.TEXT_PRIMARY
        ))
        ticker_input = TextInput(
            text="PETR4",
            multiline=False,
            size_hint_x=0.6,
            background_color=ThemeColors.DARK_SURFACE
        )
        ticker_layout.add_widget(ticker_input)
        form_layout.add_widget(ticker_layout)

        # Preço de entrada
        entry_layout = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        entry_layout.add_widget(Label(
            text="Preço Entrada:",
            size_hint_x=0.4,
            font_size=sp(12),
            color=ThemeColors.TEXT_PRIMARY
        ))
        entry_input = TextInput(
            text="25.50",
            multiline=False,
            input_filter="float",
            size_hint_x=0.6,
            background_color=ThemeColors.DARK_SURFACE
        )
        entry_layout.add_widget(entry_input)
        form_layout.add_widget(entry_layout)

        # Preço de saída
        exit_layout = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        exit_layout.add_widget(Label(
            text="Preço Saída:",
            size_hint_x=0.4,
            font_size=sp(12),
            color=ThemeColors.TEXT_PRIMARY
        ))
        exit_input = TextInput(
            text="30.75",
            multiline=False,
            input_filter="float",
            size_hint_x=0.6,
            background_color=ThemeColors.DARK_SURFACE
        )
        exit_layout.add_widget(exit_input)
        form_layout.add_widget(exit_layout)

        # Dividendos
        div_layout = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(10))
        div_layout.add_widget(Label(
            text="Dividendos:",
            size_hint_x=0.4,
            font_size=sp(12),
            color=ThemeColors.TEXT_PRIMARY
        ))
        div_input = TextInput(
            text="1.50",
            multiline=False,
            input_filter="float",
            size_hint_x=0.6,
            background_color=ThemeColors.DARK_SURFACE
        )
        div_layout.add_widget(div_input)
        form_layout.add_widget(div_layout)

        parent.add_widget(form_layout)

        # Botão Simular
        simulate_btn = Button(
            text="▶️ Simular Investimento",
            size_hint_y=None,
            height=dp(50),
            background_color=ThemeColors.PRIMARY,
            font_size=sp(14)
        )
        simulate_btn.bind(on_press=lambda x: self._show_simulation_result(
            capital_input.text,
            ticker_input.text,
            entry_input.text,
            exit_input.text,
            div_input.text
        ))
        parent.add_widget(simulate_btn)

    def _add_saved_simulations_section(self, parent):
        """Adiciona seção de simulações salvas"""
        banner = InfoBanner(
            title="Simulações Salvas",
            subtitle="Seus históricos de simulação"
        )
        parent.add_widget(banner)

        # Exemplo de simulações salvas
        saved_sims = [
            {
                "name": "PETR4 - Jan 2026",
                "capital": "10.000",
                "return": "+12.4%",
                "status": "positive"
            },
            {
                "name": "VALE3 - Fev 2025",
                "capital": "5.000",
                "return": "-3.2%",
                "status": "negative"
            },
            {
                "name": "BTC - Mix Portfolio",
                "capital": "20.000",
                "return": "+28.5%",
                "status": "positive"
            }
        ]

        for sim in saved_sims:
            sim_card = BoxLayout(
                orientation='horizontal',
                size_hint_y=None,
                height=dp(70),
                padding=dp(10),
                spacing=dp(10)
            )

            with sim_card.canvas.before:
                Color(*ThemeColors.DARK_SURFACE)
                sim_card.rect = RoundedRectangle(size=sim_card.size, pos=sim_card.pos)

            sim_card.bind(pos=lambda i, v, r=sim_card: setattr(r, 'rect', RoundedRectangle(size=r.size, pos=r.pos)))

            # Info
            info_layout = BoxLayout(orientation='vertical', size_hint_x=0.7)
            info_layout.add_widget(Label(
                text=sim["name"],
                font_size=sp(12),
                bold=True,
                color=ThemeColors.TEXT_PRIMARY,
                size_hint_y=0.5
            ))
            info_layout.add_widget(Label(
                text=f"Capital: R$ {sim['capital']}",
                font_size=sp(10),
                color=ThemeColors.TEXT_SECONDARY,
                size_hint_y=0.5
            ))
            sim_card.add_widget(info_layout)

            # Retorno
            return_color = ThemeColors.POSITIVE if sim["status"] == "positive" else ThemeColors.NEGATIVE
            sim_card.add_widget(Label(
                text=sim["return"],
                font_size=sp(14),
                bold=True,
                color=return_color,
                size_hint_x=0.3
            ))

            parent.add_widget(sim_card)

    def _show_simulation_result(self, capital, ticker, entry, exit_price, dividends):
        """Mostra resultado da simulação"""
        try:
            cap = float(capital)
            ent = float(entry)
            ext = float(exit_price)
            div = float(dividends)

            shares = cap / ent
            exit_val = shares * ext
            total_div = shares * div
            total = exit_val + total_div
            ret = total - cap
            ret_pct = (ret / cap) * 100

            popup_layout = BoxLayout(orientation='vertical', padding=dp(20), spacing=dp(15))

            title = Label(
                text=f"Resultado - {ticker}",
                font_size=sp(18),
                bold=True,
                color=ThemeColors.PRIMARY,
                size_hint_y=0.15
            )
            popup_layout.add_widget(title)

            result_text = f"""Capital: R$ {cap:.2f}
Ações: {shares:.2f}

Preço Entrada: R$ {ent:.2f}
Preço Saída: R$ {ext:.2f}
Valor Final: R$ {exit_val:.2f}

Dividendos: R$ {total_div:.2f}
Retorno: R$ {ret:.2f} ({ret_pct:+.2f}%)
Total: R$ {total:.2f}"""

            text_color = ThemeColors.POSITIVE if ret_pct > 0 else ThemeColors.NEGATIVE

            result_label = Label(
                text=result_text,
                font_size=sp(12),
                color=text_color,
                size_hint_y=0.7
            )
            popup_layout.add_widget(result_label)

            close_btn = Button(
                text="Fechar",
                size_hint_y=0.15,
                background_color=ThemeColors.PRIMARY
            )

            popup = Popup(
                title="Resultado da Simulação",
                content=popup_layout,
                size_hint=(0.9, 0.8)
            )

            close_btn.bind(on_press=popup.dismiss)
            popup_layout.add_widget(close_btn)

            popup.open()

        except ValueError:
            pass

    def update_rect(self, instance, value):
        self.rect.pos = instance.pos
        self.rect.size = instance.size
