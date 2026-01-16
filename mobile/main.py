"""
FinBrain - Aplicação principal com Kivy
Simulação de investimentos multiplataforma
"""
import os
import sys

# Adicionar backend ao path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.tabbedpanel import TabbedPanel, TabbedPanelItem
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.metrics import dp, sp
from kivy.graphics import Color, RoundedRectangle
from kivy.core.window import Window

# Importar telas
from screens.home_screen import HomeScreen
from screens.search_screen import SearchScreen
from screens.simulation_screen import SimulationScreen
from screens.favorites_screen import FavoritesScreen, AlertsScreen
from widgets.custom_widgets import ThemeColors

# Importar serviços
from database import init_db
from services.api_service import market_service
from services.notification_service import notification_service

# Configurar janela
Window.size = (480, 960)  # Tamanho típico de mobile
Window.clearcolor = ThemeColors.DARK_BG


class FinBrainApp(App):
    """Aplicação principal FinBrain"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.title = "FinBrain - Simulador de Investimentos"
        
    def on_start(self):
        """Inicializa a aplicação"""
        print("🚀 Iniciando FinBrain...")
        
        # Inicializar banco de dados
        try:
            init_db()
            print("✅ Banco de dados inicializado")
        except Exception as e:
            print(f"❌ Erro ao inicializar BD: {e}")
        
        # Testar API de mercado
        try:
            print("📡 Testando conexão com APIs...")
            summary = market_service.get_market_summary()
            print(f"✅ APIs conectadas")
        except Exception as e:
            print(f"⚠️ Aviso ao conectar APIs: {e}")
        
        print("✅ FinBrain pronto para uso!")

    def build(self):
        """Constrói a interface da aplicação"""
        root = BoxLayout(orientation='vertical')

        # Painel com abas
        panel = TabbedPanel(
            do_default_tab=False,
            background_color=ThemeColors.DARK_SURFACE,
            tab_width=self.root_window.width / 5 if self.root_window else 96,
        )

        # Aba 1: Home
        home_tab = TabbedPanelItem(text='Home')
        home_tab.content = HomeScreen()
        panel.add_widget(home_tab)

        # Aba 2: Busca
        search_tab = TabbedPanelItem(text='Busca')
        search_tab.content = SearchScreen()
        panel.add_widget(search_tab)

        # Aba 3: Simulador
        sim_tab = TabbedPanelItem(text='Simular')
        sim_tab.content = SimulationScreen()
        panel.add_widget(sim_tab)

        # Aba 4: Favoritos
        fav_tab = TabbedPanelItem(text='Favoritos')
        fav_tab.content = FavoritesScreen()
        panel.add_widget(fav_tab)

        # Aba 5: Alertas
        alerts_tab = TabbedPanelItem(text='Alertas')
        alerts_tab.content = AlertsScreen()
        panel.add_widget(alerts_tab)

        root.add_widget(panel)
        return root


def main():
    """Função principal"""
    app = FinBrainApp()
    app.run()


if __name__ == '__main__':
    main()
