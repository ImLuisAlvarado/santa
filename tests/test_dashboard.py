import re
from datetime import datetime

import pytest
from flask import render_template

from app import app


def nino(id_, nombre, lista, pais="México"):
    return {"id_nino": id_, "nombre": nombre, "lista": lista, "pais": pais}


def carta(id_, nombre, fecha, estado="recibida", lista="lista_buena"):
    return {
        "id_carta": id_,
        "nino": nombre,
        "pais": "México",
        "lista": lista,
        "estado_preparacion": estado,
        "fecha_recepcion": fecha,
        "total_regalos": 1,
    }


def render(ninos=(), cartas=(), regalos=(), duendes=()):
    with app.test_request_context("/"):
        return render_template(
            "index.html",
            ninos=list(ninos),
            cartas=list(cartas),
            regalos=list(regalos),
            duendes=list(duendes),
        )


def numero(html, etiqueta):
    """Extrae el número que aparece después de una etiqueta, p. ej. 'Lista buena: 3'."""
    m = re.search(rf"{etiqueta}:\s*(\d+)", html)
    assert m, f"No se encontró '{etiqueta}' en el HTML"
    return int(m.group(1))



def test_conteos_de_lista_buena_y_mala_no_estan_invertidos():
    ninos = [
        nino(1, "Ana", "lista_buena"),
        nino(2, "Beto", "lista_buena"),
        nino(3, "Carla", "lista_buena"),
        nino(4, "Dani", "lista_mala"),
    ]
    html = render(ninos=ninos)

    assert numero(html, "Lista buena") == 3
    assert numero(html, "Lista mala") == 1


def test_porcentaje_y_barra_coinciden_con_los_buenos():
    ninos = [
        nino(1, "Ana", "lista_buena"),
        nino(2, "Beto", "lista_buena"),
        nino(3, "Carla", "lista_buena"),
        nino(4, "Dani", "lista_mala"),
    ]
    html = render(ninos=ninos)

    assert "75% buenos" in html
    assert 'value="3"' in html and 'max="4"' in html


def test_sin_ninos_muestra_estados_vacios():
    html = render()

    assert "Aún no hay niños registrados." in html
    assert "No hay niños registrados actualmente." in html
    assert "No hay cartas registradas todavía." in html
    assert "Cuando lleguen cartas" in html
    assert "<meter" not in html  


def test_tarjetas_de_resumen_muestran_los_totales():
    html = render(
        ninos=[nino(1, "Ana", "lista_buena"), nino(2, "Beto", "lista_mala")],
        cartas=[carta(1, "Ana", datetime(2026, 12, 1))],
        regalos=[{}, {}, {}],
        duendes=[{}, {}],
    )

    def valor(stat):
        m = re.search(
            rf'data-stat="{stat}".*?stat-card__value">\s*(\d+)', html, re.S
        )
        assert m, f"No se encontró la tarjeta {stat}"
        return int(m.group(1))

    assert valor("ninos") == 2
    assert valor("cartas") == 1
    assert valor("regalos") == 3
    assert valor("duendes") == 2


def test_cartas_se_agrupan_por_estado():
    cartas = [
        carta(1, "Ana", datetime(2026, 12, 1), estado="recibida"),
        carta(2, "Beto", datetime(2026, 12, 2), estado="recibida"),
        carta(3, "Carla", datetime(2026, 12, 3), estado="empacada"),
    ]
    html = render(
        ninos=[nino(1, "Ana", "lista_buena")], cartas=cartas
    )

    m = re.search(
        r'data-estado="recibida".*?pipeline__count">\s*(\d+)', html, re.S
    )
    assert m and int(m.group(1)) == 2
    m = re.search(
        r'data-estado="empacada".*?pipeline__count">\s*(\d+)', html, re.S
    )
    assert m and int(m.group(1)) == 1


def test_ultimas_cartas_son_maximo_cinco_y_la_mas_reciente_va_primero():
    cartas = [
        carta(i, f"Niño{i}", datetime(2026, 12, i)) for i in range(1, 8)
    ]
    html = render(ninos=[nino(1, "Niño1", "lista_buena")], cartas=cartas)

    enlaces = re.findall(r'href="/cartas/(\d+)"', html)
    assert len(enlaces) == 5
    assert enlaces[0] == "7"          
    assert "1" not in enlaces         



def test_ninos_sin_carta_se_listan():
    ninos = [
        nino(1, "Ana", "lista_buena"),
        nino(2, "Beto", "lista_buena"),
        nino(3, "Carla", "lista_mala"),
    ]
    cartas = [carta(1, "Ana", datetime(2026, 12, 1))]
    html = render(ninos=ninos, cartas=cartas)

    assert "2 de 3 aún no tienen carta." in html
    assert "Beto" in html and "Carla" in html


def test_todos_los_ninos_con_carta():
    ninos = [nino(1, "Ana", "lista_buena")]
    cartas = [carta(1, "Ana", datetime(2026, 12, 1))]
    html = render(ninos=ninos, cartas=cartas)

    assert "Todos los niños tienen carta." in html


def test_ninos_sin_carta_muestra_solo_cinco_y_resume_el_resto():
    ninos = [nino(i, f"Niño{i}", "lista_buena") for i in range(1, 8)]
    html = render(ninos=ninos)

    assert "7 de 7 aún no tienen carta." in html
    assert "y 2 más…" in html