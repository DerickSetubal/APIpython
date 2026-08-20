from flask import Flask, render_template, request
from flask_restful import Api, Resource
from flask_sqlalchemy import SQLAlchemy


db = SQLAlchemy()


class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(200), nullable=False)
    descricao = db.Column(db.Text, nullable=True)
    concluida = db.Column(db.Boolean, nullable=False, default=False)

    def to_dict(self):
        return {
            "id": self.id,
            "titulo": self.titulo,
            "descricao": self.descricao,
            "concluida": self.concluida,
        }


def create_app(database_uri=None):
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = database_uri or "sqlite:///tasks.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    api = Api(app)

    with app.app_context():
        db.create_all()

    @app.get("/")
    def index():
        return render_template("index.html")

    class TaskListResource(Resource):
        def get(self):
            return [task.to_dict() for task in Task.query.order_by(Task.id).all()], 200

        def post(self):
            data = request.get_json(silent=True) or {}
            titulo = data.get("titulo")

            if not isinstance(titulo, str) or not titulo.strip():
                return {"erro": "O campo 'titulo' e obrigatorio."}, 400

            descricao = data.get("descricao")
            concluida = data.get("concluida", False)
            if descricao is not None and not isinstance(descricao, str):
                return {"erro": "O campo 'descricao' deve ser texto."}, 400
            if not isinstance(concluida, bool):
                return {"erro": "O campo 'concluida' deve ser booleano."}, 400

            task = Task(
                titulo=titulo.strip(),
                descricao=descricao,
                concluida=concluida,
            )
            db.session.add(task)
            db.session.commit()
            return task.to_dict(), 201

    class TaskResource(Resource):
        def _get_task(self, task_id):
            return db.session.get(Task, task_id)

        def get(self, task_id):
            task = self._get_task(task_id)
            if task is None:
                return {"erro": "Tarefa nao encontrada."}, 404
            return task.to_dict(), 200

        def put(self, task_id):
            task = self._get_task(task_id)
            if task is None:
                return {"erro": "Tarefa nao encontrada."}, 404

            data = request.get_json(silent=True) or {}
            if "titulo" in data:
                if not isinstance(data["titulo"], str) or not data["titulo"].strip():
                    return {"erro": "O campo 'titulo' deve ser um texto nao vazio."}, 400
                task.titulo = data["titulo"].strip()
            if "descricao" in data:
                if data["descricao"] is not None and not isinstance(data["descricao"], str):
                    return {"erro": "O campo 'descricao' deve ser texto."}, 400
                task.descricao = data["descricao"]
            if "concluida" in data:
                if not isinstance(data["concluida"], bool):
                    return {"erro": "O campo 'concluida' deve ser booleano."}, 400
                task.concluida = data["concluida"]

            db.session.commit()
            return task.to_dict(), 200

        def delete(self, task_id):
            task = self._get_task(task_id)
            if task is None:
                return {"erro": "Tarefa nao encontrada."}, 404

            db.session.delete(task)
            db.session.commit()
            return {"mensagem": "Tarefa removida com sucesso."}, 200

    api.add_resource(TaskListResource, "/tasks")
    api.add_resource(TaskResource, "/tasks/<int:task_id>")
    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
