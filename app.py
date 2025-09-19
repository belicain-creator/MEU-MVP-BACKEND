from flask import Flask, request, jsonify, g
from flasgger import Swagger
from flask_cors import CORS
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'database.db')

app = Flask(__name__)
app.config['SWAGGER'] = {
    'title': 'API Receitas de Sobremesa',
    'uiversion': 3
}
Swagger(app)
CORS(app)

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DB_PATH)
        db.row_factory = sqlite3.Row
    return db

def init_db():
    if not os.path.exists(DB_PATH):
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('''
            CREATE TABLE receitas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                ingredientes TEXT,
                modo_preparo TEXT,
                porcoes INTEGER
            )
        ''')
        conn.commit()
        conn.close()

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

@app.route('/receitas', methods=['POST'])
def criar_receita():
    """Criar uma nova receita
    ---
    tags:
      - Receitas
    requestBody:
      required: true
      content:
        application/json:
          schema:
            type: object
            properties:
              titulo:
                type: string
              ingredientes:
                type: string
              modo_preparo:
                type: string
              porcoes:
                type: integer
            required:
              - titulo
    responses:
      201:
        description: Receita criada
      400:
        description: Dados inválidos
    """
    data = request.get_json()
    if not data or 'titulo' not in data:
        return jsonify({'error': 'titulo é obrigatório'}), 400
    db = get_db()
    cur = db.cursor()
    cur.execute('INSERT INTO receitas (titulo, ingredientes, modo_preparo, porcoes) VALUES (?, ?, ?, ?)',
                (data.get('titulo'), data.get('ingredientes'), data.get('modo_preparo'), data.get('porcoes')))
    db.commit()
    id_ = cur.lastrowid
    return jsonify({'id': id_, 'message': 'Criado'}), 201

@app.route('/receitas', methods=['GET'])
def listar_receitas():
    """Listar todas as receitas
    ---
    tags:
      - Receitas
    responses:
      200:
        description: Lista de receitas
    """
    db = get_db()
    cur = db.cursor()
    cur.execute('SELECT * FROM receitas')
    rows = cur.fetchall()
    receitas = [dict(r) for r in rows]
    return jsonify(receitas), 200

@app.route('/receitas/<int:rid>', methods=['GET'])
def obter_receita(rid):
    """Obter receita por id
    ---
    tags:
      - Receitas
    parameters:
      - name: rid
        in: path
        type: integer
        required: true
        description: ID da receita
    responses:
      200:
        description: Receita encontrada
      404:
        description: Não encontrada
    """
    db = get_db()
    cur = db.cursor()
    cur.execute('SELECT * FROM receitas WHERE id=?', (rid,))
    row = cur.fetchone()
    if not row:
        return jsonify({'error': 'não encontrada'}), 404
    return jsonify(dict(row)), 200

@app.route('/receitas/<int:rid>', methods=['PUT'])
def atualizar_receita(rid):
    """Atualizar receita por id
    ---
    tags:
      - Receitas
    parameters:
      - name: rid
        in: path
        type: integer
        required: true
    requestBody:
      required: true
      content:
        application/json:
          schema:
            type: object
            properties:
              titulo:
                type: string
              ingredientes:
                type: string
              modo_preparo:
                type: string
              porcoes:
                type: integer
    responses:
      200:
        description: Atualizado
      404:
        description: Não encontrada
    """
    data = request.get_json() or {}
    db = get_db()
    cur = db.cursor()
    cur.execute('SELECT * FROM receitas WHERE id=?', (rid,))
    if not cur.fetchone():
        return jsonify({'error': 'não encontrada'}), 404
    cur.execute('''
        UPDATE receitas
        SET titulo = COALESCE(?, titulo),
            ingredientes = COALESCE(?, ingredientes),
            modo_preparo = COALESCE(?, modo_preparo),
            porcoes = COALESCE(?, porcoes)
        WHERE id = ?
    ''', (data.get('titulo'), data.get('ingredientes'), data.get('modo_preparo'), data.get('porcoes'), rid))
    db.commit()
    return jsonify({'message': 'Atualizado'}), 200

@app.route('/receitas/<int:rid>', methods=['DELETE'])
def deletar_receita(rid):
    """Deletar receita por id
    ---
    tags:
      - Receitas
    parameters:
      - name: rid
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Deletado
      404:
        description: Não encontrada
    """
    db = get_db()
    cur = db.cursor()
    cur.execute('DELETE FROM receitas WHERE id=?', (rid,))
    if cur.rowcount == 0:
        return jsonify({'error': 'não encontrada'}), 404
    db.commit()
    return jsonify({'message': 'Deletado'}), 200

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
