from langchain_community.utilities import SQLDatabase
from langchain_openai import ChatOpenAI
from langchain_experimental.sql import SQLDatabaseChain
import mysql.connector
from mysql.connector import Error
import OPENAI_API_KEY  # Asegúrate de tener este archivo con tu API key

# Configuración de la base de datos MySQL
def conectar_mysql():
    try:
        # URI de conexión para MySQL
        # formato: mysql+mysqlconnector://usuario:contraseña@host:puerto/nombre_base_datos
        db_uri = "mysql+pymysql://root:root@localhost:3308/dpsgev60"
        db = SQLDatabase.from_uri(
            db_uri,
            sample_rows_in_table_info=0,
            include_tables = [
                "dpasientos",
                "dpcta",
                "dpdoccli",
                "dpdocpro",
                "dpdiario",
            ]
        )   

        print("conexion buena con mysql")
        return db
    except Exception as e:
        print(f"Error al conectar con MySQL: {e}")
        return None

# Configuración del LLM
def configurar_llm():
    try:
        llm = ChatOpenAI(
            temperature=0.1,
            model_name="openrouter/sonoma-dusk-alpha",
            openai_api_key=OPENAI_API_KEY.API_KEY,
            base_url="https://openrouter.ai/api/v1",
            top_p= 0.1,
            model_kwargs={
                "stream": False
            }
        )
        return llm
    except Exception as e:
        print(f"Error al configurar LLM: {e}")
        return None

# Inicializar la cadena de SQL
def inicializar_cadena_sql():
    db = conectar_mysql()
    if not db:
        return None
    
    llm = configurar_llm()
    if not llm:
        return None
    
    try:
        cadena = SQLDatabaseChain.from_llm(
            llm=llm, 
            db=db, 
            verbose=False,
            return_intermediate_steps=False,
        )
        return cadena
    except Exception as e:
        print(f"Error al inicializar cadena SQL: {e}")
        return None

# Inicializar la cadena al importar el módulo
cadena_sql = inicializar_cadena_sql()

# Prompt optimizado para MySQL
DEFAULT_PROMPT_AI = """
Eres un asistente especializado en consultas MySQL de la base de datos dpsgev60.
Responde únicamente con los datos solicitados en español, sin encabezados, instrucciones ni explicaciones.

ESTO ES dpasientos dolarizados SELECT   MOC_CODSUC AS CTA_CODSUC,  MOC_CTAMOD AS CTA_CODMOD, CTA_CODIGO,  CTA_DESCRI,  CTA_PROPIE,  CTA_SIGN18,  CTA_SUBN18,  MOC_FECHA AS CTA_FECHA , SUM(IF(MOC_MONTO>0,MOC_MONTO   ,0))  AS CTA_MTODEB,SUM(IF(MOC_MONTO<0,MOC_MONTO*-1,0))  AS CTA_MTOCRE, SUM(MOC_MONTO)                       AS CTA_MONTO,  SUM(ROUND(IF(MOC_MONTO>0,MOC_MONTO   ,0)/IF(HMN_VALOR IS NULL,0,HMN_VALOR),2)) AS CTA_DEBDIV, SUM(ROUND(IF(MOC_MONTO<0,MOC_MONTO*-1,0)/IF(HMN_VALOR IS NULL,0,HMN_VALOR),2)) AS CTA_CREDIV, SUM(ROUND(MOC_MONTO/IF(HMN_VALOR IS NULL,0,HMN_VALOR),2)) AS CTA_MTODIV,COUNT(*)                  AS CTA_CANTID, SUM(MOC_MONTO)            AS CTA_TOTAL , MIN(MOC_FECHA)            AS CTA_DESDE , MAX(MOC_FECHA)            AS CTA_HASTA , DATEDIFF(MAX(MOC_FECHA), MIN(MOC_FECHA)) / (COUNT(MOC_FECHA) - 1) AS CTA_DIAFRQ,  COUNT(*)                  AS CTA_COUNT   FROM DPCTA  INNER JOIN dpasientos ON CTA_CODIGO=LEFT(MOC_CUENTA,LENGTH(CTA_CODIGO))  LEFT  JOIN dphismon   ON HMN_CODIGO="DBC" AND HMN_FECHA=MOC_FECHA   WHERE MOC_ACTUAL="S" OR MOC_ACTUAL="A"  GROUP BY CTA_CODSUC,MOC_CTAMOD,CTA_CODIGO,MOC_FECHA  ORDER BY CTA_CODSUC,MOC_CTAMOD,CTA_CODIGO,MOC_FECHA


Pregunta: {question}
"""

def chat(user_input):
    """
    Función principal para procesar consultas del usuario
    """
    if not cadena_sql:
        return "Error: No se pudo conectar a la base de datos. Verifica la conexión MySQL."
    
    try:
        # Formatear el prompt
        consulta = DEFAULT_PROMPT_AI.format(question=user_input)
        
        # Ejecutar la consulta
        resultado = cadena_sql.invoke(consulta)
        
        # Limpiar y formatear la respuesta
        respuesta_limpia = str(resultado).strip()
        
        return respuesta_limpia
        
    except Exception as e:
        error_msg = f"Error al procesar la consulta: {str(e)}"
        print(error_msg)
        return error_msg

# Función de prueba para verificar la conexión
def test_conexion():
    """
    Función para probar la conexión a la base de datos
    """
    try:
        connection = mysql.connector.connect(
            host='127.0.0.1',
            database='dpsgev60',
            user='root',
            password='root',
            port=3308
        )
        
        if connection.is_connected():
            cursor = connection.cursor()
            cursor.execute("SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'dpsgev60'")
            count = cursor.fetchone()[0]
            cursor.close()
            connection.close()
            return f"Conexión exitosa. Se encontraron {count} tablas en la base de datos."
            
    except Error as e:
        return f"Error de conexión MySQL: {e}"

# Si quieres probar el backend directamente
if __name__ == "__main__":
    print("Probando conexión a MySQL...")
    print(test_conexion())
    
    print("\nProbando consulta simple...")
    prueba = "¿Cuántas tablas hay en la base de datos?"
    resultado = chat(prueba)
    print(f"Pregunta: {prueba}")
    print(f"Respuesta: {resultado}")

