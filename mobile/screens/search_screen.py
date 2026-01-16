"""
Tela de Busca e Exploração de Tickers
"""
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.spinner import Spinner
from kivy.metrics import dp, sp
from kivy.graphics import Color, RoundedRectangle
from kivy.clock import Clock
import sys
import os

# Adiciona backend ao path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'backend'))

from widgets.custom_widgets import (
    ThemeColors, SearchBar, TickerCard, InfoBanner, TabButton
)

try:
    from services.fuzzy_search_service import FuzzySearchService
    from services.favorites_service import FavoritesService
    from services.api_service import market_service
    SERVICES_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ Serviços não disponíveis: {e}")
    SERVICES_AVAILABLE = False


class SearchScreen(BoxLayout):
    """Tela de busca e filtro de tickers"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.padding = dp(0)
        self.spacing = dp(10)
        self.search_timer = None  # Para debouncing
        self.current_query = ""

        with self.canvas.before:
            Color(*ThemeColors.DARK_BG)
            self.rect = RoundedRectangle(size=self.size, pos=self.pos)

        self.bind(pos=self.update_rect, size=self.update_rect)

        # Header
        header = InfoBanner(
            title="Buscar Ativos",
            subtitle="Ações, Criptomoedas, Fundos e ETFs",
            size_hint_y=0.1
        )
        self.add_widget(header)

        # Barra de busca
        self.search_bar = SearchBar(on_search=self._on_search)
        self.add_widget(self.search_bar)

        # Filtros
        self._create_filter_bar()

        # Resultados
        self._create_results_section()

    def _create_filter_bar(self):
        """Cria barra de filtros"""
        filter_layout = BoxLayout(size_hint_y=0.08, padding=dp(10), spacing=dp(5))

        filter_label = Label(
            text="Tipo:",
            size_hint_x=0.15,
            font_size=sp(12),
            color=ThemeColors.TEXT_PRIMARY
        )

        self.type_spinner = Spinner(
            text="Todos",
            values=("Todos", "Ações", "Criptos", "Fundos", "ETFs"),
            size_hint_x=0.35,
            background_color=ThemeColors.DARK_SURFACE
        )
        self.type_spinner.bind(text=self._on_filter_change)

        sort_label = Label(
            text="Ordenar:",
            size_hint_x=0.15,
            font_size=sp(12),
            color=ThemeColors.TEXT_PRIMARY
        )

        self.sort_spinner = Spinner(
            text="Relevância",
            values=("Relevância", "Preço", "Variação", "Favoritos"),
            size_hint_x=0.35,
            background_color=ThemeColors.DARK_SURFACE
        )
        self.sort_spinner.bind(text=self._on_filter_change)

        filter_layout.add_widget(filter_label)
        filter_layout.add_widget(self.type_spinner)
        filter_layout.add_widget(sort_label)
        filter_layout.add_widget(self.sort_spinner)

        self.add_widget(filter_layout)

    def _create_results_section(self):
        """Cria seção de resultados"""
        scroll = ScrollView()
        self.results_layout = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            spacing=dp(10),
            padding=dp(15)
        )
        self.results_layout.bind(minimum_height=self.results_layout.setter('height'))

        # Resultados padrão (trending)
        self._show_default_results()

        scroll.add_widget(self.results_layout)
        self.add_widget(scroll)

    def _show_default_results(self):
        """Mostra resultados padrão (ativos em alta)"""
        self.results_layout.clear_widgets()

        trending_label = Label(
            text="Tendências do Mercado 📊",
            font_size=sp(14),
            bold=True,
            color=ThemeColors.PRIMARY,
            size_hint_y=None,
            height=dp(40)
        )
        self.results_layout.add_widget(trending_label)

        # Exemplo de resultados
        trending_tickers = [
            ("PETR4", "Petrobras S.A.", 28.50, 5.2, True),
            ("VALE3", "Vale S.A.", 45.30, 3.8, False),
            ("ITSA4", "Itaúsa Investimentos", 9.50, 2.1, True),
            ("BBAS3", "Banco do Brasil", 32.10, 1.5, False),
            ("ABEV3", "Ambev S.A.", 12.75, -1.2, False),
            ("BOVA11", "Iシares Bovespa ETF", 85.60, 2.8, True),
        ]

        for symbol, name, price, change, is_fav in trending_tickers:
            card = TickerCard(
                symbol=symbol,
                name=name,
                price=price,
                change=change,
                is_favorite=is_fav,
                size_hint_y=None,
                height=dp(80)
            )
            self.results_layout.add_widget(card)

    def _on_search(self, query: str):
        """Callback da busca com debouncing"""
        self.current_query = query
        
        # Cancela timer anterior se existir
        if self.search_timer:
            self.search_timer.cancel()
        
        if not query or len(query) < 2:
            self._show_default_results()
            return
        
        # Agenda busca após 300ms (debounce)
        self.search_timer = Clock.schedule_once(
            lambda dt: self._perform_search(query),
            0.3
        )
    
    def _perform_search(self, query: str):
        """Executa busca real com fuzzy matching"""
        self.results_layout.clear_widgets()
        
        # Loading indicator
        loading_label = Label(
            text=f'🔍 Buscando por "{query}"...',
            font_size=sp(12),
            color=ThemeColors.TEXT_SECONDARY,
            size_hint_y=None,
            height=dp(40)
        )
        self.results_layout.add_widget(loading_label)
        
        # Busca com serviço se disponível
        if SERVICES_AVAILABLE:
            try:
                # Busca híbrida (exata + fuzzy)
                results = FuzzySearchService.search_exact_or_fuzzy(query, limit=15)
                
                # Limpa loading
                self.results_layout.clear_widgets()
                
                if results:
                    # Header de resultados
                    results_label = Label(
                        text=f"✅ {len(results)} resultado(s) encontrado(s)",
                        font_size=sp(12),
                        bold=True,
                        color=ThemeColors.POSITIVE,
                        size_hint_y=None,
                        height=dp(35)
                    )
                    self.results_layout.add_widget(results_label)
                    
                    # Exibe cards dos resultados
                    for result in results:
                        # Verifica se é favorito
                        is_fav = FavoritesService.is_favorite(result['id']) if 'id' in result else False
                        
                        # Busca preço real (se disponível)
                        try:
                            price_data = market_service.get_b3_price(result['symbol'])
                            price = price_data.get('price', 0.0)
                            change = price_data.get('change', 0.0)
                        except:
                            price = 0.0
                            change = 0.0
                        
                        card = TickerCard(
                            symbol=result['symbol'],
                            name=result['name'],
                            price=price,
                            change=change,
                            is_favorite=is_fav,
                            ticker_id=result.get('id'),
                            on_favorite_toggle=self._on_favorite_toggle,
                            size_hint_y=None,
                            height=dp(80)
                        )
                        self.results_layout.add_widget(card)
                    
                    # Badge de match type
                    match_info = Label(
                        text=f"💡 Tipo de busca: {results[0].get('match_type', 'fuzzy')}",
                        font_size=sp(10),
                        color=ThemeColors.TEXT_SECONDARY,
                        size_hint_y=None,
                        height=dp(25)
                    )
                    self.results_layout.add_widget(match_info)
                    
                else:
                    # Sem resultados - sugere correções
                    no_results = Label(
                        text=f'❌ Nenhum resultado para "{query}"',
                        font_size=sp(12),
                        color=ThemeColors.NEGATIVE,
                        size_hint_y=None,
                        height=dp(40)
                    )
                    self.results_layout.add_widget(no_results)
                    
                    # Sugestões
                    suggestions = FuzzySearchService.suggest_corrections(query)
                    if suggestions:
                        suggest_label = Label(
                            text=f"💡 Você quis dizer: {', '.join(suggestions[:3])}?",
                            font_size=sp(11),
                            color=ThemeColors.PRIMARY,
                            size_hint_y=None,
                            height=dp(30)
                        )
                        self.results_layout.add_widget(suggest_label)
                
            except Exception as e:
                self.results_layout.clear_widgets()
                error_label = Label(
                    text=f"❌ Erro na busca: {str(e)}",
                    font_size=sp(11),
                    color=ThemeColors.NEGATIVE,
                    size_hint_y=None,
                    height=dp(40)
                )
                self.results_layout.add_widget(error_label)
        else:
            # Fallback para busca simulada
            self._fallback_search(query)
    
    def _fallback_search(self, query: str):
        """Busca simulada (fallback quando serviços não disponíveis)"""
        self.results_layout.clear_widgets()

        # Resultados da busca (simulado)
        search_results = [
            ("PETR4", "Petrobras S.A.", 28.50, 5.2, False, 1),
            ("PETR3", "Petrobras Preferencial", 27.80, 4.9, False, 2),
            ("PETZ3", "PetZ (Pet Shop)", 22.30, -2.5, False, 3),
        ]

        results_label = Label(
            text=f"Encontrados {len(search_results)} resultados",
            font_size=sp(11),
            color=ThemeColors.TEXT_SECONDARY,
            size_hint_y=None,
            height=dp(30)
        )
        self.results_layout.add_widget(results_label)

        for symbol, name, price, change, is_fav, ticker_id in search_results:
            card = TickerCard(
                symbol=symbol,
                name=name,
                price=price,
                change=change,
                is_favorite=is_fav,
                ticker_id=ticker_id,
                on_favorite_toggle=self._on_favorite_toggle,
                size_hint_y=None,
                height=dp(80)
            )
            self.results_layout.add_widget(card)
    
    def _on_favorite_toggle(self, ticker_id: int, is_favorite: bool):
        """Callback quando usuário toggle favorito"""
        if SERVICES_AVAILABLE:
            try:
                if is_favorite:
                    FavoritesService.add_favorite(ticker_id)
                    print(f"✅ Ticker {ticker_id} adicionado aos favoritos")
                else:
                    FavoritesService.remove_favorite(ticker_id)
                    print(f"❌ Ticker {ticker_id} removido dos favoritos")
            except Exception as e:
                print(f"❌ Erro ao gerenciar favorito: {e}")
        else:
            print(f"{'⭐' if is_favorite else '☆'} Favorito toggled (ID: {ticker_id})")

    def _on_filter_change(self, instance):
        """Callback quando filtro muda"""
        print(f"Filtro: {self.type_spinner.text}, Ordenar: {self.sort_spinner.text}")
        
        # Re-executa busca com novos filtros
        if self.current_query and len(self.current_query) >= 2:
            self._perform_search(self.current_query)

    def update_rect(self, instance, value):
        self.rect.pos = instance.pos
        self.rect.size = instance.size
