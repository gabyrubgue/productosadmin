print("hello")
# Programa principal de la aplicación Flask para la administración de productos, categorías, pedidos y servicios.
from flask import Flask, render_template, request, redirect, url_for, flash, session
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
import os
from werkzeug.utils import secure_filename
import pymysql  
import random
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from werkzeug.security import generate_password_hash
from flask import jsonify
# Extensiones permitidas para los archivos

app = Flask(__name__)
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
UPLOAD_FOLDER = 'static/uploads'  # Carpeta para imágenes de productos
UPLOAD_FOLDER = 'static/carrousel'  # Carpeta para imágenes del carrusel
UPLOAD_FOLDER_PRODUCTOS = os.path.join('static', 'uploads')
UPLOAD_FOLDER_CARROUSEL = os.path.join('static','carrousel')

app.config['UPLOAD_FOLDER_PRODUCTOS'] = UPLOAD_FOLDER_PRODUCTOS
app.config['UPLOAD_FOLDER_CARROUSEL'] = UPLOAD_FOLDER_CARROUSEL
app.secret_key = 'tu_clave_secreta'
app.config['JSONIFY_PRETTYPRINT_REGULAR'] = False



# Configuración de la base de datos
db_config = {
    'host': '127.0.0.1',
    'user': 'root',
    'password': '',
    'database': 'mi base datos'
}

# Función para obtener la conexión a la base de datos
def get_db_connection():
    connection = pymysql.connect(
        host='127.0.0.1',
        user='root',
        password='',
        database='mi base datos'
    )
    return connection


def get_db_connection():
    connection = mysql.connector.connect(
        host=db_config['host'],
        user=db_config['user'],
        password=db_config['password'],
        database=db_config['database']
    )
    return connection

def get_db_connection():
    return mysql.connector.connect(**db_config)

@app.route('/')
def home():
    return render_template('login.html')




@app.route('/profile')
def profile():
    # Verifica si el usuario ha iniciado sesión
    if 'usuario_id' not in session:
        flash('Por favor, inicia sesión para acceder a tu perfil.', 'error')
        return redirect(url_for('home'))  # Redirigir al inicio de sesión si no hay sesión activa

    usuario_id = session['usuario_id']  # Obtener el ID del usuario desde la sesión

    # Conexión a la base de datos
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    # Consulta para obtener los datos del usuario
    cursor.execute('''
        SELECT id, nombre, email, fecha_registro
        FROM usuarioadmin
        WHERE id = %s
    ''', (usuario_id,))
    user_data = cursor.fetchone()

    # Cierra la conexión
    cursor.close()
    connection.close()

    if not user_data:
        flash('El perfil no se pudo cargar. Por favor, inténtalo más tarde.', 'error')
        return redirect(url_for('home'))

    # Renderiza la plantilla con los datos del usuario
    return render_template('profile.html', user=user_data)




@app.route('/login', methods=['POST'])
def login():
    email = request.form['email']
    password = request.form['password']

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute('SELECT * FROM usuarioadmin WHERE email = %s', (email,))
    user = cursor.fetchone()
    cursor.close()
    connection.close()

    if user and check_password_hash(user['clave'], password):
        session['usuario_id'] = user['id']
        flash('Inicio de sesión exitoso', 'success')
        return redirect(url_for('dashboard'))
    else:
        flash('Correo o clave incorrectos', 'danger')
        return redirect(url_for('home'))

@app.route('/dashboard')
def dashboard():
    if 'usuario_id' not in session:
        return redirect(url_for('home'))
    return render_template('dashboard.html')

@app.route('/reports')
def reports():
    return render_template('reports.html')

