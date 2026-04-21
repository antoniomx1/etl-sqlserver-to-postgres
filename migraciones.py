import os
import logging
import pandas as pd
from dotenv import load_dotenv
import sqlalchemy as sa

logging.basicConfig(level=logging.INFO,format = '%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

load_dotenv()


def get_engine(platform):
    """
    Crea un motor de conexión SQLAlchemy basado en la plataforma especificada.
    
    Args:
        platform (str): El nombre de la base de datos destino (sql_server o postgres).
        
    Returns:
        sqlalchemy.engine.Engine: Objeto de conexión configurado. """



    if platform == 'sql_server':
        driver = os.getenv('DB_DRIVER').replace(' ', '+')
        uri = (f"mssql+pyodbc://{os.getenv('DB_USER')}:{os.getenv('DB_PASS')}@"
               f"{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}?"
               f"driver={driver}&TrustServerCertificate=yes")

    if platform == 'postgres':
        uri = (f"postgresql+psycopg2://{os.getenv('PG_USER')}:{os.getenv('PG_PASS')}@"
               f"{os.getenv('PG_HOST')}:{os.getenv('PG_PORT')}/{os.getenv('PG_NAME')}")
    
    return sa.create_engine(uri)


def migrate_incremental(limit=100000):

    """
    Ejecuta el proceso de migración incremental comparando el High Water Mark (HWM).
    
    Realiza la extracción de SQL Server, normaliza las columnas a minúsculas
    y carga los datos en PostgreSQL mediante un proceso de 'append'.
    Al finalizar, registra la auditoría en la tabla de control.
    """


    src_engine = get_engine('sql_server')
    dst_engine = get_engine('postgres')
    
    try:
        # 1. HWM en minúsculas (Ya normalizado)
        with dst_engine.connect() as conn:
            try:
                # Ya no usamos comillas porque todo será minúsculas
                last_id = conn.execute(sa.text("SELECT MAX(transaccionid) FROM transacciones_migradas")).scalar() or 0
            except:
                last_id = 0
        
        logger.info(f"HWM detectado: {last_id}")

        # 2. Extracción (Aquí usamos el nombre de SQL Server)
        query = f"SELECT TOP {limit} * FROM Transacciones_Heavy WHERE TransaccionID > {last_id} ORDER BY TransaccionID ASC"
        df = pd.read_sql(query, src_engine)
        
        if df.empty:
            logger.info("Sin datos nuevos.")
            return

        # --- Normalizamos las columnas para postgres---
        df.columns = [col.lower() for col in df.columns]
        # -------------------------------------------

        # 3. Carga (Creará la tabla en minúsculas en la primera vuelta)
        df.to_sql('transacciones_migradas', dst_engine, if_exists='append', index=False, chunksize=10000)
        
        # 4. Auditoría
        count_dst = dst_engine.connect().execute(sa.text("SELECT COUNT(*) FROM transacciones_migradas")).scalar()
        
        with src_engine.connect() as conn:
            conn.execute(sa.text("""
                INSERT INTO Control_Ejecucion (nombre_pipeline, registros_origen, registros_destino)
                VALUES (:name, :src, :dst)
            """), {"name": "ETL_Incremental_Normalizado", "src": len(df), "dst": count_dst})
            conn.commit()

        logger.info(f"Migración exitosa. Total en Postgres: {count_dst}")

    except Exception as e:
        logger.error(f"Error durante el proceso: {str(e)}")

if __name__ == "__main__":
    migrate_incremental()



