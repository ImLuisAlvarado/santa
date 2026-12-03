from persistence.db import fetch_all, fetch_one, execute

ESPECIALIDADES = ('carpintero', 'electronica', 'empaque')


class Duende:
    def __init__(self, nombre, especialidad, id_carta_asignada=None, id_duende=None):
        if not nombre or not nombre.strip():
            raise ValueError('El nombre es obligatorio')
        if especialidad not in ESPECIALIDADES:
            raise ValueError('Especialidad invalida')
        self.id_duende = id_duende
        self.nombre = nombre.strip()
        self.especialidad = especialidad
        self.id_carta_asignada = id_carta_asignada

    def save(self):
        self.id_duende = execute(
            "INSERT INTO duendes (nombre, especialidad, id_carta_asignada) "
            "VALUES (%s, %s, %s)",
            (self.nombre, self.especialidad, self.id_carta_asignada),
        )
        return self.id_duende

    @staticmethod
    def get_all():
        return fetch_all(
            "SELECT d.*, n.nombre AS nino_asignado "
            "FROM duendes d "
            "LEFT JOIN cartas c ON c.id_carta = d.id_carta_asignada "
            "LEFT JOIN ninos n  ON n.id_nino = c.id_nino "
            "ORDER BY d.nombre")

    @staticmethod
    def get_by_id(id_duende):
        return fetch_one("SELECT * FROM duendes WHERE id_duende = %s", (id_duende,))

    @staticmethod
    def get_disponibles():
        """Duendes sin carta asignada."""
        return fetch_all(
            "SELECT * FROM duendes WHERE id_carta_asignada IS NULL "
            "ORDER BY nombre")

    @staticmethod
    def get_by_especialidad(especialidad):
        if especialidad not in ESPECIALIDADES:
            raise ValueError('Especialidad invalida')
        return fetch_all(
            "SELECT * FROM duendes WHERE especialidad = %s ORDER BY nombre",
            (especialidad,))

    @staticmethod
    def cartas_pendientes():
        """Cartas que todavia no van cargadas en el trineo."""
        return fetch_all(
            "SELECT c.id_carta, n.nombre AS nino, c.estado_preparacion "
            "FROM cartas c JOIN ninos n ON n.id_nino = c.id_nino "
            "WHERE c.estado_preparacion <> 'cargada_en_trineo' "
            "ORDER BY c.fecha_recepcion")

    @staticmethod
    def asignar(id_duende, id_carta):
        """id_carta vacio/None libera al duende."""
        if not Duende.get_by_id(id_duende):
            raise ValueError('Duende inexistente')
        id_carta = int(id_carta) if id_carta else None
        if id_carta is not None and not fetch_one(
                "SELECT id_carta FROM cartas WHERE id_carta = %s", (id_carta,)):
            raise ValueError('Carta inexistente')
        execute("UPDATE duendes SET id_carta_asignada = %s WHERE id_duende = %s",
                (id_carta, id_duende))
        if id_carta is not None:
            execute("UPDATE cartas SET estado_preparacion = 'en_taller' "
                    "WHERE id_carta = %s AND estado_preparacion = 'recibida'",
                    (id_carta,))

    @staticmethod
    def actualizar(id_duende, nombre, especialidad):
        if not Duende.get_by_id(id_duende):
            raise ValueError('Duende inexistente')
        if not nombre or not nombre.strip():
            raise ValueError('El nombre es obligatorio')
        if especialidad not in ESPECIALIDADES:
            raise ValueError('Especialidad invalida')
        execute("UPDATE duendes SET nombre = %s, especialidad = %s "
                "WHERE id_duende = %s",
                (nombre.strip(), especialidad, id_duende))

    @staticmethod
    def eliminar(id_duende):
        if not Duende.get_by_id(id_duende):
            raise ValueError('Duende inexistente')
        execute("DELETE FROM duendes WHERE id_duende = %s", (id_duende,))