@app.route('/logout')
def logout():
    session.pop('usuario_id', None)
    flash('Cerraste sesión correctamente', 'success')
    return redirect(url_for('home'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        nombre = request.form['nombre']
        email = request.form['email']
        clave = request.form['clave']

        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute('SELECT * FROM usuarioadmin WHERE email = %s', (email,))
        existing_user = cursor.fetchone()

        if existing_user:
            flash('El correo ya está en uso. Por favor elige otro.', 'danger')
            cursor.close()
            connection.close()
            return redirect(url_for('register'))

        hashed_password = generate_password_hash(clave)

        try:
            cursor.execute(
                'INSERT INTO usuarioadmin (nombre, email, clave) VALUES (%s, %s, %s)',
                (nombre, email, hashed_password)
            )
            connection.commit()
            flash('Cuenta creada exitosamente', 'success')
            return redirect(url_for('home'))
        except mysql.connector.Error as err:
            flash(f'Error al crear la cuenta: {err}', 'danger')
        finally:
            cursor.close()
            connection.close()

    return render_template('register.html')

@app.route('/registrar-producto', methods=['GET'])
def registrar_producto():
    # Obtener las categorías de la base de datos
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT idCategoria, nombreCat FROM categoria")
    categorias = cursor.fetchall()
    cursor.close()
    connection.close()
    
    return render_template('registerproducto.html', categorias=categorias)



@app.route('/form-registrar-producto', methods=['POST'])
def form_registrar_producto():
    nombre_producto = request.form['nombre_producto']
    descripcion_producto = request.form['descripcion_producto']
    precio_producto = request.form['precio_producto']
    cantidad_disponible = request.form['cantidad_disponible']
    pais_de_origen = request.form['pais_de_origen']
    categoria_producto = request.form['categoria_producto']  # Capturar la categoría seleccionada
    
    foto_producto = request.files['foto_producto']
    filename = None
    if foto_producto and foto_producto.filename != '':
        filename = secure_filename(foto_producto.filename)
        # Asegúrate de que la imagen se guarde en la carpeta de productos
        filepath = os.path.join(app.config['UPLOAD_FOLDER_PRODUCTOS'], filename)
        foto_producto.save(filepath)

    try:
        # Inserción del nuevo producto en la base de datos
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute('''INSERT INTO producto (Nombre, Descripcion, Precio, cantidadDisponible, paisDeOrigen, idCategoria, imagen)
                          VALUES (%s, %s, %s, %s, %s, %s, %s)''',
                       (nombre_producto, descripcion_producto, precio_producto, cantidad_disponible, pais_de_origen, categoria_producto, filename))

        connection.commit()
        flash('Producto registrado exitosamente', 'success')
    except mysql.connector.Error as err:
        flash(f'Error al registrar el producto: {err}', 'danger')
    finally:
        cursor.close()
        connection.close()

    return redirect(url_for('registrar_producto'))


@app.route('/registerCat', methods=['GET', 'POST'])
def registerCat():
    if request.method == 'POST':
        nueva_categoria = request.form['nueva_categoria']
        descripcion_categoria = request.form['descripcion_categoria']

        if not nueva_categoria or not descripcion_categoria:
            return render_template('registerCat.html', error="Datos incompletos")

        try:
            connection = get_db_connection()
            cursor = connection.cursor()

            # Verifica si la categoría ya existe
            cursor.execute("SELECT idCategoria FROM categoria WHERE nombreCat = %s", (nueva_categoria,))
            existing_categoria = cursor.fetchone()

            if existing_categoria:
                return render_template('registerCat.html', error="La categoría ya existe")

            # Inserta la nueva categoría
            cursor.execute(
                "INSERT INTO categoria (nombreCat, descripcionCat) VALUES (%s, %s)", 
                (nueva_categoria, descripcion_categoria)
            )
            connection.commit()

            return redirect(url_for('registerCat'))  # Redirige después de guardar

        except Exception as e:
            return render_template('error.html', error=str(e))

        finally:
            cursor.close()
            connection.close()

    else:
        try:
            # Conexión a la base de datos
            connection = get_db_connection()
            cursor = connection.cursor(dictionary=True)
        
            # Consulta para obtener las categorías
            cursor.execute("SELECT idCategoria, nombreCat, descripcionCat FROM categoria")
            categorias = cursor.fetchall()
        
            cursor.close()
            connection.close()

            return render_template('registerCat.html', categorias=categorias)

        except Exception as e:
            return render_template("error.html", error=str(e))


@app.route('/guardar_categoria', methods=['POST'])
def guardar_categoria():
    # Obtener datos enviados desde el formulario
    nueva_categoria = request.form.get("nueva_categoria")
    descripcion_categoria = request.form.get("descripcion_categoria")

    # Validación de los datos
    if not nueva_categoria or not descripcion_categoria:
        flash("Datos de categoría incompletos", "error")
        return redirect(url_for('registerCat'))  # Redirige a registerCat.html

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        # Verifica si la categoría ya existe
        cursor.execute("SELECT idCategoria FROM categoria WHERE nombreCat = %s", (nueva_categoria,))
        existing_categoria = cursor.fetchone()

        if existing_categoria:
            flash("La categoría ya existe", "error")
            return redirect(url_for('registerCat'))  # Redirige a registerCat.html

        # Inserta la nueva categoría
        cursor.execute(
            "INSERT INTO categoria (nombreCat, descripcionCat) VALUES (%s, %s)", 
            (nueva_categoria, descripcion_categoria)
        )
        connection.commit()

        # Obtén el ID de la nueva categoría
        cursor.execute("SELECT LAST_INSERT_ID()")
        nueva_categoria_id = cursor.fetchone()[0]

        flash("Categoría guardada con éxito", "success")
        return redirect(url_for('registerCat'))  # Redirige a registerCat.html

    except Exception as e:
        flash(f"Error: {str(e)}", "error")
        return redirect(url_for('registerCat'))  # Redirige a registerCat.html

    finally:
        cursor.close()
        connection.close()

@app.route('/listar_categorias', methods=['GET'])
def listar_categorias():
    try:
        # Conexión a la base de datos
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        
        # Consulta a la tabla categoría
        cursor.execute("SELECT idCategoria, nombreCat, descripcionCat FROM categoria")
        categorias = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        # Retornar las categorías como JSON
        return jsonify({"success": True, "categorias": categorias}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500



@app.route('/eliminar_categoria/<int:idCategoria>', methods=['POST'])
def eliminar_categoria(idCategoria):
    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        # Eliminar la categoría
        cursor.execute("DELETE FROM categoria WHERE idCategoria = %s", (idCategoria,))
        connection.commit()

        return redirect(url_for('registerCat'))  # Redirige después de eliminar

    except Exception as e:
        return render_template("error.html", error=str(e))

    finally:
        cursor.close()
        connection.close()






@app.route('/editar_categoria/<int:idCategoria>', methods=['GET', 'POST'])
def editar_categoria(idCategoria):
    if request.method == 'POST':
        nuevo_nombre = request.form.get("nombreCat")
        nueva_descripcion = request.form.get("descripcionCat")
        
        if not nuevo_nombre or not nueva_descripcion:
            return render_template("editar_categoria.html", error="Nombre y descripción son obligatorios.", categoria={'idCategoria': idCategoria, 'nombreCat': nuevo_nombre, 'descripcionCat': nueva_descripcion})

        try:
            connection = get_db_connection()
            cursor = connection.cursor()
            cursor.execute(
                "UPDATE categoria SET nombreCat = %s, descripcionCat = %s WHERE idCategoria = %s",
                (nuevo_nombre, nueva_descripcion, idCategoria)
            )
            connection.commit()
            return redirect(url_for('registerCat'))  # Redirigir a la página de lista después de editar
        except Exception as e:
            return render_template("editar_categoria.html", error=str(e), categoria={'idCategoria': idCategoria, 'nombreCat': nuevo_nombre, 'descripcionCat': nueva_descripcion})
        finally:
            cursor.close()
            connection.close()
    else:
        try:
            connection = get_db_connection()
            cursor = connection.cursor()
            cursor.execute("SELECT * FROM categoria WHERE idCategoria = %s", (idCategoria,))
            categoria = cursor.fetchone()

            if not categoria:
                # Manejar caso de categoría no encontrada
                return render_template("error.html", error=f"No se encontró la categoría con ID {idCategoria}.")

            # Asegurarse de que los datos se devuelvan como un diccionario para Jinja2
            categoria_dict = {
                'idCategoria': categoria[0],
                'nombreCat': categoria[1],
                'descripcionCat': categoria[2]
            }
            return render_template("editar_categoria.html", categoria=categoria_dict)
        except Exception as e:
            return render_template("error.html", error=str(e))
        finally:
            cursor.close()
            connection.close()





@app.route('/product_list', methods=['GET'])
def product_list():
    # Obtén el término de búsqueda desde los parámetros GET
    busqueda = request.args.get('buscar', '')  # Si no hay búsqueda, será una cadena vacía

    # Conexión a la base de datos
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    # Consulta SQL que filtra por nombre, descripción, país de origen y agrega la categoría
    if busqueda:
        # Consulta con filtros y join a la tabla categoria
        cursor.execute('''
            SELECT p.*, c.nombreCat 
            FROM producto p
            JOIN categoria c ON p.idCategoria = c.idCategoria
            WHERE p.Nombre LIKE %s OR p.Descripcion LIKE %s OR p.paisDeOrigen LIKE %s
        ''', (f'%{busqueda}%', f'%{busqueda}%', f'%{busqueda}%'))
    else:
        # Consulta sin filtros (todos los productos con sus categorías)
        cursor.execute('''
            SELECT p.*, c.nombreCat 
            FROM producto p
            JOIN categoria c ON p.idCategoria = c.idCategoria
        ''')

    productos = cursor.fetchall()
    cursor.close()
    connection.close()

    # Renderiza la plantilla product_list.html y pasa los productos
    return render_template('product_list.html', productos=productos, busqueda=busqueda)



@app.route('/producto/modificar_estado/<int:id>', methods=['POST'])
def modificar_estado_producto(id):
    connection = get_db_connection()
    cursor = connection.cursor()
    
    # Actualizamos el estado del producto a 'No disponible'
    cursor.execute('UPDATE producto SET Estado = %s WHERE idProducto = %s', ('No disponible', id))
    connection.commit()
    
    cursor.close()
    connection.close()

    flash('Estado del producto actualizado a No disponible', 'warning')
    return redirect(url_for('product_list'))




@app.route('/producto/<int:id>')
def ver_detalles_producto(id):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute('SELECT * FROM producto WHERE idProducto = %s', (id,))
    producto = cursor.fetchone()
    cursor.close()
    connection.close()

    return render_template('detalle_producto.html', producto=producto)


@app.route('/producto/editar/<int:id>', methods=['GET', 'POST'])
def editar_producto(id):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    
    # Obtener las categorías para el select en el formulario
    cursor.execute('SELECT idCategoria, nombreCat FROM categoria')  # Ajusta el nombre de la tabla y columna según tu estructura
    categorias = cursor.fetchall()

    if request.method == 'POST':
        nombre = request.form['nombre']
        descripcion = request.form['descripcion']
        precio = request.form['precio']
        cantidad_disponible = request.form['cantidad_disponible']
        pais_origen = request.form['pais_origen']
        estado = request.form['estado']
        categoria_producto = request.form['categoria_producto']  # Obtener la categoría seleccionada
        
        # Verificar si se subió una nueva imagen
        imagen = None
        if 'imagen' in request.files and request.files['imagen'].filename != '':
            file = request.files['imagen']
            imagen = secure_filename(file.filename)
            
            # Ruta de la carpeta donde se guardarán las imágenes
            upload_folder = app.config['UPLOAD_FOLDER_PRODUCTOS']
            
            # Crear la carpeta si no existe
            if not os.path.exists(upload_folder):
                os.makedirs(upload_folder)
            
            # Guardar la imagen
            file.save(os.path.join(upload_folder, imagen))
        
        # Actualizar la base de datos
        if imagen:
            cursor.execute('''
                UPDATE producto SET Nombre = %s, Descripcion = %s, Precio = %s, 
                cantidadDisponible = %s, paisDeOrigen = %s, Estado = %s, imagen = %s, idCategoria = %s
                WHERE idProducto = %s
            ''', (nombre, descripcion, precio, cantidad_disponible, pais_origen, estado, imagen, categoria_producto, id))
        else:
            cursor.execute('''
                UPDATE producto SET Nombre = %s, Descripcion = %s, Precio = %s, 
                cantidadDisponible = %s, paisDeOrigen = %s, Estado = %s, idCategoria = %s
                WHERE idProducto = %s
            ''', (nombre, descripcion, precio, cantidad_disponible, pais_origen, estado, categoria_producto, id))
        
        connection.commit()
        flash('Producto actualizado correctamente', 'success')
    
    # Obtener los datos actuales del producto
    cursor.execute('SELECT idProducto, Nombre, Descripcion, Precio, cantidadDisponible, paisDeOrigen, Estado, imagen, idCategoria FROM producto WHERE idProducto = %s', (id,))
    producto = cursor.fetchone()
    
    cursor.close()
    connection.close()
    
    return render_template('editar_producto.html', producto=producto, categorias=categorias)




# Función para verificar extensiones válidas
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/carrousel', methods=['GET', 'POST'])
def carrousel():
    if request.method == 'POST':
        # Manejar la subida de imagen
        if 'imagen' not in request.files:
            flash("No se encontró el archivo en la solicitud.", "error")
            return redirect(url_for('carrousel'))
        
        file = request.files['imagen']
        if file.filename == '':
            flash("No se seleccionó ningún archivo.", "error")
            return redirect(url_for('carrousel'))
        
        if file and allowed_file(file.filename):
            # Usar secure_filename para nombres seguros
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER_CARROUSEL'], filename)  # Usar la carpeta correcta
            
            # Crear el directorio si no existe
            os.makedirs(app.config['UPLOAD_FOLDER_CARROUSEL'], exist_ok=True)

            # Guardar el archivo en el sistema de archivos
            try:
                file.save(filepath)
            except Exception as e:
                flash(f"Error al guardar el archivo: {e}", "error")
                return redirect(url_for('carrousel'))
            
            # Guardar el nombre del archivo en la base de datos
            try:
                connection = get_db_connection()
                cursor = connection.cursor()
                cursor.execute('INSERT INTO imagenes_carrousel (imagen) VALUES (%s)', (filename,))
                connection.commit()
                cursor.close()
                connection.close()
            except Exception as e:
                flash(f"Error al guardar en la base de datos: {e}", "error")
                return redirect(url_for('carrousel'))

            flash('Imagen cargada correctamente.', 'success')
            return redirect(url_for('carrousel'))
        else:
            flash("Formato de archivo no permitido. Usa PNG, JPG, JPEG o GIF.", "error")
            return redirect(url_for('carrousel'))

    # Obtener imágenes de la base de datos y renderizar la página
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute('SELECT id, imagen FROM imagenes_carrousel')
    imagenes = cursor.fetchall()
    cursor.close()
    connection.close()

    return render_template('carrousel.html', imagenes=imagenes)


@app.route('/carrousel/imagenes', methods=['GET'])
def listar_imagenes_carrousel():
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute('SELECT id, imagen FROM imagenes_carrousel')
    imagenes = cursor.fetchall()
    cursor.close()
    connection.close()
    return render_template('carrousel.html', imagenes=imagenes)

@app.route('/carrousel/eliminar/<int:id>', methods=['POST'])
def eliminar_imagen_carrousel(id):
    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute('SELECT imagen FROM imagenes_carrousel WHERE id = %s', (id,))
    imagen = cursor.fetchone()

    if imagen:
        # Eliminar el archivo físicamente desde el directorio 'static/carrousel'
        filepath = os.path.join(app.config['UPLOAD_FOLDER_CARROUSEL'], imagen[0])
        if os.path.exists(filepath):
            os.remove(filepath)

        # Eliminar la imagen de la base de datos
        cursor.execute('DELETE FROM imagenes_carrousel WHERE id = %s', (id,))
        connection.commit()

    cursor.close()
    connection.close()
    flash('Imagen eliminada correctamente', 'success')
    return redirect(url_for('listar_imagenes_carrousel'))










#PEDIDOS

@app.route('/lista_pedidos', methods=['GET'])
def lista_pedidos():
    # Conexión a la base de datos
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    # Consulta para obtener los pedidos con datos básicos
    cursor.execute('''
        SELECT p.idPedido, p.fechPedido, p.estadoPedido, u.nombre 
        FROM pedido p
        JOIN usuario u ON p.idUsuario = u.idUsuario
    ''')
    
    pedidos = cursor.fetchall()
    cursor.close()
    connection.close()

    # Renderiza la plantilla para mostrar la lista de pedidos
    return render_template('lista_pedidos.html', pedidos=pedidos)





@app.route('/detalle_pedido/<int:idPedido>', methods=['GET'])
def detalle_pedido(idPedido):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    # Consulta para obtener los detalles del pedido
    cursor.execute('''
        SELECT p.*, u.nombre AS nombreCompleto, p.telefono, p.departamento, p.municipio, p.direccion
        FROM pedido p
        JOIN usuario u ON p.idUsuario = u.idUsuario
        WHERE p.idPedido = %s
    ''', (idPedido,))
    pedido = cursor.fetchone()

    if not pedido:
        flash("El pedido no existe o no tienes permiso para verlo.")
        return redirect(url_for('mis_pedidos'))

    # Consulta para obtener los productos del pedido
    cursor.execute('''
        SELECT 
            pr.Nombre AS nombreProducto, 
            pr.Precio, 
            dp.cantidad, 
            dp.precio AS precioTotal
        FROM 
            detalle_pedido dp
        JOIN 
            producto pr ON dp.idProducto = pr.idProducto
        WHERE 
            dp.idPedido = %s
    ''', (idPedido,))
    productos = cursor.fetchall()

    cursor.close()
    connection.close()

    # Verificación de productos
    if not productos:
        flash("No se encontraron productos para este pedido.")
    
    # Renderiza la plantilla con los detalles del pedido y los productos
    return render_template('detalle_pedido.html', pedido=pedido, productos=productos)






@app.route('/eliminar_pedido/<int:idPedido>', methods=['POST'])
def eliminar_pedido(idPedido):
    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        # Eliminar productos asociados al pedido en la tabla intermedia
        cursor.execute('DELETE FROM pedido_producto WHERE idPedido = %s', (idPedido,))
        # Eliminar el pedido
        cursor.execute('DELETE FROM pedido WHERE idPedido = %s', (idPedido,))

        connection.commit()
        flash('Pedido eliminado exitosamente', 'success')
    except mysql.connector.Error as err:
        flash(f'Error al eliminar el pedido: {err}', 'danger')
    finally:
        cursor.close()
        connection.close()

    return redirect(url_for('lista_pedidos'))  # Cambia a la página correspondiente


@app.route('/cambiar_estado_pedido/<int:idPedido>', methods=['POST'])
def cambiar_estado_pedido(idPedido):
    # Obtener el nuevo estado del formulario
    nuevo_estado = request.form.get('estadoPedido')

    if not nuevo_estado:
        flash("Debe proporcionar un estado válido para el pedido.", "error")
        return redirect(url_for('detalle_pedido', idPedido=idPedido))

    try:
        # Conexión a la base de datos
        connection = get_db_connection()
        cursor = connection.cursor()

        # Actualizar el estado del pedido en la base de datos
        cursor.execute('''
            UPDATE pedido
            SET estadoPedido = %s
            WHERE idPedido = %s
        ''', (nuevo_estado, idPedido))

        # Guardar los cambios y cerrar la conexión
        connection.commit()
        cursor.close()
        connection.close()

        # Mensaje de éxito
        flash("El estado del pedido se ha actualizado correctamente.", "success")

    except Exception as e:
        # Mensaje de error en caso de fallo
        flash("Hubo un error al intentar actualizar el estado del pedido. Intente nuevamente.", "error")
        print(f"Error: {e}")

    # Redirigir a la página de detalles del pedido
    return redirect(url_for('detalle_pedido', idPedido=idPedido))


#AGREGAR SERVICIOS

@app.route('/agregar_servicio', methods=['GET', 'POST'])
def agregar_servicio():
    if request.method == 'POST':
        # Obtener los datos del formulario
        nombre_servicio = request.form['nombreServ']
        descripcion_servicio = request.form['descripcionServ']

        # Conexión a la base de datos
        connection = get_db_connection()
        cursor = connection.cursor()

        # Insertar el nuevo servicio
        cursor.execute('''
            INSERT INTO servicio (nombreServ, descripcionServ)
            VALUES (%s, %s)
        ''', (nombre_servicio, descripcion_servicio))

        # Confirmar la transacción
        connection.commit()

        cursor.close()
        connection.close()

        flash('Servicio agregado exitosamente', 'success')
        return redirect(url_for('agregar_servicio'))  # Redirige para ver el servicio agregado

    # Si es una solicitud GET, mostrar la lista de servicios
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    # Obtener todos los servicios
    cursor.execute('SELECT * FROM servicio')
    servicios = cursor.fetchall()

    cursor.close()
    connection.close()

    # Renderiza la plantilla con la lista de servicios
    return render_template('agregar_servicio.html', servicios=servicios)


@app.route('/agregar_servicio', methods=['GET'])
def lista_servicios():
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    # Consulta para obtener todos los servicios
    cursor.execute('SELECT * FROM servicio')
    servicios = cursor.fetchall()

    cursor.close()
    connection.close()

    # Renderiza la plantilla para mostrar la lista de servicios
    return render_template('agregar_servicio.html', servicios=servicios)




@app.route('/editar_servicio/<int:idServicio>', methods=['GET', 'POST'])
def editar_servicio(idServicio):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    # Obtener el servicio actual para editar
    cursor.execute('SELECT * FROM servicio WHERE idServicio = %s', (idServicio,))
    servicio = cursor.fetchone()

    if request.method == 'POST':
        nombre_servicio = request.form['nombreServ']
        descripcion_servicio = request.form['descripcionServ']

        # Actualizar el servicio en la base de datos
        cursor.execute('''
            UPDATE servicio
            SET nombreServ = %s, descripcionServ = %s
            WHERE idServicio = %s
        ''', (nombre_servicio, descripcion_servicio, idServicio))

        connection.commit()
        cursor.close()
        connection.close()

        flash('Servicio actualizado exitosamente', 'success')
        return redirect(url_for('agregar_servicio'))  # Redirige a la lista de servicios

    cursor.close()
    connection.close()

    return render_template('editar_servicio.html', servicio=servicio)


@app.route('/eliminar_servicio/<int:idServicio>', methods=['POST'])
def eliminar_servicio(idServicio):
    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        # Eliminar el servicio de la base de datos
        cursor.execute('DELETE FROM servicio WHERE idServicio = %s', (idServicio,))

        connection.commit()
        flash('Servicio eliminado exitosamente', 'success')
    except mysql.connector.Error as err:
        flash(f'Error al eliminar el servicio: {err}', 'danger')
    finally:
        cursor.close()
        connection.close()

    return redirect(url_for('agregar_servicio'))  # Redirige a la lista de servicios





#USUARIO


# Mostrar lista de usuarios
@app.route('/lista_usuarios', methods=['GET'])
def lista_usuarios():
    # Conexión a la base de datos
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    # Consulta para obtener todos los usuarios
    cursor.execute('SELECT idUsuario, Nombre, correoElectronico FROM usuario')
    usuarios = cursor.fetchall()
    
    cursor.close()
    connection.close()

    # Renderiza la plantilla con la lista de usuarios
    return render_template('lista_usuarios.html', usuarios=usuarios)


# Eliminar usuario
@app.route('/eliminar_usuario/<int:idUsuario>', methods=['POST'])
def eliminar_usuario(idUsuario):
    try:
        # Conexión a la base de datos
        connection = get_db_connection()
        cursor = connection.cursor()

        # Eliminar el usuario de la base de datos
        cursor.execute('DELETE FROM usuario WHERE idUsuario = %s', (idUsuario,))
        connection.commit()

        cursor.close()
        connection.close()

        flash('Usuario eliminado exitosamente', 'success')
    except mysql.connector.Error as err:
        flash(f'Error al eliminar el usuario: {err}', 'danger')
    
    return redirect(url_for('lista_usuarios'))




# Ruta para manejar el olvido de contraseña




@app.route('/olvidar_contraseña', methods=['GET', 'POST'])
def olvidar_contraseña():
    if request.method == 'POST':
        # Obtener datos del formulario (correo)
        data = request.get_json()
        email = data.get('userEmail')

        # Conexión a la base de datos
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM usuarioadmin WHERE email = %s', (email,))
        usuario = cursor.fetchone()
        cursor.close()
        conn.close()

        if usuario:
            # Generar un código aleatorio de 6 dígitos
            codigo = random.randint(100000, 999999)

            # Guardar el código en la sesión para verificarlo más tarde
            session['codigo'] = codigo
            session['email'] = email

            # Enviar el código por correo electrónico
            enviar_codigo_email(email, codigo)

            # Responder con un JSON indicando que todo fue bien
            return jsonify({"success": True})
        else:
            # Si el usuario no existe, devolver mensaje de error
            return jsonify({"success": False, "message": "El correo electrónico no está registrado."})

    # Si la solicitud es GET, renderizar el formulario
    return render_template('olvidar_contraseña.html')




# Ruta para verificar el código
@app.route('/verificar_codigo', methods=['POST'])
def verificar_codigo():
    # Obtener los datos enviados por AJAX en formato JSON
    data = request.get_json()

    # Extraer el código ingresado y el correo (si es necesario)
    codigo_ingresado = data.get('codigo')
    email = data.get('email')

    # Verificar si el código ingresado es correcto
    if 'codigo' in session and str(session['codigo']) == codigo_ingresado:
        return jsonify({"success": True, "redirect_url": url_for('confirmar_contraseña')})
    else:
        return jsonify({"success": False, "message": "Código incorrecto."})


def enviar_codigo_email(destinatario, codigo):
    sender_email = "ctrconstruccionesco@gmail.com"
    sender_password = "mbwn zhhj xyyk tgyi"  # Mejor usar variables de entorno

    # Crear el mensaje de correo
    mensaje = MIMEMultipart()
    mensaje['From'] = sender_email
    mensaje['To'] = destinatario
    mensaje['Subject'] = 'Código para cambiar tu contraseña'

    body = f'Tu código de verificación es: {codigo}'
    mensaje.attach(MIMEText(body, 'plain'))

    try:
        # Conectar al servidor SMTP y enviar el correo
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()  # Inicia la conexión segura
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, destinatario, mensaje.as_string())
        server.quit()
        print("Correo enviado con éxito")  # Asegúrate de ver este mensaje en la consola
    except Exception as e:
        print(f"Error al enviar el correo: {e}")  # Revisa los errores aquí



@app.route('/cambiar_contraseña', methods=['POST'])
def cambiar_contraseña():
    if request.method == 'POST':
        # Obtener la nueva contraseña enviada desde el formulario
        data = request.get_json()
        nueva_contrasenia = data.get('nueva_contrasenia')
        
        # Validar que la contraseña no esté vacía
        if not nueva_contrasenia:
            return jsonify({"success": False, "message": "La nueva contraseña no puede estar vacía."})
        
        # Obtener el correo electrónico del usuario desde la sesión
        email = session.get('email')
        
        if not email:
            return jsonify({"success": False, "message": "No se ha encontrado el correo electrónico en la sesión."})
        
        # Actualizar la contraseña en la base de datos
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('UPDATE usuarioadmin SET clave = %s WHERE email = %s', 
                       (generate_password_hash(nueva_contrasenia), email))
        conn.commit()
        cursor.close()
        conn.close()

        # Limpiar la sesión para que el usuario deba iniciar sesión de nuevo
        session.pop('email', None)

        # Responder con redirección a la página de login
        return jsonify({
            "success": True,
            "message": "Contraseña cambiada exitosamente. Por favor, inicia sesión nuevamente.",
            "redirect_url": url_for('home')  # Página de inicio de sesión
        })


@app.route('/confirmar_contraseña')
def confirmar_contraseña():
    return render_template('confirmar_contraseña.html')



if __name__ == '__main__':
    app.run(debug=True)
