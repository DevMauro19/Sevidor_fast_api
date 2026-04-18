from fastapi import FastAPI
from pydantic import BaseModel
from typing import List
from datetime import datetime
import psycopg2 
from psycopg2.extras import RealDictCursor
import os
import time

app = FastAPI()

# Clases de Pydantic
class ItemBase(BaseModel):
    name: str
    price: float

class ItemCreate(ItemBase):
    pass

class ItemResponse(ItemBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

# La URL de conexión la da Docker Compose
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user_carlos:password123@db:5432/echo_db")

def get_db_connection():
    # Intentamos conectar hasta 5 veces para esperar a que Postgres despierte
    for i in range(5):
        try:
            conn = psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)
            return conn
        except Exception as e:
            print(f"Esperando a la base de datos ({i+1}/5)...")
            time.sleep(3)
    raise Exception("No se pudo conectar a PostgreSQL")

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    # Cambiamos AUTOINCREMENT por SERIAL (estándar de Postgres)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id SERIAL PRIMARY KEY,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    cursor.close()
    conn.close()

@app.on_event("startup")
def startup_event():
    init_db()

@app.post("/items/", response_model=List[ItemResponse])
def create_items(items: List[ItemCreate]):
    conn = get_db_connection()
    cursor = conn.cursor()
    created_items = []
    for item in items:
        # RETURNING nos da los datos generados por la DB en el acto
        cursor.execute(
            "INSERT INTO items (name, price) VALUES (%s, %s) RETURNING id, name, price, created_at",
            (item.name, item.price)
        )
        row = cursor.fetchone()
        created_items.append(row)
    
    conn.commit()
    cursor.close()
    conn.close()
    return created_items

@app.get("/items/", response_model=List[ItemResponse])
def get_items():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, price, created_at FROM items")
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows