from unittest.mock import patch
import pytest
from entities.duende import Duende, ESPECIALIDADES


def test_crear_duende_valido():
    duende = Duende(nombre="Pipo", especialidad="carpintero")
    assert duende.nombre == "Pipo"
    assert duende.especialidad == "carpintero"
    assert duende.id_carta_asignada is None


def test_nombre_se_limpia_de_espacios():
    duende = Duende(nombre="  Pipo  ", especialidad="empaque")
    assert duende.nombre == "Pipo"


@pytest.mark.parametrize("especialidad", ESPECIALIDADES)
def test_acepta_todas_las_especialidades(especialidad):
    assert Duende(nombre="Tuli", especialidad=especialidad).especialidad == especialidad


def test_especialidad_invalida():
    with pytest.raises(ValueError, match="Especialidad invalida"):
        Duende(nombre="Pipo", especialidad="cocinero")


@pytest.mark.parametrize("nombre", ["", "   ", None])
def test_nombre_obligatorio(nombre):
    with pytest.raises(ValueError, match="nombre"):
        Duende(nombre=nombre, especialidad="carpintero")


@patch("entities.duende.execute", return_value=7)
def test_save_duende(mock_execute):
    duende = Duende(nombre="Nieve", especialidad="empaque")
    assert duende.save() == 7
    assert duende.id_duende == 7
    mock_execute.assert_called_once()


@patch("entities.duende.fetch_all", return_value=[
    {"id_duende": 1, "nombre": "Pipo", "nino_asignado": "Manuel"}
])
def test_get_all_duendes(mock_fetch):
    resultado = Duende.get_all()
    assert len(resultado) == 1
    assert resultado[0]["nino_asignado"] == "Manuel"
    mock_fetch.assert_called_once()


@patch("entities.duende.fetch_one", return_value={"id_duende": 1, "nombre": "Pipo"})
def test_get_by_id_duende(mock_fetch):
    duende = Duende.get_by_id(1)
    assert duende["nombre"] == "Pipo"
    mock_fetch.assert_called_once()


@patch("entities.duende.fetch_all", return_value=[{"id_duende": 3, "nombre": "Nieve"}])
def test_get_disponibles(mock_fetch):
    resultado = Duende.get_disponibles()
    assert resultado[0]["nombre"] == "Nieve"
    assert "IS NULL" in mock_fetch.call_args[0][0]


@patch("entities.duende.fetch_all", return_value=[{"id_duende": 1}])
def test_get_by_especialidad(mock_fetch):
    Duende.get_by_especialidad("carpintero")
    assert mock_fetch.call_args[0][1] == ("carpintero",)


@patch("entities.duende.fetch_all")
def test_get_by_especialidad_invalida(mock_fetch):
    with pytest.raises(ValueError, match="Especialidad invalida"):
        Duende.get_by_especialidad("cocinero")
    mock_fetch.assert_not_called()


@patch("entities.duende.fetch_all", return_value=[
    {"id_carta": 1, "nino": "Manuel", "estado_preparacion": "recibida"}
])
def test_cartas_pendientes(mock_fetch):
    resultado = Duende.cartas_pendientes()
    assert resultado[0]["nino"] == "Manuel"
    assert "cargada_en_trineo" in mock_fetch.call_args[0][0]


@patch("entities.duende.execute")
@patch("entities.duende.fetch_one")
def test_asignar_carta_existente(mock_fetch_one, mock_execute):
    mock_fetch_one.side_effect = [{"id_duende": 1}, {"id_carta": 3}]
    Duende.asignar(1, "3")

    assert mock_execute.call_count == 2
    assert mock_execute.call_args_list[0][0][1] == (3, 1)
    assert mock_execute.call_args_list[1][0][1] == (3,)


@patch("entities.duende.execute")
@patch("entities.duende.fetch_one", return_value={"id_duende": 1})
def test_asignar_vacio_libera_al_duende(mock_fetch_one, mock_execute):
    Duende.asignar(1, "")

    mock_execute.assert_called_once()
    assert mock_execute.call_args[0][1] == (None, 1)


@patch("entities.duende.execute")
@patch("entities.duende.fetch_one", return_value=None)
def test_asignar_duende_inexistente(mock_fetch_one, mock_execute):
    with pytest.raises(ValueError, match="Duende inexistente"):
        Duende.asignar(99, "1")
    mock_execute.assert_not_called()


@patch("entities.duende.execute")
@patch("entities.duende.fetch_one")
def test_asignar_carta_inexistente(mock_fetch_one, mock_execute):
    mock_fetch_one.side_effect = [{"id_duende": 1}, None]
    with pytest.raises(ValueError, match="Carta inexistente"):
        Duende.asignar(1, "99")
    mock_execute.assert_not_called()


@patch("entities.duende.execute")
@patch("entities.duende.fetch_one", return_value={"id_duende": 1})
def test_actualizar_duende(mock_fetch_one, mock_execute):
    Duende.actualizar(1, "  Pipo Jr  ", "electronica")
    assert mock_execute.call_args[0][1] == ("Pipo Jr", "electronica", 1)


@patch("entities.duende.execute")
@patch("entities.duende.fetch_one", return_value=None)
def test_actualizar_duende_inexistente(mock_fetch_one, mock_execute):
    with pytest.raises(ValueError, match="Duende inexistente"):
        Duende.actualizar(99, "Pipo", "carpintero")
    mock_execute.assert_not_called()


@pytest.mark.parametrize("nombre, especialidad", [
    ("", "carpintero"),
    ("   ", "carpintero"),
    ("Pipo", "cocinero"),
])
@patch("entities.duende.execute")
@patch("entities.duende.fetch_one", return_value={"id_duende": 1})
def test_actualizar_duende_datos_invalidos(mock_fetch_one, mock_execute, nombre, especialidad):
    with pytest.raises(ValueError):
        Duende.actualizar(1, nombre, especialidad)
    mock_execute.assert_not_called()


@patch("entities.duende.execute")
@patch("entities.duende.fetch_one", return_value={"id_duende": 1})
def test_eliminar_duende(mock_fetch_one, mock_execute):
    Duende.eliminar(1)
    mock_execute.assert_called_once()
    assert mock_execute.call_args[0][1] == (1,)


@patch("entities.duende.execute")
@patch("entities.duende.fetch_one", return_value=None)
def test_eliminar_duende_inexistente(mock_fetch_one, mock_execute):
    with pytest.raises(ValueError, match="Duende inexistente"):
        Duende.eliminar(99)
    mock_execute.assert_not_called()