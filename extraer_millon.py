import os
import logging
import pandas as pd
import sqlalchemy as sa
from dotenv import load_dotenv


#Configuramos logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s- %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


load_dotenv()

def get_engine():
    driver = os.getenv('DB_DRIVER')
    if driver is None:
        logger.error("La variable DB_DRIVER no está definida en el .env")
        raise ValueError("Falta configuración en el archivo .env")
    
    # Ahora sí, el replace no va a tronar
    driver_safe = driver.replace(' ', '+')
    
    connection_uri = (
        f"mssql+pyodbc://{os.getenv('DB_USER')}:{os.getenv('DB_PASS')}@"
        f"{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}?"
        f"driver={driver_safe}&TrustServerCertificate=yes"
    )
    return sa.create_engine(connection_uri)


def extract_table(table_name, limit=1000):
    engine = get_engine()
    query = f"SELECT TOP {limit} * FROM {table_name}"

    try:
        logger.info(f"Iniciando extraccion de {table_name}")

        df = pd.read_sql(query,engine)
        logger.info(f"Extraccion exitosa. Registros: {len(df)}")
        return df
    except Exception as e:
        logger.error(f"Fallo critico en la extraccion: {str(e)}")
        raise



if __name__ == "__main__":
    target_table = "Transacciones_Heavy"
    data = extract_table(target_table)



