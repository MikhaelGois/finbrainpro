# 🧪 Guia de Testes - Sistema de Favoritos e Busca Inteligente

## Como Testar as Novas Funcionalidades

---

## 1️⃣ TESTE: Sistema de Favoritos ⭐

### Via Código (Backend)
```bash
# Execute o teste automatizado
python backend/services/favorites_service.py
```

**Esperado (Output)**:
```
🧪 Testando FavoritesService...

✅ Banco de dados inicializado em: ...finbrain.db
1. Adicionar favorito...
✅ Ticker 1 adicionado aos favoritos
   Resultado: True

2. Verificar se é favorito...
   É favorito? True

3. Contar favoritos...
   Total: 1

4. Listar favoritos...
   - PETR4: Petrobras PN

5. Toggle favorito (remover)...
❌ Ticker 1 removido dos favoritos
   Agora é favorito? False

✅ Testes concluídos!
```

### Via Interface Gráfica (App Kivy)
```
1. Abra o app: python mobile/main.py
2. Navegue até aba "🔍 Busca"
3. Veja os trending tickers
4. Clique na estrela ☆ de qualquer ticker
   → Muda para ⭐ (azul)
   → Salva no banco
5. Clique novamente
   → Volta para ☆ (cinza)
   → Remove do banco
```

---

## 2️⃣ TESTE: Busca Inteligente (Fuzzy) 🔍

### Via Código (Backend)
```bash
# Execute o teste automatizado
python backend/services/fuzzy_search_service.py
```

**Esperado (Output)**:
```
🧪 Testando FuzzySearchService...

1. Busca exata: 'PETR4'
   PETR4: Petrobras PN (score: 100)
   PETR3: Petrobras ON (score: 80)
   ETH: Ethereum (score: 67)

2. Busca com typo: 'petro'
   PETR4: Petrobras PN (score: 100)
   PETR3: Petrobras ON (score: 100)

3. Busca híbrida: 'vale'
   VALE3: Vale ON (partial)
   BBDC4: Bradesco PN (fuzzy)

4. Busca com filtros: 'banco' (tipo: stock)
   ITUB4: Itaú Unibanco PN (score: 100)

5. Sugestões para 'btc'
   Você quis dizer: BTC, Bitcoin, ETH

✅ Testes concluídos!
```

### Via Interface Gráfica (App Kivy)
```
1. Abra o app: python mobile/main.py
2. Navegue até aba "🔍 Busca"
3. TESTE 1: Digite "petr"
   → Após 300ms, mostra:
     • PETR4 (match type: exact)
     • PETR3 (match type: partial)
   → Em cada card vê ⭐/☆

4. TESTE 2: Digite "petrobrás" (com acento = typo)
   → Sistema encontra PETR4, PETR3 mesmo assim
   → Mostra 2 resultados encontrados ✅

5. TESTE 3: Digite "vale"
   → Encontra VALE3
   → Score de relevância próximo a 100

6. TESTE 4: Clique na estrela de PETR4
   → Fica ⭐ azul
   → Se fechar e reabrir, continua ⭐

7. TESTE 5: Digite "xyz123" (não existe)
   → Mostra: "❌ Nenhum resultado"
   → Sugere: "Você quis dizer: ..."
```

---

## 3️⃣ TESTE: Debouncing (Sem Lag) ⏱️

```
1. Abra app
2. Vá para "🔍 Busca"
3. Digite RÁPIDO: "p e t r 4"
   → Não faz 5 buscas (uma por letra)
   → Faz apenas 1 busca após parar de digitar
   → Espera 300ms após último caractere

4. Resultado: Interface responsiva, sem lag
```

---

## 4️⃣ TESTE: Integração UI + Banco

