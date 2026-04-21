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



driver = os.getenv('DB_DRIVER')
if driver is None:
    logger.error("La variable DB_DRIVER no está definida en el .env")
    raise ValueError("Falta configuración en el archivo .env")
    
# Ahora sí, el replace no va a tronar
driver_safe = driver.replace(' ', '+')

print (
        f"mssql+pyodbc://{os.getenv('DB_USER')}:{os.getenv('DB_PASS')}@"
        f"{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}?"
        f"driver={driver_safe}&TrustServerCertificate=yes"
    )