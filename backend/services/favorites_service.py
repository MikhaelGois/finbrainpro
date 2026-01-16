"""
Serviço para gerenciar favoritos de tickers
Permite adicionar, remover e verificar status de favoritos
"""
import sys
import os
from datetime import datetime
from typing import List, Optional, Dict

# Adiciona o diretório backend ao path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from database import SessionLocal, Favorite, Ticker


class FavoritesService:
    """Serviço para gerenciar sistema de favoritos"""
    
    @staticmethod
    def add_favorite(ticker_id: int, user_id: str = 'local_user') -> bool:
        """
        Adiciona ticker aos favoritos
        
        Args:
            ticker_id: ID do ticker no banco
            user_id: ID do usuário (padrão: 'local_user')
            
        Returns:
            True se adicionado, False se já existia
        """
        session = SessionLocal()
        try:
            # Verifica se já existe
            existing = session.query(Favorite).filter_by(
                ticker_id=ticker_id,
                user_id=user_id
            ).first()
            
            if existing:
                return False
                
            # Cria novo favorito
            favorite = Favorite(
                ticker_id=ticker_id,
                user_id=user_id,
                added_at=datetime.utcnow()
            )
            session.add(favorite)
            session.commit()
            
            print(f"✅ Ticker {ticker_id} adicionado aos favoritos")
            return True
            
        except Exception as e:
            print(f"❌ Erro ao adicionar favorito: {e}")
            session.rollback()
            return False
        finally:
            session.close()
    
    @staticmethod
    def remove_favorite(ticker_id: int, user_id: str = 'local_user') -> bool:
        """
        Remove ticker dos favoritos
        
        Args:
            ticker_id: ID do ticker no banco
            user_id: ID do usuário
            
        Returns:
            True se removido, False se não existia
        """
        session = SessionLocal()
        try:
            result = session.query(Favorite).filter_by(
                ticker_id=ticker_id,
                user_id=user_id
            ).delete()
            
            session.commit()
            
            if result > 0:
                print(f"❌ Ticker {ticker_id} removido dos favoritos")
                return True
            return False
            
        except Exception as e:
            print(f"❌ Erro ao remover favorito: {e}")
            session.rollback()
            return False
        finally:
            session.close()
    
    @staticmethod
    def is_favorite(ticker_id: int, user_id: str = 'local_user') -> bool:
        """
        Verifica se ticker está nos favoritos
        
        Args:
            ticker_id: ID do ticker no banco
            user_id: ID do usuário
            
        Returns:
            True se é favorito, False caso contrário
        """
        session = SessionLocal()
        try:
            exists = session.query(Favorite).filter_by(
                ticker_id=ticker_id,
                user_id=user_id
            ).first() is not None
            
            return exists
            
        except Exception as e:
            print(f"❌ Erro ao verificar favorito: {e}")
            return False
        finally:
            session.close()
    
    @staticmethod
    def get_all_favorites(user_id: str = 'local_user') -> List[Ticker]:
        """
        Retorna todos os tickers favoritos
        
        Args:
            user_id: ID do usuário
            
        Returns:
            Lista de objetos Ticker
        """
        session = SessionLocal()
        try:
            favorites = session.query(Ticker).join(Favorite).filter(
                Favorite.user_id == user_id
            ).all()
            
            return favorites
            
        except Exception as e:
            print(f"❌ Erro ao buscar favoritos: {e}")
            return []
        finally:
            session.close()
    
    @staticmethod
    def get_favorites_count(user_id: str = 'local_user') -> int:
        """
        Conta quantos favoritos o usuário tem
        
        Args:
            user_id: ID do usuário
            
        Returns:
            Número de favoritos
        """
        session = SessionLocal()
        try:
            count = session.query(Favorite).filter_by(
                user_id=user_id
            ).count()
            
            return count
            
        except Exception as e:
            print(f"❌ Erro ao contar favoritos: {e}")
            return 0
        finally:
            session.close()
    
    @staticmethod
    def toggle_favorite(ticker_id: int, user_id: str = 'local_user') -> bool:
        """
        Toggle favorito (adiciona se não existir, remove se existir)
        
        Args:
            ticker_id: ID do ticker
            user_id: ID do usuário
            
        Returns:
            True se agora é favorito, False se foi removido
        """
        if FavoritesService.is_favorite(ticker_id, user_id):
            FavoritesService.remove_favorite(ticker_id, user_id)
            return False
        else:
            FavoritesService.add_favorite(ticker_id, user_id)
            return True
    
    @staticmethod
    def get_favorite_with_price(ticker_id: int, user_id: str = 'local_user') -> Optional[Dict]:
        """
        Retorna informações completas do favorito incluindo preço atual
        
        Args:
            ticker_id: ID do ticker
            user_id: ID do usuário
            
        Returns:
            Dict com dados do ticker ou None
        """
        session = SessionLocal()
        try:
            favorite = session.query(Ticker, Favorite).join(Favorite).filter(
                Ticker.id == ticker_id,
                Favorite.user_id == user_id
            ).first()
            
            if not favorite:
                return None
            
            ticker, fav = favorite
            
            return {
                'id': ticker.id,
                'symbol': ticker.symbol,
                'name': ticker.name,
                'type': ticker.type,
                'sector': ticker.sector,
                'added_at': fav.added_at.isoformat() if fav.added_at else None
            }
            
        except Exception as e:
            print(f"❌ Erro ao buscar favorito: {e}")
            return None
        finally:
            session.close()


# Teste do serviço
if __name__ == "__main__":
    print("🧪 Testando FavoritesService...\n")
    
    # Inicializa banco
    from database import init_db, Ticker as TickerModel
    init_db()
    
    # Cria ticker de teste
    session = SessionLocal()
    test_ticker = TickerModel(
        symbol="PETR4",
        name="Petrobras PN",
        type="stock",
        sector="Petróleo e Gás"
    )
    session.add(test_ticker)
    session.commit()
    ticker_id = test_ticker.id
    session.close()
    
    # Testa funcionalidades
    print("1. Adicionar favorito...")
    result = FavoritesService.add_favorite(ticker_id)
    print(f"   Resultado: {result}")
    
    print("\n2. Verificar se é favorito...")
    is_fav = FavoritesService.is_favorite(ticker_id)
    print(f"   É favorito? {is_fav}")
    
    print("\n3. Contar favoritos...")
    count = FavoritesService.get_favorites_count()
    print(f"   Total: {count}")
    
    print("\n4. Listar favoritos...")
    favorites = FavoritesService.get_all_favorites()
    for fav in favorites:
        print(f"   - {fav.symbol}: {fav.name}")
    
    print("\n5. Toggle favorito (remover)...")
    result = FavoritesService.toggle_favorite(ticker_id)
    print(f"   Agora é favorito? {result}")
    
    print("\n6. Verificar novamente...")
    is_fav = FavoritesService.is_favorite(ticker_id)
    print(f"   É favorito? {is_fav}")
    
    print("\n✅ Testes concluídos!")
