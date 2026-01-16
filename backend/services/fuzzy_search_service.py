"""
Serviço de busca inteligente com fuzzy matching
Permite busca por similaridade de texto, não apenas match exato
"""
import sys
import os
from typing import List, Tuple, Dict, Any
from fuzzywuzzy import fuzz
from datetime import datetime

# Adiciona o diretório backend ao path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from database import SessionLocal, Ticker


class FuzzySearchService:
    """Serviço de busca com fuzzy matching"""
    
    DEFAULT_THRESHOLD = 60  # Score mínimo para considerar resultado relevante
    
    @staticmethod
    def similarity_score(query: str, target: str) -> int:
        """
        Calcula score de similaridade entre query e target (0-100)
        
        Args:
            query: Texto de busca
            target: Texto alvo
            
        Returns:
            Score de 0 a 100 (100 = match perfeito)
        """
        return fuzz.ratio(query.lower(), target.lower())
    
    @staticmethod
    def partial_similarity(query: str, target: str) -> int:
        """
        Calcula score de similaridade parcial (procura substring)
        
        Args:
            query: Texto de busca
            target: Texto alvo
            
        Returns:
            Score de 0 a 100
        """
        return fuzz.partial_ratio(query.lower(), target.lower())
    
    @staticmethod
    def search_tickers(query: str, threshold: int = None) -> List[Tuple[Dict, int]]:
        """
        Busca tickers usando fuzzy matching
        
        Args:
            query: Texto de busca
            threshold: Score mínimo (padrão: 60)
            
        Returns:
            Lista de tuplas (ticker_dict, score) ordenada por relevância
        """
        if threshold is None:
            threshold = FuzzySearchService.DEFAULT_THRESHOLD
        
        if not query or len(query) < 2:
            return []
        
        session = SessionLocal()
        results = []
        
        try:
            # Busca todos os tickers do banco
            all_tickers = session.query(Ticker).all()
            
            for ticker in all_tickers:
                # Calcula score para símbolo
                symbol_score = fuzz.partial_ratio(query.upper(), ticker.symbol.upper())
                
                # Calcula score para nome
                name_score = fuzz.partial_ratio(query.lower(), ticker.name.lower())
                
                # Usa o maior score
                max_score = max(symbol_score, name_score)
                
                # Se passou no threshold, adiciona aos resultados
                if max_score >= threshold:
                    ticker_dict = {
                        'id': ticker.id,
                        'symbol': ticker.symbol,
                        'name': ticker.name,
                        'type': ticker.type,
                        'sector': ticker.sector,
                        'match_score': max_score
                    }
                    results.append((ticker_dict, max_score))
            
            # Ordena por score (maior primeiro)
            results.sort(key=lambda x: x[1], reverse=True)
            
            return results
            
        except Exception as e:
            print(f"❌ Erro na busca fuzzy: {e}")
            return []
        finally:
            session.close()
    
    @staticmethod
    def search_with_filters(query: str, ticker_type: str = None, 
                           sector: str = None, threshold: int = None) -> List[Dict]:
        """
        Busca com filtros adicionais
        
        Args:
            query: Texto de busca
            ticker_type: Tipo do ticker ('stock', 'crypto', 'fund', etc)
            sector: Setor/categoria
            threshold: Score mínimo
            
        Returns:
            Lista de dicts com dados dos tickers
        """
        if threshold is None:
            threshold = FuzzySearchService.DEFAULT_THRESHOLD
        
        session = SessionLocal()
        results = []
        
        try:
            # Monta query base
            db_query = session.query(Ticker)
            
            # Aplica filtros
            if ticker_type and ticker_type != 'Todos':
                type_map = {
                    'Ações': 'stock',
                    'Criptomoedas': 'crypto',
                    'Fundos': 'fund',
                    'FIIs': 'reit'
                }
                db_query = db_query.filter(Ticker.type == type_map.get(ticker_type, ticker_type))
            
            if sector and sector != 'Todos':
                db_query = db_query.filter(Ticker.sector.ilike(f'%{sector}%'))
            
            # Busca com filtros aplicados
            all_tickers = db_query.all()
            
            # Aplica fuzzy matching
            for ticker in all_tickers:
                symbol_score = fuzz.partial_ratio(query.upper(), ticker.symbol.upper())
                name_score = fuzz.partial_ratio(query.lower(), ticker.name.lower())
                max_score = max(symbol_score, name_score)
                
                if max_score >= threshold:
                    results.append({
                        'id': ticker.id,
                        'symbol': ticker.symbol,
                        'name': ticker.name,
                        'type': ticker.type,
                        'sector': ticker.sector,
                        'match_score': max_score
                    })
            
            # Ordena por score
            results.sort(key=lambda x: x['match_score'], reverse=True)
            
            return results
            
        except Exception as e:
            print(f"❌ Erro na busca com filtros: {e}")
            return []
        finally:
            session.close()
    
    @staticmethod
    def search_exact_or_fuzzy(query: str, limit: int = 20) -> List[Dict]:
        """
        Busca primeiro por match exato, depois por similaridade
        
        Args:
            query: Texto de busca
            limit: Número máximo de resultados
            
        Returns:
            Lista de tickers ordenada por relevância
        """
        session = SessionLocal()
        results = []
        
        try:
            # 1. Busca exata no símbolo (prioridade máxima)
            exact_symbol = session.query(Ticker).filter(
                Ticker.symbol.ilike(query)
            ).first()
            
            if exact_symbol:
                results.append({
                    'id': exact_symbol.id,
                    'symbol': exact_symbol.symbol,
                    'name': exact_symbol.name,
                    'type': exact_symbol.type,
                    'sector': exact_symbol.sector,
                    'match_score': 100,
                    'match_type': 'exact'
                })
            
            # 2. Busca parcial com LIKE (alta prioridade)
            partial_matches = session.query(Ticker).filter(
                (Ticker.symbol.ilike(f'%{query}%')) | 
                (Ticker.name.ilike(f'%{query}%'))
            ).limit(10).all()
            
            for ticker in partial_matches:
                if exact_symbol and ticker.id == exact_symbol.id:
                    continue
                    
                results.append({
                    'id': ticker.id,
                    'symbol': ticker.symbol,
                    'name': ticker.name,
                    'type': ticker.type,
                    'sector': ticker.sector,
                    'match_score': 90,
                    'match_type': 'partial'
                })
            
            # 3. Se ainda há espaço, usa fuzzy matching
            if len(results) < limit:
                fuzzy_results = FuzzySearchService.search_tickers(query, threshold=50)
                
                existing_ids = {r['id'] for r in results}
                
                for ticker_dict, score in fuzzy_results:
                    if ticker_dict['id'] not in existing_ids:
                        ticker_dict['match_type'] = 'fuzzy'
                        results.append(ticker_dict)
                        
                        if len(results) >= limit:
                            break
            
            return results[:limit]
            
        except Exception as e:
            print(f"❌ Erro na busca híbrida: {e}")
            return []
        finally:
            session.close()
    
    @staticmethod
    def suggest_corrections(query: str, max_suggestions: int = 3) -> List[str]:
        """
        Sugere correções para typos na busca
        
        Args:
            query: Texto de busca
            max_suggestions: Número máximo de sugestões
            
        Returns:
            Lista de sugestões
        """
        session = SessionLocal()
        suggestions = []
        
        try:
            all_tickers = session.query(Ticker).all()
            scores = []
            
            for ticker in all_tickers:
                # Score para símbolo
                symbol_score = fuzz.ratio(query.upper(), ticker.symbol.upper())
                scores.append((ticker.symbol, symbol_score))
                
                # Score para palavras do nome
                for word in ticker.name.split():
                    if len(word) >= 3:
                        word_score = fuzz.ratio(query.lower(), word.lower())
                        scores.append((word, word_score))
            
            # Ordena por score e pega top N
            scores.sort(key=lambda x: x[1], reverse=True)
            
            seen = set()
            for text, score in scores:
                if score >= 70 and text.lower() != query.lower():
                    if text not in seen:
                        suggestions.append(text)
                        seen.add(text)
                        
                    if len(suggestions) >= max_suggestions:
                        break
            
            return suggestions
            
        except Exception as e:
            print(f"❌ Erro ao gerar sugestões: {e}")
            return []
        finally:
            session.close()


