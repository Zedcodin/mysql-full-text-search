import sqlite3


conn = sqlite3.connect(
    "products.db"
)

cursor = conn.cursor()


# Product table

cursor.execute("""
CREATE TABLE IF NOT EXISTS products(

id INTEGER PRIMARY KEY AUTOINCREMENT,

name TEXT,

description TEXT,

price REAL

)
""")


# Full text search table

cursor.execute("""
CREATE VIRTUAL TABLE IF NOT EXISTS products_fts
USING fts5(

name,

description,

content='products',

content_rowid='id'

)

""")


conn.commit()