# Librerias necesarias para el registro en la tabla de eventos.
from flask import Blueprint, request, jsonify
from Backend.Data import conexion
from dotenv import load_dotenv
from datetime import datetime
from psycopg2 import IntegrityError, InternalError, DatabaseError

# Creacion del Blueprint para usarla como aplicacion modular.
history_table = Blueprint('table_history','__name__')
load_dotenv() # Carga de las variables de entorno.

def conexion_db():
    return conexion.conexion_db() # Retorno de la conexion con la base de datos.

# Enrutador de la tabala de eventos con el metodo 'POST' para la subida de informacion.
@history_table.route('/events',method = ['POST'])
def event_table():
    data = request.get_json() # Procesa informacion pasada en formato JSON.

    fecha = datetime.now() # Se toma la fecha del sistema.
    last_update = fecha.strftime('%d-%m-%Y') # Se formatea la fecha (dia,mesmaño)
    try:
        # Usamos los id´s generados anteriormente para cada campo correspondiente.
        citizen_id = int(data.get('citizen_id','')).strip()
        table_id = int(data.get('table_id','')).strip()
    except ValueError:
        return jsonify({'Error' : 'Digitacion de los campos incorrecta.'}),400
    
    conn = conexion_db() # Conexion retornada de la base de datos.
    if conn is None:
        return jsonify({'Error' : 'conexion con la base de datos no encontrada.'}),400
    try:
        cursor = conn.cursor() # Creacion del sursor para el manejo de la base de datos
        # Buscamos directamente el id del ciudadano ingresado.
        cursor.execute('''SELECT * ciudadanos WHERE citizen_id = %s''',citizen_id)
        if cursor.fetchone() is None:
            return jsonify({'Error' : 'No se encontro el id del ciudadano'}),400
        '''
            Buscamos tnato el id del ciudadano como el de su mesa asignada
            dentro de cada tabla correspondiente.
        '''
        cursor.execute('''SELECT * ciudadanos WHERE citizen_id = %s''',citizen_id)
        cursor.execute('''SELECT * voting_table WHERE table_id = %s''',table_id)
        if cursor.rowcount() == 0:
            return jsonify({'Error' : 'no se encontro el ID de la mesa de votacion asignada.'}),200
        '''
            Subimos los datos solicitados a la tabla de eventos junto con el id generado
            por la tabla de eventos.
        '''
        cursor.execute('''
                        INSERT INTO table_history(last_update,citizen_id,table_id) 
                        VALUES (%s,%s,%s) RETURNING ID''',(last_update,citizen_id,table_id))
        conn.commit() # Subimos la informacion.
        history_id = cursor.fetchone()[0] # Buscamos el id generado de la tabla.
        if history_id:
            conn.rollback() # Si no se encuentra el id se revierten los cambios.
            return jsonify({'Error' : 'no se encontro el ID en el historial de eventos.'}),400
        return jsonify({'Mensaje' : 'eventos registrados en la base de datos.'}),200
    # Manejo de errores.
    except IntegrityError:
        conn.rollback()
        return jsonify({'Error' : 'error de integridad en la base de datos.'}),400
    except InternalError:
        conn.rollback()
        return jsonify({'Error' : 'error interno en la base de datos.'}),400
    except DatabaseError:
        conn.rollback()
        return jsonify({'Error' : 'error inesperado en la base de datos.'}),400
    finally:
        cursor.close() # Cierre del cursor.
        conn.close() # Cierre de la conexio.