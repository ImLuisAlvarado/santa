import os
from unittest.mock import patch

import pytest
from flask import Flask

from routes.regalos import routes_regalos


@pytest.fixture
def client():
    app = Flask(__name__, template_folder=os.path.abspath("templates"))
    app.config["TESTING"] = True
    routes_regalos(app)
    with app.test_client() as test_client:
        yield test_client


@patch(
    "routes.regalos.Regalo.get_all",
    return_value=[
        {
            "id_regalo": 1,
            "nombre": "Robot armable",
            "categoria_juguete": "Electrónica",
            "descripcion": "Kit de robot con motores",
            "puntos_comportamiento_requeridos": 50,
        }
    ],
)
def test_get_catalogo_regalos_muestra_datos(mock_get_all, client):
    response = client.get("/regalos")

    assert response.status_code == 200
    assert b"Robot armable" in response.data
    assert "Electrónica".encode() in response.data
    assert b"Kit de robot con motores" in response.data
    assert b"<td>50</td>" in response.data
    mock_get_all.assert_called_once_with()


@patch("routes.regalos.Regalo.get_all", return_value=[])
def test_get_catalogo_regalos_muestra_estado_vacio(mock_get_all, client):
    response = client.get("/regalos")

    assert response.status_code == 200
    assert "No hay regalos registrados todavía.".encode() in response.data
    mock_get_all.assert_called_once_with()
