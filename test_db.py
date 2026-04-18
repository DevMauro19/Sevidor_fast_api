import psycopg2
from psycopg2.extras import RealDictCursor

# Configuración de conexión (apuntando al puerto que expusimos: 5432)
DATABASE_URL = "postgresql://user_carlos:password123@localhost:5432/echo_db"

def test_punto_3():
    try:
        # 1. Conectarse
        conn = psycopg2.connect(DATABASE_URL)
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        print("✅ Conexión exitosa a PostgreSQL")

        # 2. Crear una tabla de prueba (si no existe)
        cursor.execute("CREATE TABLE IF NOT EXISTS prueba_taller (id SERIAL PRIMARY KEY, dato TEXT);")
        
        # 3. Agregar una fila
        cursor.execute("INSERT INTO prueba_taller (dato) VALUES ('Fila de prueba punto 3') RETURNING id;")
        nuevo_id = cursor.fetchone()['id']
        print(f"✅ Fila agregada con ID: {nuevo_id}")

        # 4. Usar SELECT para mostrar que se guardó
        cursor.execute("SELECT * FROM prueba_taller WHERE id = %s;", (nuevo_id,))
        fila = cursor.fetchone()
        print(f"🔍 Resultado del SELECT: {fila}")

        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_punto_3()
