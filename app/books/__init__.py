from flask import Blueprint

books_bp = Blueprint('books', __name__, template_folder='../templates/books')

from app.books import routes  # noqa: F401, E402