### Cenário Completo:
```
1. APP INICIA
   ✓ Banco cria com novas colunas (subsector, category)
   ✓ Tabela de favoritos vazia

2. USUÁRIO BUSCA "ITAU"
   ✓ Encontra ITUB4, ITSA4
   ✓ Mostra preço real (via API)
   ✓ Favorito = ☆ (não é favorito)

3. USUÁRIO CLICA ⭐
   ✓ Card atualiza para ⭐ azul
   ✓ FavoritesService.add_favorite() executado
   ✓ Salvo no SQLite

4. USUÁRIO CLICA NOVAMENTE
   ✓ Card volta para ☆ cinza
   ✓ FavoritesService.remove_favorite() executado
   ✓ Removido do banco

5. USUÁRIO VAI PARA "❤️ FAVORITOS"
   ✓ Vê lista vazia (removeu tudo)
   OU
   ✓ Vê PETR4, BBDC4 (que adicionou antes)

6. USUÁRIO FECHA E REABRE APP
   ✓ Favoritos persistem no banco!
   ✓ Mostra os que foi marcado antes
```

---

## 5️⃣ TESTE: Performance 📊

### Teste de Velocidade:
```python
import time
from backend.services.fuzzy_search_service import FuzzySearchService

# Busca com 1000+ tickers
start = time.time()
results = FuzzySearchService.search_exact_or_fuzzy("petr")
end = time.time()

print(f"Tempo: {(end-start)*1000:.2f}ms")
# Esperado: < 100ms
```

### Teste de Memória:
```python
from backend.services.favorites_service import FavoritesService

# 1000 favoritos
for i in range(1000):
    FavoritesService.add_favorite(i)

# Contar
count = FavoritesService.get_favorites_count()
print(f"Total: {count}")
# Esperado: 1000 (rápido, < 1s)
```

---

## 6️⃣ CASOS DE USO REAIS

### Caso 1: Investidor Procurando Banco
```
Ação: Digita "banco"
Sistema:
  → ITUB4: Itaú Unibanco (score: 100) [exato]
  → BBDC4: Bradesco (score: 95) [fuzzy]
  → SANB11: Santander (score: 85) [fuzzy]
Resultado: ✅ ENCONTROU TODOS
```

### Caso 2: Usuário com Typo
```
Ação: Digita "petobras"
Sistema:
  → Não encontra exato
  → Aplica fuzzy matching
  → Encontra PETR4, PETR3 mesmo assim
  → Sugere: "Você quis dizer: Petrobras?"
Resultado: ✅ CORRIGIU AUTOMATICAMENTE
```

### Caso 3: Busca por Criptomoeda
```
Ação: Digita "bit"
Sistema:
  → BTC: Bitcoin (score: 100) [exato]
  → BTG: Bitcoin Gold (score: 85) [fuzzy]
Resultado: ✅ ENCONTROU CRIPTO
```

### Caso 4: Favorita Ativa Automaticamente
```
Ação: 
  1. Abre app
  2. Busca "PETR4"
  3. Clica ⭐
  4. Fecha app (Ctrl+C)
  5. Reabre app

Sistema:
  → Ao renderizar card de PETR4
  → Verifica FavoritesService.is_favorite(petr4_id)
  → Retorna True
  → Card renderiza com ⭐ azul automaticamente
Resultado: ✅ PERSISTÊNCIA FUNCIONANDO
```

---

## ✅ Checklist de Testes Recomendados

### Backend Tests
- [ ] `python backend/services/favorites_service.py` - Tudo verde?
- [ ] `python backend/services/fuzzy_search_service.py` - Tudo verde?
- [ ] Banco tem dados de teste? (7 tickers)

### Frontend Tests (UI)
- [ ] App inicia sem erros? (`python mobile/main.py`)
- [ ] Aba "🔍 Busca" renderiza?
- [ ] Trending tickers mostram ⭐/☆?
- [ ] Clique em ⭐ muda cor para azul?
- [ ] Digitação de busca aparece em tempo real?

