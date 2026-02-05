# Librerias necesarias para el funcionamiento de la aplicacion y uso de la base de datos.
from flask import Blueprint,request,jsonify
from Backend.Data import conexion
from dotenv import load_dotenv
import pandas as df
from psycopg2 import IntegrityError, InternalError, DatabaseError

# Constructor Blueprint para el uso de esta en la aplicacion principal.
show_events = Blueprint('show','__name__')
load_dotenv() # Carga de las variables de entorno.

def conexion_db():
    return conexion.conexion_db() # Retorno de la conexion con la base de datos.

# Enrutador de la funcion modular con el metodo GET para traer informacion para su visualizacion.
@show_events.route('/show',methods = ['GET'])
def mostrar_eventos():
    data = request.get_json() # Procesa la informacion que viene en formato Json.
    try:
        citizen_id = int(data.get('citizen_id','')) # Informacion del usuario.
        if not citizen_id : # Validador de campo.
            return jsonify({'Error' : 'el campo debe estar completo.'}),400
        
    # Manejo de errores.
    except ValueError:
        return jsonify({'Error' : 'rror de digitacion, por favor digite los valores correctos.'}),400
    
    conn = conexion_db() # Conexion con la base de datos.
    if conn is None:
        return jsonify({'Error' : 'no se encontro la conexion con la base de datos.'}),400
    try:
        cursor = conn.cursor() # Creacion del cursor para el manejo de las consultas a la base de datos
        # Busqueda del Id del ciudadano para su visualizacion.
        cursor.execute('''SELECT * FROM ciudadanos WHERE citizen_id'''(citizen_id,))
        if cursor.fetchone()[0]:
            return jsonify({'Error' : 'no se encontro el id del evento.'}),400
        '''
            Query donde se realiza un INNER JOIN  de la tabla ciudadanos y de mesa de votacion
            esto con el fin de visualizar el evento que corresponde a la mesa de votacion y el ciudadano
            donde vemos cada cambio reciente.
        '''
        query = df.read_sql_query('''
                        SELECT citizen_id,table_id from table_history
                        INNER JOIN
                        ciudadanos ON table_history.citizen_id = ciudadanos.citizen_id
                        INNER JOIN
                        voting_table on table_history.table_id = voting_table.table_id
                        WHERE
                        table_history.citizen_id = %s
                        ORDER BY
                        history_id DESC
                        LIMIT 1 
                        ''',params=[citizen_id])
        resultado_df = query.to_dict(['records']) # Visalizacion de la informacion en un diccionario.
        if not resultado_df:
            return jsonify({'Mensaje' : 'no se encontraron datos para mostrar.'}),200
        else:
            return jsonify({'Mensaje' : f'{resultado_df}'}),200
    # Manejo de errores de la base de datos y la aplicacion.
    except IntegrityError:
        return jsonify({'Error' : 'error de integridad en la base de datos.'}),400
    except InternalError:
        return jsonify({'Error' : 'error de integridad en la base de datos.'}),400
    except DatabaseError:
        return jsonify({'Error' : 'error inesperado en la base de datos.'}),400
    except Exception as error:
        return jsonify({'Error' : f'error inesperado en el programa : {str(error)}'}),400
    finally:
        cursor.close() # cierre del cursor.
        conn.close() # Cierre de la conexion.