# Teste do serviço
if __name__ == "__main__":
    print("🧪 Testando FuzzySearchService...\n")
    
    # Inicializa banco e adiciona dados de teste
    from database import init_db
    init_db()
    
    session = SessionLocal()
    
    # Adiciona tickers de teste se não existirem
    test_tickers = [
        Ticker(symbol="PETR4", name="Petrobras PN", type="stock", sector="Petróleo e Gás"),
        Ticker(symbol="PETR3", name="Petrobras ON", type="stock", sector="Petróleo e Gás"),
        Ticker(symbol="VALE3", name="Vale ON", type="stock", sector="Mineração"),
        Ticker(symbol="ITUB4", name="Itaú Unibanco PN", type="stock", sector="Financeiro"),
        Ticker(symbol="BBDC4", name="Bradesco PN", type="stock", sector="Financeiro"),
        Ticker(symbol="BTC", name="Bitcoin", type="crypto", sector="Criptomoeda"),
        Ticker(symbol="ETH", name="Ethereum", type="crypto", sector="Criptomoeda"),
    ]
    
    for ticker in test_tickers:
        existing = session.query(Ticker).filter_by(symbol=ticker.symbol).first()
        if not existing:
            session.add(ticker)
    
    session.commit()
    session.close()
    
    # Testes
    print("1. Busca exata: 'PETR4'")
    results = FuzzySearchService.search_tickers("PETR4")
    for ticker, score in results[:3]:
        print(f"   {ticker['symbol']}: {ticker['name']} (score: {score})")
    
    print("\n2. Busca com typo: 'petro'")
    results = FuzzySearchService.search_tickers("petro", threshold=50)
    for ticker, score in results[:3]:
        print(f"   {ticker['symbol']}: {ticker['name']} (score: {score})")
    
    print("\n3. Busca híbrida: 'vale'")
    results = FuzzySearchService.search_exact_or_fuzzy("vale")
    for ticker in results[:3]:
        print(f"   {ticker['symbol']}: {ticker['name']} ({ticker['match_type']})")
    
    print("\n4. Busca com filtros: 'banco' (tipo: stock)")
    results = FuzzySearchService.search_with_filters("banco", ticker_type="stock")
    for ticker in results[:3]:
        print(f"   {ticker['symbol']}: {ticker['name']} (score: {ticker['match_score']})")
    
    print("\n5. Sugestões para 'btc'")
    suggestions = FuzzySearchService.suggest_corrections("btc")
    print(f"   Você quis dizer: {', '.join(suggestions)}")
    
    print("\n✅ Testes concluídos!")
