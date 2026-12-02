from flask import request, redirect, render_template
from entities.regalo import Regalo

def routes_regalos(app):
    @app.route('/regalos', methods=['GET'])
    def list_regalos():
        regalos = Regalo.get_all()
        return render_template('regalos.html', regalos=regalos)

    @app.route('/regalo', methods=['POST'])
    def save_regalo():
        regalo = Regalo(nombre=request.form['nombre'],
                        descripcion=request.form.get('descripcion', ''),
                        categoria_juguete=request.form['categoria_juguete'],
                        puntos_comportamiento_requeridos=request.form.get(
                            'puntos_comportamiento_requeridos', 0))
        regalo.save()
        return redirect('/')