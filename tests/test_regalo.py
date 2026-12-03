import os
from unittest.mock import patch

import pytest
from flask import Flask
from mysql.connector import IntegrityError, errorcode

from entities.regalo import Regalo
from routes.regalos import routes_regalos


@pytest.fixture
def client():
    app = Flask(__name__, template_folder=os.path.abspath("templates"))
    app.secret_key = "test_secret_key"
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
    assert b'method="POST"' in response.data
    assert b'/regalos/1/eliminar' in response.data
    assert b"confirm(" in response.data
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


@patch(
    "routes.regalos.Regalo.get_by_id",
    return_value={
        "id_regalo": 7,
        "nombre": "Robot armable",
        "descripcion": "Kit original",
        "categoria_juguete": "electrónica",
        "puntos_comportamiento_requeridos": 50,
    },
)
def test_get_editar_regalo_precarga_datos(mock_get_by_id, client):
    response = client.get("/regalos/7/editar")

    assert response.status_code == 200
    assert b'value="Robot armable"' in response.data
    assert b'value="electr\xc3\xb3nica"' in response.data
    assert b"Kit original" in response.data
    assert b'action="/regalos/7/editar"' in response.data
    mock_get_by_id.assert_called_once_with(7)


@patch("routes.regalos.Regalo.update", autospec=True)
@patch(
    "routes.regalos.Regalo.get_by_id",
    return_value={
        "id_regalo": 7,
        "nombre": "Robot armable",
        "descripcion": "Kit original",
        "categoria_juguete": "electrónica",
        "puntos_comportamiento_requeridos": 50,
    },
)
def test_post_editar_regalo_actualiza_y_redirige(mock_get_by_id, mock_update, client):
    response = client.post(
        "/regalos/7/editar",
        data={
            "nombre": "Robot avanzado",
            "descripcion": "Kit actualizado",
            "categoria_juguete": "electrónica",
            "puntos_comportamiento_requeridos": "65",
        },
    )

    assert response.status_code == 302
    assert response.headers["Location"] == "/regalos"
    mock_get_by_id.assert_called_once_with(7)
    mock_update.assert_called_once()
    regalo = mock_update.call_args.args[0]
    assert regalo.id_regalo == 7
    assert regalo.nombre == "Robot avanzado"
    assert regalo.descripcion == "Kit actualizado"
    assert regalo.puntos_comportamiento_requeridos == 65


@patch("routes.regalos.Regalo.get_by_id", return_value=None)
def test_editar_regalo_inexistente_responde_404(mock_get_by_id, client):
    response = client.get("/regalos/99/editar")

    assert response.status_code == 404
    mock_get_by_id.assert_called_once_with(99)


@patch("routes.regalos.Regalo.update")
@patch(
    "routes.regalos.Regalo.get_by_id",
    return_value={
        "id_regalo": 7,
        "nombre": "Robot armable",
        "descripcion": "Kit original",
        "categoria_juguete": "electrónica",
        "puntos_comportamiento_requeridos": 50,
    },
)
def test_post_editar_regalo_rechaza_puntos_invalidos(
    mock_get_by_id, mock_update, client
):
    response = client.post(
        "/regalos/7/editar",
        data={
            "nombre": "Robot avanzado",
            "descripcion": "Kit actualizado",
            "categoria_juguete": "electrónica",
            "puntos_comportamiento_requeridos": "-1",
        },
    )

    assert response.status_code == 400
    assert b'role="alert"' in response.data
    assert b'value="-1"' in response.data
    mock_get_by_id.assert_called_once_with(7)
    mock_update.assert_not_called()


@patch("entities.regalo.execute")
def test_update_regalo_sin_id_lanza_error(mock_execute):
    regalo = Regalo(
        nombre="Robot",
        descripcion="",
        categoria_juguete="electrónica",
    )

    with pytest.raises(ValueError, match="id_regalo"):
        regalo.update()

    mock_execute.assert_not_called()


@patch("entities.regalo.execute")
def test_update_regalo_persiste_campos(mock_execute):
    regalo = Regalo(
        id_regalo=7,
        nombre="Robot actualizado",
        descripcion="Nueva descripción",
        categoria_juguete="electrónica",
        puntos_comportamiento_requeridos=65,
    )

    regalo.update()

    mock_execute.assert_called_once_with(
        "UPDATE regalos SET nombre = %s, descripcion = %s, "
        "categoria_juguete = %s, puntos_comportamiento_requeridos = %s "
        "WHERE id_regalo = %s",
        ("Robot actualizado", "Nueva descripción", "electrónica", 65, 7),
    )


@patch(
    "routes.regalos.Regalo.get_by_id",
    return_value={"id_regalo": 7, "nombre": "Robot"},
)
@patch("routes.regalos.Regalo.delete")
def test_post_eliminar_regalo_redirige_y_muestra_confirmacion(
    mock_delete, mock_get_by_id, client
):
    response = client.post("/regalos/7/eliminar", follow_redirects=True)

    assert response.status_code == 200
    assert b"Regalo eliminado." in response.data
    assert b"flash-success" in response.data
    mock_get_by_id.assert_called_once_with(7)
    mock_delete.assert_called_once_with(7)


@patch("routes.regalos.Regalo.get_by_id", return_value=None)
@patch("routes.regalos.Regalo.delete")
def test_post_eliminar_regalo_inexistente_responde_404(
    mock_delete, mock_get_by_id, client
):
    response = client.post("/regalos/99/eliminar")

    assert response.status_code == 404
    mock_get_by_id.assert_called_once_with(99)
    mock_delete.assert_not_called()


@patch("routes.regalos.Regalo.delete")
def test_eliminar_regalo_no_acepta_get(mock_delete, client):
    response = client.get("/regalos/7/eliminar")

    assert response.status_code == 405
    mock_delete.assert_not_called()


@patch(
    "routes.regalos.Regalo.get_by_id",
    return_value={"id_regalo": 7, "nombre": "Robot"},
)
@patch(
    "routes.regalos.Regalo.delete",
    side_effect=IntegrityError(
        msg="Cannot delete or update a parent row",
        errno=errorcode.ER_ROW_IS_REFERENCED_2,
    ),
)
def test_post_eliminar_regalo_en_uso_muestra_error(
    mock_delete, mock_get_by_id, client
):
    response = client.post("/regalos/7/eliminar", follow_redirects=True)

    assert response.status_code == 200
    assert (
        "No se puede eliminar este regalo porque está incluido en una carta."
        .encode()
        in response.data
    )
    assert b"flash-error" in response.data
    mock_get_by_id.assert_called_once_with(7)
    mock_delete.assert_called_once_with(7)


@patch(
    "routes.regalos.Regalo.get_by_id",
    return_value={"id_regalo": 7, "nombre": "Robot"},
)
@patch(
    "routes.regalos.Regalo.delete",
    side_effect=IntegrityError(msg="Unexpected integrity error", errno=1062),
)
def test_post_eliminar_regalo_propaga_otros_errores_de_integridad(
    mock_delete, mock_get_by_id, client
):
    with pytest.raises(IntegrityError):
        client.post("/regalos/7/eliminar")

    mock_get_by_id.assert_called_once_with(7)
    mock_delete.assert_called_once_with(7)


@patch("entities.regalo.execute")
def test_delete_regalo_ejecuta_delete_por_id(mock_execute):
    Regalo.delete(7)

    mock_execute.assert_called_once_with(
        "DELETE FROM regalos WHERE id_regalo = %s", (7,)
    )
