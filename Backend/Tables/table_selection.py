# Librerias necesarias para la funcionalidad modular de la aplicacion y funciones integradas para asignar mesas aleatorias.
from flask import Blueprint,request,jsonify
from Backend.Data import conexion
from dotenv import load_dotenv
from random import randint
from psycopg2 import IntegrityError, InternalError, DatabaseError

random_selection = Blueprint('random','__name__') # Creacion del Blueprint para modularidad.
load_dotenv() # Carga de variables de entorno.

def conexion_db():
    return conexion.conexion_db() # Retorno con la conexion con la base de datos.

# Erutador para la funcion modular con el metodo POST para procesamiento y subida de informacion.
@random_selection.route('/random',methods = ['POST'])
def table_registry():
    data = request.get_json() # Procesamiento de informacion en formato JSON.
    random_table = str(randint(1,31)) # Metodo para asignar mesas aleatorias.
    try:
        city_table = str(data.get('city','')).strip() #  Ciudad de la mesa de votacion.
        location_city = str(data.get('location','')).strip() # locacion de la mesa de votacion.
        # validador de campo.
        if not all([city_table,location_city]):
            return jsonify({'Error': 'los campos deben estar completos.'}),400
    # Manejo de errores.
    except ValueError:
        return jsonify({'Error' : 'error de digitacion, por favor digite los valores correctos.'}),400
    

    conn = conexion_db() # Conexion con la base de datos.
    if conn is None:
        return jsonify({'Error' : 'no se encontro conexion con la base de datos.'}),400

    try:
        cursor = conn.cursor() # Creacion del cursor para manejo de la base de datos.
        '''
            Consulta a la base de datos para ingreso de la informacion proporcionada
            por el usuario.
        '''
        cursor.execute(
            ''' INSERT INTO voting_table(randon_table,city_table,location_city)
                VALUES (%s,%s,%s) RETURNING_ID
            ''',(random_table,city_table,location_city)
            )
        table_id = cursor.fetchone()[0] # Localizador del id generado
        conn.commit() # Subida de informacion a la base de datos.
        if table_id:
            '''
                Si no se encuentra el id generado se lanza este error y se revierten los 
                cambios de la base de datos.
            '''
            conn.rollback()
            return jsonify({'Error' : 'no se encontro el id de la mesa de votacion.'}),400
        return jsonify({'Mensaje' : f'informacion del registro de la mesa de votacion','ID de la mesa' : {table_id}}),200
    # Manejo de errores de la base de datos y tambien de la aplicacion.
    except IntegrityError:
        conn.rollback()
        return jsonify({'Error' : 'error de integridad en la base de datos'}),400
    except InternalError:
        conn.rollback()
        return jsonify({'Error' : 'error interno en la base de datos.'}),400
    except DatabaseError:
        conn.rollback()
        return jsonify({'Error' : 'error inesperado en la base de datos'}),400
    except Exception as error:
        return jsonify({'Error' : f'error inesperado en el programa {str(error)}.'})
    finally:
        cursor.close() # Cierre del cursor.
        conn.close() # Cierre de la conexion con la base de datos.
