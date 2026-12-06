
from flask import Flask, render_template

from database import create_database
from operations import get_stock_items


app = Flask(__name__)

# Vytvoření databáze, pokud ještě neexistuje
create_database()


@app.route("/")
def index():

    items = get_stock_items()

    return render_template(
        "index.html",
        items=items
    )


if __name__ == "__main__":
    app.run(debug=True)
