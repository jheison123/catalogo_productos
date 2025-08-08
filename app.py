from flask import Flask, render_template, request, redirect, url_for, jsonify
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)

# Configuración base de datos
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///productos.db'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
db = SQLAlchemy(app)

# Modelo de la tabla
class Producto(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(50), nullable=False)
    nombre = db.Column(db.String(200), nullable=False)
    marca = db.Column(db.String(100))
    precio = db.Column(db.Float)
    proveedor = db.Column(db.String(150))
    imagen = db.Column(db.String(200))

# Ruta principal con buscador dinámico
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/buscar', methods=['GET'])
def buscar():
    query = request.args.get('q', '')
    resultados = Producto.query.filter(
        Producto.nombre.ilike(f'%{query}%') |
        Producto.codigo.ilike(f'%{query}%') |
        Producto.marca.ilike(f'%{query}%') |
        Producto.proveedor.ilike(f'%{query}%')
    ).all()
    
    data = []
    for p in resultados:
        data.append({
            'codigo': p.codigo,
            'nombre': p.nombre,
            'marca': p.marca,
            'precio': p.precio,
            'proveedor': p.proveedor,
            'imagen': p.imagen
        })
    return jsonify(data)

@app.route('/agregar', methods=['GET', 'POST'])
def agregar():
    if request.method == 'POST':
        codigo = request.form['codigo']
        nombre = request.form['nombre']
        marca = request.form['marca']
        precio = float(request.form['precio'])
        proveedor = request.form['proveedor']
        
        imagen = None
        if 'imagen' in request.files:
            file = request.files['imagen']
            if file.filename != '':
                imagen = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
                file.save(imagen)

        nuevo_producto = Producto(
            codigo=codigo,
            nombre=nombre,
            marca=marca,
            precio=precio,
            proveedor=proveedor,
            imagen=imagen
        )
        db.session.add(nuevo_producto)
        db.session.commit()
        return redirect(url_for('index'))

    return render_template('add.html')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(host='0.0.0.0', debug=True)
