import requests
import pandas as pd

def extract():
    print("🚀 Extrayendo datos de la API...")
    url = "https://randomuser.me/api/?results=10" # Pedimos 10 usuarios
    response = requests.get(url)
    if response.status_code == 200:
        return response.json()['results']
    else:
        print("❌ Valio barriga la extracción")
        return None

def transform(raw_data):
    print("🧹 Transformando datos con Pandas...")
    df = pd.DataFrame(raw_data)
    
    # Solo nos interesan algunas columnas (Data Cleaning básico)
    # Vamos a aplanar el JSON porque viene anidado
    df_limpio = pd.DataFrame()
    df_limpio['nombre'] = df['name'].apply(lambda x: x['first'] + " " + x['last'])
    df_limpio['email'] = df['email']
    df_limpio['pais'] = df['location'].apply(lambda x: x['country'])
    df_limpio['genero'] = df['gender']
    
    return df_limpio

def load(df):
    print("💾 Guardando datos en un CSV para el patrón...")
    df.to_csv("usuarios_procesados.csv", index=False)
    print("✅ ¡Listo! Archivo 'usuarios_procesados.csv' generado.")

if __name__ == "__main__":
    datos = extract()
    if datos:
        df_final = transform(datos)
        print(df_final.head()) # Muestra los primeros 5 en consola
        load(df_final)