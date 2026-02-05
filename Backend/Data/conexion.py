# Uso de librerias necesarias para el funcionamiento de la aplicacion.
from flask import Flask,jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from psycopg2 import IntegrityError, InternalError, DatabaseError
import psycopg2
import os

# Constructor de la aplicacion Flask.
app = Flask(__name__)
# Uso de CORS para la conexion con la parte visual de la aplicacion.
CORS(app,origins='www.paginaejemplo.com',supports_credentials=True)
# Carga de las variables de entorno de la aplicacion.
load_dotenv()

def conexion_db():
    try:
        '''
            Conexion con las variables de entorno, en este caso
            se usa una conexion para la base de datos PostgreSQL.
        '''
        conn = psycopg2.connect(
            host = os.getenv('DB_HOST'),
            dbname = os.getenv('DB_NAME'),
            user = os.getenv('DB_USER'),
            password = os.getenv('DB_PASSWORD'),
            port = os.getenv('DB_PORT'),
            sslmode = os.getenv('DB_SSL')
            )
        return conn # Retorno de la conexion con la base de datos.
    # Manejo de errores con la base de datos o con la aplicacion en si misma.
    except IntegrityError:
        return jsonify({'Error' : 'error de integridad en la base de datos.'}),400
    except InternalError:
        return jsonify({'Error' : 'error de integridad en la base de datos.'}),400
    except DatabaseError:
        return jsonify({'Error' : 'error inesperado en la base de datos.'}),400
    except Exception as error:
        return jsonify({'Error' : f'error inesperado en el programa : {str(error)}.'})