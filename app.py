import os
from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'agenda.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class PartidaAgendada(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    time_casa = db.Column(db.String(80), nullable=False)
    time_visitante = db.Column(db.String(80), nullable=False)
    data_hora = db.Column(db.String(120), nullable=False)
    local = db.Column(db.String(120), nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "time_casa": self.time_casa,
            "time_visitante": self.time_visitante,
            "data_hora": self.data_hora,
            "local": self.local
        }
    
@app.route('/agenda', methods=['GET'])
def get_agenda():
    partidas = PartidaAgendada.query.all()
    lista_de_partidas = [partida.to_dict() for partida in partidas]
    return jsonify(lista_de_partidas)

@app.route('/agenda', methods=['POST'])
def add_partida():
    dados = request.get_json()
    if not dados or 'time_casa' not in dados or 'time_visitante' not in dados:
     return jsonify({"erro": "Dados incompletos"}), 400

    nova_partida = PartidaAgendada(
        time_casa=dados['time_casa'],
        time_visitante=dados['time_visitante'],
        data_hora=dados.get('data_hora'),
        local=dados.get('local')
    )  

    db.session.add(nova_partida)
    db.session.commit()
    return jsonify(nova_partida.to_dict()), 201


@app.route('/agenda/<int:id_partida>', methods=['GET'])
def get_partida(id_partida):
   partida = PartidaAgendada.query.get(id_partida)
   if partida is None:
      return jsonify({"erro": "Partida não encontrada"}), 404
   return jsonify(partida.to_dict())

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    
    app.run(
        debug=True,
        host='0.0.0.0',
        port=5002
    )