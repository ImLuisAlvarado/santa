import os
from unittest.mock import patch
import pytest
from flask import Flask
from entities.nino import Nino
from routes.ninos import routes_ninos


@pytest.fixture
def client():
    template_dir = os.path.abspath("templates")
    app = Flask(__name__, template_folder=template_dir)
    app.secret_key = "test_secret_key"
    app.config["TESTING"] = True
    routes_ninos(app)
    with app.test_client() as test_client:
        yield test_client


def test_clasificacion_lista_buena():
    nino = Nino(nombre="Manuel", direccion="Av. Serdán 123", pais="México", puntos_comportamiento=85)
    assert nino.lista == "lista_buena"


def test_clasificacion_lista_mala():
    nino = Nino(nombre="Manolo", direccion="Calle 10 #45", pais="México", puntos_comportamiento=35)
    assert nino.lista == "lista_mala"


def test_validacion_campos_obligatorios_y_puntos():
    with pytest.raises(ValueError, match="nombre"):
        Nino(nombre="", direccion="Av. Serdán 123", pais="México", puntos_comportamiento=50)

    with pytest.raises(ValueError, match="puntos"):
        Nino(nombre="Pedro", direccion="Calle 5", pais="México", puntos_comportamiento=-5)

    with pytest.raises(ValueError, match="puntos"):
        Nino(nombre="Elena", direccion="Calle 8", pais="México", puntos_comportamiento=120)


@patch("entities.nino.execute", return_value=10)
def test_save_nino_nuevo(mock_execute):
    nino = Nino(nombre="Camila", direccion="Col. Centro 12", pais="México", puntos_comportamiento=90)
    id_generado = nino.save()

    assert id_generado == 10
    assert nino.id_nino == 10
    assert nino.lista == "lista_buena"
    mock_execute.assert_called_once()


@patch("entities.nino.execute", return_value=1)
def test_update_nino_existente(mock_execute):
    nino = Nino(id_nino=3, nombre="Camila", direccion="Col. Centro 12", pais="México", puntos_comportamiento=25)
    nino.update()

    assert nino.lista == "lista_mala"
    mock_execute.assert_called_once()


def test_update_nino_sin_id_lanza_error():
    nino = Nino(nombre="Camila", direccion="Col. Centro 12", pais="México", puntos_comportamiento=25)
    with pytest.raises(ValueError, match="id_nino"):
        nino.update()


@patch("entities.nino.fetch_all", return_value=[
    {"id_nino": 1, "nombre": "Manuel", "direccion": "Av. Serdán 123", "pais": "México", "puntos_comportamiento": 90}
])
def test_get_all_ninos(mock_fetch):
    resultado = Nino.get_all()
    assert len(resultado) == 1
    assert resultado[0]["nombre"] == "Manuel"
    mock_fetch.assert_called_once()


@patch("entities.nino.fetch_one", return_value={
    "id_nino": 1, "nombre": "Manuel", "direccion": "Av. Serdán 123", "pais": "México", "puntos_comportamiento": 90
})
def test_get_by_id_nino(mock_fetch):
    nino = Nino.get_by_id(1)
    assert nino["id_nino"] == 1
    assert nino["nombre"] == "Manuel"
    mock_fetch.assert_called_once()


@patch("entities.nino.execute")
def test_delete_nino(mock_execute):
    Nino.delete(3)
    mock_execute.assert_called_once()


@patch("routes.ninos.Nino.get_all", return_value=[])
def test_get_lista_ninos(mock_ninos, client):
    response = client.get("/ninos")
    assert response.status_code == 200


def test_get_formulario_nuevo_nino(client):
    response = client.get("/ninos/nuevo")
    assert response.status_code == 200


@patch("routes.ninos.Nino.save")
def test_post_crear_nino(mock_save, client):
    response = client.post(
        "/ninos/nuevo",
        data={
            "nombre": "Sofia",
            "direccion": "Calle 20 #10",
            "pais": "México",
            "puntos_comportamiento": "85",
        },
    )
    assert response.status_code == 302
    mock_save.assert_called_once()


@patch("routes.ninos.Nino.save")
def test_post_crear_nino_puntos_invalidos(mock_save, client):
    response = client.post(
        "/ninos/nuevo",
        data={
            "nombre": "Sofia",
            "direccion": "Calle 20 #10",
            "pais": "México",
            "puntos_comportamiento": "150",
        },
    )
    assert response.status_code == 400
    mock_save.assert_not_called()


@patch("routes.ninos.Nino.get_by_id")
def test_get_editar_nino(mock_get_by_id, client):
    mock_get_by_id.return_value = {
        "id_nino": 1,
        "nombre": "Manuel",
        "direccion": "Av. Serdán 123",
        "pais": "México",
        "puntos_comportamiento": 90,
    }
    response = client.get("/ninos/editar/1")
    assert response.status_code == 200


@patch("routes.ninos.Nino.update")
@patch("routes.ninos.Nino.get_by_id")
def test_post_editar_nino(mock_get_by_id, mock_update, client):
    mock_get_by_id.return_value = {
        "id_nino": 1,
        "nombre": "Manuel",
        "direccion": "Av. Serdán 123",
        "pais": "México",
        "puntos_comportamiento": 90,
    }
    response = client.post(
        "/ninos/editar/1",
        data={
            "nombre": "Manuel Editado",
            "direccion": "Calle Reforma 50",
            "pais": "México",
            "puntos_comportamiento": "40",
        },
    )
    assert response.status_code == 302
    mock_update.assert_called_once()


@patch("routes.ninos.Nino.delete")
def test_post_eliminar_nino(mock_delete, client):
    response = client.post("/ninos/eliminar/1")
    assert response.status_code == 302
    mock_delete.assert_called_once_with(1)