# Backend - API Receitas de Sobremesa

API em Python + Flask que gerencia receitas de sobremesa.

## Requisitos
- Python 3.8+
- pip

## Instalação
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate    # Windows
pip install -r requirements.txt
```

## Rodando
```bash
python app.py
```
A API ficará disponível em `http://127.0.0.1:5000/`.
A documentação Swagger estará em `http://127.0.0.1:5000/apidocs/`.

Rotas principais:
- POST /receitas
- GET /receitas
- GET /receitas/<id>
- PUT /receitas/<id>
- DELETE /receitas/<id>
