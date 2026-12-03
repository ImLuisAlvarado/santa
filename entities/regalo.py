from persistence.db import fetch_all, fetch_one, execute


class Regalo:
    def __init__(self, nombre, descripcion, categoria_juguete,
                puntos_comportamiento_requeridos=0, id_regalo=None):
        nombre = nombre.strip() if isinstance(nombre, str) else ""
        categoria_juguete = (
            categoria_juguete.strip() if isinstance(categoria_juguete, str) else ""
        )
        if not nombre:
            raise ValueError("El nombre es obligatorio.")
        if len(nombre) > 100:
            raise ValueError("El nombre no puede superar los 100 caracteres.")
        if not categoria_juguete:
            raise ValueError("La categoría es obligatoria.")
        if len(categoria_juguete) > 60:
            raise ValueError("La categoría no puede superar los 60 caracteres.")
        try:
            puntos_comportamiento_requeridos = int(puntos_comportamiento_requeridos)
        except (TypeError, ValueError):
            raise ValueError("Los puntos requeridos deben ser un número entero.")
        if puntos_comportamiento_requeridos < 0:
            raise ValueError("Los puntos requeridos no pueden ser negativos.")

        self.id_regalo = id_regalo
        self.nombre = nombre
        self.descripcion = descripcion
        self.categoria_juguete = categoria_juguete
        self.puntos_comportamiento_requeridos = puntos_comportamiento_requeridos

    def save(self):
        self.id_regalo = execute(
            "INSERT INTO regalos (nombre, descripcion, categoria_juguete, "
            "puntos_comportamiento_requeridos) VALUES (%s, %s, %s, %s)",
            (self.nombre, self.descripcion, self.categoria_juguete,
            self.puntos_comportamiento_requeridos),
        )
        return self.id_regalo

    def update(self):
        if self.id_regalo is None:
            raise ValueError("El id_regalo es obligatorio para actualizar un regalo.")
        execute(
            "UPDATE regalos SET nombre = %s, descripcion = %s, "
            "categoria_juguete = %s, puntos_comportamiento_requeridos = %s "
            "WHERE id_regalo = %s",
            (
                self.nombre,
                self.descripcion,
                self.categoria_juguete,
                self.puntos_comportamiento_requeridos,
                self.id_regalo,
            ),
        )

    @staticmethod
    def delete(id_regalo):
        execute("DELETE FROM regalos WHERE id_regalo = %s", (id_regalo,))

    @staticmethod
    def get_all():
        return fetch_all("SELECT * FROM regalos ORDER BY nombre")

    @staticmethod
    def get_by_id(id_regalo):
        return fetch_one("SELECT * FROM regalos WHERE id_regalo = %s", (id_regalo,))
