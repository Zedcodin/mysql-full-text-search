from flask import Flask, request, jsonify
import sqlite3
import chromadb
from chromadb.utils import embedding_functions


app = Flask(__name__)


# -------------------------
# SQLite Setup
# -------------------------

def init_db():

    conn = sqlite3.connect("products.db")

    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS products(

        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        description TEXT,
        price REAL

    )
    """)


    conn.commit()
    conn.close()



init_db()



# -------------------------
# Chroma Setup
# -------------------------

client = chromadb.PersistentClient(
    path="./chroma"
)


# Chroma handles embeddings

embedding_function = (
    embedding_functions.DefaultEmbeddingFunction()
)



collection = client.get_or_create_collection(
    name="products",
    embedding_function=embedding_function
)





# -------------------------
# Add Product API
# -------------------------

@app.route("/products", methods=["POST"])
def add_product():

    data = request.json


    name = data["name"]

    description = data["description"]

    price = data["price"]



    # Save in SQLite

    conn = sqlite3.connect(
        "products.db"
    )

    cursor = conn.cursor()



    cursor.execute(
    """
    INSERT INTO products
    (name, description, price)

    VALUES(?,?,?)

    """,
    (
        name,
        description,
        price
    )
    )


    product_id = cursor.lastrowid


    conn.commit()
    conn.close()




    # Store searchable text in Chroma

    collection.add(

        ids=[
            str(product_id)
        ],


        documents=[
            f"{name} {description}"
        ],


        metadatas=[

            {
                "product_id": product_id
            }

        ]

    )



    return jsonify({

        "message":"Product added",

        "id":product_id

    })







# -------------------------
# Search API
# -------------------------
@app.route("/search")
def search():

    query = request.args.get("q")


    # Chroma semantic search

    results = collection.query(

        query_texts=[
            query
        ],

        n_results=5,

        include=[
            "metadatas",
            "documents",
            "distances"
        ]

    )


    product_ids = results["ids"][0]



    if not product_ids:

        return jsonify([])



    # Fetch products from SQLite

    conn = sqlite3.connect(
        "products.db"
    )

    cursor = conn.cursor()



    products = []


    for index, product_id in enumerate(product_ids):


        cursor.execute(
        """
        SELECT *

        FROM products

        WHERE id=?

        """,

        (product_id,)

        )


        row = cursor.fetchone()



        if row:


            products.append({

                "id": row[0],

                "name": row[1],

                "description": row[2],

                "price": row[3],


                # lower distance = better match

                "score":
                results["distances"][0][index]

            })



    conn.close()



    return jsonify(products)






if __name__ == "__main__":

    app.run(
        debug=True,
        port=5000
    )