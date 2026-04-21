# Pipeline de Datos Incremental: SQL Server a PostgreSQL

## 🚀 Resumen
Este proyecto implementa un pipeline ETL (Extracción, Carga y Transformación) de nivel profesional diseñado para migrar grandes volúmenes de datos transaccionales desde **SQL Server** hacia **PostgreSQL**. El enfoque principal es la eficiencia, la integridad de los datos y la compatibilidad entre plataformas.

## 🛠️ Características Clave
* **Carga Incremental (High Water Mark):** En lugar de recargas totales, el script identifica el último registro procesado en el destino y extrae únicamente los datos nuevos.
* **Normalización de Esquema:** Normaliza automáticamente los nombres de las columnas a minúsculas para asegurar la compatibilidad con las reglas de PostgreSQL sin necesidad de usar comillas dobles.
* **Auditoría y Reconciliación:** Cada ejecución se registra en una tabla de control, rastreando el número de registros extraídos vs. cargados para asegurar cero pérdida de datos.
* **Seguridad:** Implementación completa de variables de entorno (`.env`) para manejar credenciales sensibles, siguiendo las mejores prácticas de DevSecOps.

## 🏗️ Arquitectura
1. **Extracción:** Conexión a SQL Server mediante `SQLAlchemy` y `pyodbc`.
2. **Transformación:** Procesamiento con `Pandas` para normalizar cabeceras y validar tipos.
3. **Carga:** Inserción de registros en PostgreSQL optimizada por bloques (chunks).
4. **Validación:** Paso de reconciliación que compara los conteos de origen y destino.

## 💻 Stack Tecnológico
* **Lenguaje:** Python 3.11+
* **Librerías:** Pandas, SQLAlchemy, Psycopg2, PyODBC
* **Infraestructura:** Docker (para instancias locales de DB), Debian Linux