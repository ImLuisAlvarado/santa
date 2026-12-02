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


def test_get_formulario_nuevo_regalo(client):
    response = client.get("/regalos/nuevo")

    assert response.status_code == 200
    assert b'name="nombre"' in response.data
    assert b'name="categoria_juguete"' in response.data
    assert b'name="descripcion"' in response.data
    assert b'name="puntos_comportamiento_requeridos"' in response.data
    assert b'action="/regalos/nuevo"' in response.data


@patch("routes.regalos.Regalo.save", autospec=True)
def test_post_crear_regalo_redirige_al_catalogo(mock_save, client):
    response = client.post(
        "/regalos/nuevo",
        data={
            "nombre": "  Robot armable  ",
            "descripcion": "Kit de robot con motores",
            "categoria_juguete": " electrónica ",
            "puntos_comportamiento_requeridos": "50",
        },
    )

    assert response.status_code == 302
    assert response.headers["Location"] == "/regalos"
    mock_save.assert_called_once()
    regalo = mock_save.call_args[0][0]
    assert regalo.nombre == "Robot armable"
    assert regalo.categoria_juguete == "electrónica"
    assert regalo.puntos_comportamiento_requeridos == 50


@pytest.mark.parametrize(
    "data",
    [
        {
            "nombre": "",
            "categoria_juguete": "juguetes",
            "puntos_comportamiento_requeridos": "0",
        },
        {
            "nombre": "Robot",
            "categoria_juguete": "",
            "puntos_comportamiento_requeridos": "0",
        },
        {
            "nombre": "Robot",
            "categoria_juguete": "juguetes",
            "puntos_comportamiento_requeridos": "-1",
        },
        {
            "nombre": "Robot",
            "categoria_juguete": "juguetes",
            "puntos_comportamiento_requeridos": "muchos",
        },
        {
            "nombre": "Robot",
            "categoria_juguete": "juguetes",
            "puntos_comportamiento_requeridos": "",
        },
    ],
)
@patch("routes.regalos.Regalo.save")
def test_post_crear_regalo_rechaza_datos_invalidos(mock_save, client, data):
    response = client.post("/regalos/nuevo", data=data)

    assert response.status_code == 400
    assert b'role="alert"' in response.data
    mock_save.assert_not_called()
