from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///data.db"
db = SQLAlchemy(app)


class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    book_name = db.Column(db.String(120), unique=True, nullable=False)
    author = db.Column(db.String(120), nullable=False)
    publisher = db.Column(db.String(120), nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "book_name": self.book_name,
            "author": self.author,
            "publisher": self.publisher,
        }

    def __repr__(self):
        return f"{self.book_name} - {self.author} - {self.publisher}"


with app.app_context():
    db.create_all()


@app.route("/")
def index():
    return "Hello!"


# READ (all)
@app.route("/books", methods=["GET"])
def get_books():
    books = Book.query.all()
    return {"books": [book.to_dict() for book in books]}


# READ (one)
@app.route("/books/<int:id>", methods=["GET"])
def get_book(id):
    book = Book.query.get_or_404(id)
    return jsonify(book.to_dict())


# CREATE
@app.route("/books", methods=["POST"])
def add_book():
    data = request.get_json(silent=True) or {}
    missing = [f for f in ("book_name", "author", "publisher") if not data.get(f)]
    if missing:
        return {"error": f"Missing required field(s): {', '.join(missing)}"}, 400

    book = Book(
        book_name=data["book_name"],
        author=data["author"],
        publisher=data["publisher"],
    )
    db.session.add(book)
    db.session.commit()
    return jsonify(book.to_dict()), 201


# UPDATE
@app.route("/books/<int:id>", methods=["PUT"])
def update_book(id):
    book = Book.query.get_or_404(id)
    data = request.get_json(silent=True) or {}

    book.book_name = data.get("book_name", book.book_name)
    book.author = data.get("author", book.author)
    book.publisher = data.get("publisher", book.publisher)

    db.session.commit()
    return jsonify(book.to_dict())


# DELETE
@app.route("/books/<int:id>", methods=["DELETE"])
def delete_book(id):
    book = Book.query.get_or_404(id)
    db.session.delete(book)
    db.session.commit()
    return {"message": f"Book {id} deleted"}


if __name__ == "__main__":
    app.run(debug=True)