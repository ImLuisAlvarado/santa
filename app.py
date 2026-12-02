from flask import Flask
import os

from routes.dashboard import routes_dashboard
from routes.ninos import routes_ninos
from routes.regalos import routes_regalos
from routes.cartas import routes_cartas
from routes.duendes import routes_duendes

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY','santa-secret-key-dev')   # necesario para flash()

routes_dashboard(app)
routes_ninos(app)
routes_regalos(app)
routes_cartas(app)
routes_duendes(app)

@app.route("/health")
def health():
    return "ok"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=False)
