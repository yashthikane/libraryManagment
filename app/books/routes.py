from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required
from app.books import books_bp
from app.models import Book
from app import db
from app.utils import admin_required


@books_bp.route('/')
@login_required
def index():
    query = request.args.get('q', '').strip()
    genre_filter = request.args.get('genre', '').strip()
    availability = request.args.get('available', '').strip()

    books_query = Book.query

    if query:
        search = f'%{query}%'
        books_query = books_query.filter(
            db.or_(
                Book.title.ilike(search),
                Book.author.ilike(search),
                Book.isbn.ilike(search),
                Book.genre.ilike(search)
            )
        )
    if genre_filter:
        books_query = books_query.filter(Book.genre == genre_filter)
    if availability == 'available':
        books_query = books_query.filter(Book.available_copies > 0)
    elif availability == 'unavailable':
        books_query = books_query.filter(Book.available_copies == 0)

    books = books_query.order_by(Book.title).all()
    genres = db.session.query(Book.genre).distinct().filter(Book.genre.isnot(None)).all()
    genres = [g[0] for g in genres if g[0]]

    return render_template(
        'books/index.html',
        title='Books',
        books=books,
        genres=genres,
        query=query,
        genre_filter=genre_filter,
        availability=availability
    )


@books_bp.route('/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        author = request.form.get('author', '').strip()
        isbn = request.form.get('isbn', '').strip()
        genre = request.form.get('genre', '').strip()
        total_copies = request.form.get('total_copies', 1, type=int)
        published_year = request.form.get('published_year', None, type=int)

        errors = []
        if not title:
            errors.append('Title is required.')
        if not author:
            errors.append('Author is required.')
        if not isbn:
            errors.append('ISBN is required.')
        if total_copies < 1:
            errors.append('Total copies must be at least 1.')
        if Book.query.filter_by(isbn=isbn).first():
            errors.append(f'A book with ISBN "{isbn}" already exists.')

        if errors:
            for e in errors:
                flash(e, 'danger')
            return render_template('books/form.html', title='Add Book', action='add', book=None)

        book = Book(
            title=title, author=author, isbn=isbn, genre=genre or None,
            total_copies=total_copies, available_copies=total_copies,
            published_year=published_year
        )
        db.session.add(book)
        db.session.commit()
        flash(f'Book "{title}" added successfully!', 'success')
        return redirect(url_for('books.index'))
    return render_template('books/form.html', title='Add Book', action='add', book=None)


@books_bp.route('/edit/<int:book_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit(book_id):
    book = Book.query.get_or_404(book_id)
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        author = request.form.get('author', '').strip()
        isbn = request.form.get('isbn', '').strip()
        genre = request.form.get('genre', '').strip()
        total_copies = request.form.get('total_copies', 1, type=int)
        published_year = request.form.get('published_year', None, type=int)

        errors = []
        if not title:
            errors.append('Title is required.')
        if not author:
            errors.append('Author is required.')
        if not isbn:
            errors.append('ISBN is required.')
        if total_copies < 1:
            errors.append('Total copies must be at least 1.')
        dup = Book.query.filter_by(isbn=isbn).first()
        if dup and dup.id != book_id:
            errors.append(f'Another book with ISBN "{isbn}" already exists.')
        # Cannot set total copies below already-issued count
        issued_count = book.total_copies - book.available_copies
        if total_copies < issued_count:
            errors.append(f'Cannot set total copies below currently issued count ({issued_count}).')

        if errors:
            for e in errors:
                flash(e, 'danger')
            return render_template('books/form.html', title='Edit Book', action='edit', book=book)

        diff = total_copies - book.total_copies
        book.title = title
        book.author = author
        book.isbn = isbn
        book.genre = genre or None
        book.total_copies = total_copies
        book.available_copies = max(0, book.available_copies + diff)
        book.published_year = published_year
        db.session.commit()
        flash(f'Book "{title}" updated successfully!', 'success')
        return redirect(url_for('books.index'))
    return render_template('books/form.html', title='Edit Book', action='edit', book=book)


@books_bp.route('/delete/<int:book_id>', methods=['POST'])
@login_required
@admin_required
def delete(book_id):
    book = Book.query.get_or_404(book_id)
    active = book.transactions.filter_by(status='issued').count()
    if active > 0:
        flash(f'Cannot delete "{book.title}": {active} copy/copies still issued.', 'danger')
        return redirect(url_for('books.index'))
    db.session.delete(book)
    db.session.commit()
    flash(f'Book "{book.title}" deleted successfully.', 'success')
    return redirect(url_for('books.index'))
