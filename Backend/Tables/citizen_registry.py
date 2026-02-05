# Importacion de librerias necesarias para el funcionamiento de la aplicacion, junto con las funcionalidades modulares y de base de datos.
from flask import Flask,request,jsonify
from Backend.Data import conexion
from Backend.Tables import table_selection
from Backend.Tables import table_history
from Backend.Tables import show_register
from flask_cors import CORS
from dotenv import load_dotenv
from psycopg2 import IntegrityError, InternalError, DatabaseError
import re as r

# Constructor Flask de la aplicacion.
app = Flask(__name__)
# Uso de CORS para la conexion con la parte visual de la aplicacion y ingreso de la informacion.
CORS(app,origins='www.paginaejemplo.com',supports_credentials=True)
# Carga de las variables de entorno.
load_dotenv()

# Activacion de las funciones modulares de la aplicacion.
app.register_blueprint(table_selection)
app.register_blueprint(table_history)
app.register_blueprint(show_register)


def conexion_db():
    return conexion.conexion_db() # Retorno de la conexion con la base de datos.

# Enrutador de la aplicacion principal con el metodo POST para el procesamiento y subida de informacion.
@app.route('/record',methods = ['POST'])
def register():
    data = request.get_json() # Procesamiento de informacion en formato JSON.
    try:
        # Campos del informacion del usuario.
        name_citizen = str(data.get('name','')).strip()
        lastname_citizen = str(data.get('lastname','')).strip()
        id_card = int(data.get('card',''))
        phone_number = str(data.get('phone','')).strip()

        validador_tel = r'^(?:\+57|57)?3\d{9}$' # Validador con regex para el numero telefonico.

        # Validadores de campo.
        if not all([name_citizen,lastname_citizen,id_card,phone_number]):
            return jsonify({'Error' : 'Todos los campos deben estar completos.'}),400
        if not r.fullmatch(validador_tel,phone_number):
            return jsonify({'Error' : 'El numero telefonico no coincide.'}),400
        
    # Manejo de errores.
    except ValueError:
        return jsonify({'Error' : 'error de digitacion, por favor digite los valores correctos.'}),400
    
    conn = conexion_db() # Conexion con la base de datos.
    if conn is None:
        return jsonify({'Error' : 'No se encontro la conexion con la base de datos'}),400
    
    try:
        cursor = conn.cursor() # Creacion del cursor para el manejo de consultas de la base de datos.
        '''
            Consulta a la base de datos para ingreso de la informacion proporcionada
            por el usuario.
        '''
        cursor.execute('''
                        INSERT INTO 
                        ciudadanos(name_citizen,lastname_citizen,id_card,phone_number)
                        VALUES (%s,%s,%s,%s) RETURNING ID
                        ''',(name_citizen,lastname_citizen,id_card,phone_number))
        citizen_id = cursor.fetchone()[0] # Localizador del Id generado.
        conn.commit() # Subida de informacion a la base de datos.
        if citizen_id:
            '''
                Si no se encuentra el id generado se lanza este error y se revierten los 
                cambios de la base de datos.
            '''
            conn.rollback() 
            return jsonify({'Error' : 'No se encontro el id del ciudadano.'}),400
        return jsonify({'Mensaje' : 'El ciudadano se registro de manera exitosa.','Citizen_id' : citizen_id}),200
    # Manejo de errores de la base de datos y de la aplicacion.
    except IntegrityError:
        conn.rollback()
        return jsonify({'Error' : 'error de integridad de la base de datos.'}),400
    except InternalError:
        conn.rollback()
        return jsonify({'Error' : 'error interno en la base de datos.'}),400
    except DatabaseError:
        conn.rollback()
        return jsonify({'Error' : 'error inesperado en la base de datos.'}),400
    except Exception as error:
        return jsonify({'Error' : f'error inesperado en la aplicacion : {str(error)}'}),400
    finally:
        cursor.close() # Cierre del cursor.
        conn.close() # Cierre de la conexion.
    