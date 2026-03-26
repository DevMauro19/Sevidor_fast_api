from fastapi import FastAPI
from pydantic import BaseModel
from typing import List
from datetime import datetime
import sqlite3

app = FastAPI()

# 1d. Clase que hereda de BaseModel para validar datos [cite: 43]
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

# Configuración de la base de datos SQLite [cite: 40]
def init_db():
    conn = sqlite3.connect(".db")
    cursor = conn.cursor()
    # 1a. Tabla con id, name, price, created_at 
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

init_db()

# 1b. Endpoint POST para agregar una o más filas [cite: 41]
@app.post("/items/", response_model=List[ItemResponse])
def create_items(items: List[ItemCreate]):
    conn = sqlite3.connect(".db")
    cursor = conn.cursor()
    created_items = []
    for item in items:
        cursor.execute(
            "INSERT INTO items (name, price) VALUES (?, ?)",
            (item.name, item.price)
        )
        item_id = cursor.lastrowid
        cursor.execute("SELECT id, name, price, created_at FROM items WHERE id = ?", (item_id,))
        row = cursor.fetchone()
        created_items.append({"id": row[0], "name": row[1], "price": row[2], "created_at": row[3]})
    
    conn.commit()
    conn.close()
    return created_items

# 1c. Endpoint GET para leer los datos [cite: 42]
@app.get("/items/", response_model=List[ItemResponse])
def get_items():
    conn = sqlite3.connect(".db")
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, price, created_at FROM items")
    rows = cursor.fetchall()
    conn.close()
    return [{"id": r[0], "name": r[1], "price": r[2], "created_at": r[3]} for r in rows]