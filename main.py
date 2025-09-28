from fastapi import FastAPI, HTTPException
import pandas as pd
import uvicorn
from typing import Optional

# Carregar dados
try:
    dados = pd.read_csv("dados/cardapio.csv")
    cardapio = dados.to_dict("records")
    print(f"✅ Dados carregados: {len(cardapio)} itens")
except FileNotFoundError:
    print("❌ Arquivo cardapio.csv não encontrado!")
    cardapio = []

# Criar app FastAPI
app = FastAPI(
    title="🍕 API do Restaurante",
    description="API para consultar cardápio do restaurante",
    version="1.0.0"
)

@app.get("/")
def home():
    """
    Endpoint básico que retorna informações sobre a API
    """
    return {
        "projeto": "API do Restaurante",
        "autor": "Seu Nome Aqui",
        "descricao": "API para servir dados do cardápio do restaurante",
        "total_registros": len(cardapio),
        "categorias": list(set([item["categoria"] for item in cardapio])),
        "documentacao": "/docs"
    }

@app.get("/dados")
def listar_todos():
    """
    ENDPOINT BÁSICO: Retorna TODOS os itens do cardápio
    """
    if not cardapio:
        raise HTTPException(status_code=404, detail="Nenhum dado encontrado")
    
    return {
        "total": len(cardapio),
        "dados": cardapio
    }

@app.get("/dados/{item_id}")
def buscar_por_id(item_id: int):
    """
    ENDPOINT INTERMEDIÁRIO: Busca um item específico pelo ID
    Exemplo: /dados/5
    """
    item = next((item for item in cardapio if item["id"] == item_id), None)
    
    if not item:
        raise HTTPException(status_code=404, detail=f"Item com ID {item_id} não encontrado")
    
    return {
        "encontrado": True,
        "item": item
    }

@app.get("/categoria/{categoria}")
def buscar_por_categoria(categoria: str):
    """
    ENDPOINT INTERMEDIÁRIO ALTERNATIVO: Filtra itens por categoria
    Exemplo: /categoria/Pizza
    """
    itens_categoria = [item for item in cardapio if item["categoria"].lower() == categoria.lower()]
    
    if not itens_categoria:
        categorias_disponiveis = list(set([item["categoria"] for item in cardapio]))
        raise HTTPException(
            status_code=404, 
            detail=f"Categoria '{categoria}' não encontrada. Categorias disponíveis: {categorias_disponiveis}"
        )
    
    return {
        "categoria": categoria,
        "total": len(itens_categoria),
        "itens": itens_categoria
    }

@app.get("/buscar")
def buscar_com_filtros(nome: Optional[str] = None, categoria: Optional[str] = None, preco_max: Optional[float] = None, limite: int = 10):
    """
    ENDPOINT INTERMEDIÁRIO ALTERNATIVO: Busca com múltiplos filtros
    Exemplo: /buscar?nome=pizza&preco_max=30&limite=5
    Exemplo: /buscar?categoria=lanches
    """
    resultados = cardapio.copy()
    
    # Filtrar por nome (busca parcial)
    if nome:
        resultados = [item for item in resultados if nome.lower() in item["nome"].lower()]
    
    # Filtrar por categoria
    if categoria:
        resultados = [item for item in resultados if item["categoria"].lower() == categoria.lower()]
    
    # Filtrar por preço máximo
    if preco_max:
        resultados = [item for item in resultados if item["preco"] <= preco_max]
    
    # Aplicar limite
    resultados = resultados[:limite]
    
    return {
        "filtros_aplicados": {
            "nome": nome,
            "categoria": categoria,
            "preco_max": preco_max,
            "limite": limite
        },
        "total_encontrados": len(resultados),
        "resultados": resultados
    }

# Endpoint bonus - estatísticas
@app.get("/stats")
def estatisticas():
    """
    ENDPOINT BONUS: Retorna estatísticas do cardápio
    """
    if not cardapio:
        raise HTTPException(status_code=404, detail="Nenhum dado disponível")
    
    precos = [item["preco"] for item in cardapio]
    categorias = [item["categoria"] for item in cardapio]
    
    return {
        "total_itens": len(cardapio),
        "preco_medio": round(sum(precos) / len(precos), 2),
        "preco_min": min(precos),
        "preco_max": max(precos),
        "categorias": {
            categoria: len([c for c in categorias if c == categoria])
            for categoria in set(categorias)
        }
    }

if __name__ == "__main__":
    print("🚀 Iniciando servidor da API...")
    print("📖 Documentação disponível em: http://localhost:8000/docs")
    print("🔄 Para parar: Ctrl+C")
    
    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )