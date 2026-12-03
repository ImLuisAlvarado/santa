from flask import request, redirect, render_template, url_for, abort, flash
from mysql.connector import IntegrityError, errorcode

from entities.regalo import Regalo


def routes_regalos(app):
    @app.route("/regalos", methods=["GET"])
    def list_regalos():
        regalos = Regalo.get_all()
        return render_template("regalos.html", regalos=regalos)

    @app.route("/regalos/<int:id_regalo>/eliminar", methods=["POST"])
    def delete_regalo(id_regalo):
        if not Regalo.get_by_id(id_regalo):
            abort(404)
        try:
            Regalo.delete(id_regalo)
        except IntegrityError as error:
            if error.errno != errorcode.ER_ROW_IS_REFERENCED_2:
                raise
            flash(
                "No se puede eliminar este regalo porque está incluido en una carta.",
                "error",
            )
        else:
            flash("Regalo eliminado.", "success")
        return redirect(url_for("list_regalos"))

    @app.route("/regalos/<int:id_regalo>/editar", methods=["GET", "POST"])
    def edit_regalo(id_regalo):
        regalo_actual = Regalo.get_by_id(id_regalo)
        if not regalo_actual:
            abort(404)

        if request.method == "GET":
            return render_template(
                "regalo_form.html",
                regalo=regalo_actual,
                error=None,
            )

        form_data = {
            "nombre": request.form.get("nombre", ""),
            "descripcion": request.form.get("descripcion", ""),
            "categoria_juguete": request.form.get("categoria_juguete", ""),
            "puntos_comportamiento_requeridos": request.form.get(
                "puntos_comportamiento_requeridos", "0"
            ),
        }
        try:
            regalo = Regalo(id_regalo=id_regalo, **form_data)
        except ValueError as error:
            form_data["id_regalo"] = id_regalo
            return render_template(
                "regalo_form.html", regalo=form_data, error=str(error)
            ), 400
        regalo.update()
        return redirect(url_for("list_regalos"))

    @app.route("/regalos/nuevo", methods=["GET"])
    def new_regalo():
        return render_template("regalo_form.html", regalo={}, error=None)

    def persist_regalo():
        form_data = {
            "nombre": request.form.get("nombre", ""),
            "descripcion": request.form.get("descripcion", ""),
            "categoria_juguete": request.form.get("categoria_juguete", ""),
            "puntos_comportamiento_requeridos": request.form.get(
                "puntos_comportamiento_requeridos", "0"
            ),
        }
        try:
            regalo = Regalo(**form_data)
        except ValueError as error:
            return render_template(
                "regalo_form.html", regalo=form_data, error=str(error)
            ), 400
        regalo.save()
        return redirect("/regalos")

    @app.route("/regalos/nuevo", methods=["POST"])
    def create_regalo():
        return persist_regalo()

    @app.route("/regalo", methods=["POST"])
    def save_regalo():
        return persist_regalo()