### Integration Tests
- [ ] Adiciona favorito → Card muda visual?
- [ ] Remove favorito → Card volta ao normal?
- [ ] Digita query → Resultados aparecem em < 1s?
- [ ] Fecha/reabre app → Favoritos persistem?
- [ ] Typo na busca → Sistema sugere?

### Edge Cases
- [ ] Digita vazio → Mostra trending?
- [ ] Digita caractere único → Não busca (< 2 caracteres)?
- [ ] Digita 1000x rápido → Não trava (debounce)?
- [ ] Tickers repetidos → Mostram uma vez?

---

## 🐛 Se Algo Não Funcionar

### Problema: Fuzzywuzzy não encontrado
```bash
# Solução:
.\.venv\Scripts\pip.exe install fuzzywuzzy python-Levenshtein
```

### Problema: Banco sem dados
```bash
# Solução:
rm mobile/data/finbrain.db
python backend/database.py
```

### Problema: Busca muito lenta
```python
# Verifique:
# 1. Quantos tickers tem no banco?
from backend.database import SessionLocal, Ticker
session = SessionLocal()
count = session.query(Ticker).count()
print(f"Total: {count}")  # Se > 10000, pode ser lento
```

### Problema: Favorito não salva
```python
# Debug:
from backend.services.favorites_service import FavoritesService
FavoritesService.add_favorite(ticker_id=1)
print(FavoritesService.is_favorite(ticker_id=1))  # Deve ser True
```

---

## 📸 Screenshots Esperados

### Tela de Busca (Vazia)
```
╔════════════════════════════════════════════╗
║         🔍 Buscar Ativos                   ║
║  Ações, Criptomoedas, Fundos e ETFs        ║
║════════════════════════════════════════════║
║  [___________________] Buscar              ║
║                                            ║
║  Tipo: [Todos ▼]  Ordenar: [Relevância▼]  ║
║                                            ║
║  📊 Tendências do Mercado                  ║
║  ☆ PETR4  Petrobras S.A.                   ║
║    R$ 28.50                +5.2%            ║
║                                            ║
║  ☆ VALE3  Vale S.A.                        ║
║    R$ 45.30                +3.8%            ║
║                                            ║
║  ⭐ ITSA4  Itaúsa Investimentos             ║
║    R$ 9.50                 +2.1%            ║
╚════════════════════════════════════════════╝
```

### Tela de Busca (Com Resultados)
```
╔════════════════════════════════════════════╗
║  [____petro____] Buscar                    ║
║                                            ║
║  ✅ 3 resultado(s) encontrado(s)            ║
║                                            ║
║  ⭐ PETR4  Petrobras PN                     ║
║    R$ 28.50                +5.2%            ║
║    💡 Tipo de busca: exato                 ║
║                                            ║
║  ☆ PETR3  Petrobras Preferencial            ║
║    R$ 27.80                +4.9%            ║
║                                            ║
║  ☆ PETZ3  PetZ (Pet Shop)                   ║
║    R$ 22.30                -2.5%            ║
║                                            ║
║  💡 Tipo de busca: fuzzy                   ║
╚════════════════════════════════════════════╝
```

---

## 🚀 Próximo Teste: Categorização

Após as novas funcionalidades funcionarem perfeitamente, vamos testar:

1. **Filtro por Setor**: Escolher "Financeiro" e ver apenas BBDC4, ITUB4
2. **Filtro por Cap**: Escolher "Large Cap" e ver apenas os grandes
3. **Combinação**: "Setor=Petróleo" + "Cap=Mid-Cap" + "Busca=vale"

---

## 📞 Suporte

Se encontrar problemas:
1. Verifique o terminal (logs de erro)
2. Reexecute `python backend/services/XXX_service.py` para diagnóstico
3. Verifique se banco existe: `ls mobile/data/finbrain.db`
4. Verifique se dependências estão instaladas: `pip list`

---

*Guia criado: 16/01/2026*
*Próxima atualização: Fase 2 (Categorização)*
