from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required
from datetime import datetime, timedelta
from app.transactions import transactions_bp
from app.models import Transaction, Book, Member
from app import db
from app.utils import admin_required
from config import Config


@transactions_bp.route('/')
@login_required
@admin_required
def index():
    status = request.args.get('status', '').strip()
    txns = Transaction.query
    if status:
        txns = txns.filter_by(status=status)
    # Refresh overdue statuses
    all_active = Transaction.query.filter_by(status='issued').all()
    for t in all_active:
        t.update_status()
    db.session.commit()
    transactions = txns.order_by(Transaction.issued_date.desc()).all()
    return render_template('transactions/index.html', title='Transactions',
                           transactions=transactions, status_filter=status)


@transactions_bp.route('/issue', methods=['GET', 'POST'])
@login_required
@admin_required
def issue():
    books = Book.query.filter(Book.available_copies > 0).order_by(Book.title).all()
    members = Member.query.filter_by(is_active=True).order_by(Member.name).all()

    if request.method == 'POST':
        book_id = request.form.get('book_id', type=int)
        member_id = request.form.get('member_id', type=int)
        loan_days = request.form.get('loan_days', Config.LOAN_PERIOD_DAYS, type=int)

        errors = []
        book = Book.query.get(book_id)
        member = Member.query.get(member_id)
        if not book:
            errors.append('Please select a valid book.')
        elif book.available_copies < 1:
            errors.append(f'"{book.title}" has no available copies.')
        if not member:
            errors.append('Please select a valid member.')

        if errors:
            for e in errors:
                flash(e, 'danger')
            return render_template('transactions/issue.html', title='Issue Book',
                                   books=books, members=members)

        due = datetime.utcnow() + timedelta(days=loan_days)
        txn = Transaction(book_id=book_id, member_id=member_id, due_date=due, status='issued')
        book.available_copies -= 1
        db.session.add(txn)
        db.session.commit()
        flash(f'"{book.title}" issued to {member.name}. Due: {due.strftime("%d %b %Y")}.', 'success')
        return redirect(url_for('transactions.index'))

    return render_template('transactions/issue.html', title='Issue Book',
                           books=books, members=members)


@transactions_bp.route('/return/<int:txn_id>', methods=['POST'])
@login_required
@admin_required
def return_book(txn_id):
    txn = Transaction.query.get_or_404(txn_id)
    if txn.status == 'returned':
        flash('This book has already been returned.', 'warning')
        return redirect(url_for('transactions.index'))

    txn.returned_date = datetime.utcnow()
    fine = txn.calculate_fine(Config.FINE_PER_DAY)
    txn.fine_amount = fine
    txn.status = 'returned'
    txn.book.available_copies += 1

    # Fulfil oldest pending reservation if any
    reservation = txn.book.reservations.filter_by(status='pending').order_by('reserved_date').first()
    if reservation:
        reservation.status = 'fulfilled'
        flash(f'Reservation for {reservation.member.name} has been fulfilled automatically.', 'info')

    db.session.commit()
    if fine > 0:
        flash(f'Book returned. Late fine: ₹{fine:.2f} ({(txn.returned_date - txn.due_date).days} day(s) overdue).', 'warning')
    else:
        flash('Book returned successfully. No fine applicable.', 'success')
    return redirect(url_for('transactions.index'))


@transactions_bp.route('/history')
@login_required
@admin_required
def history():
    member_id = request.args.get('member_id', type=int)
    book_id = request.args.get('book_id', type=int)

    txns = Transaction.query
    if member_id:
        txns = txns.filter_by(member_id=member_id)
    if book_id:
        txns = txns.filter_by(book_id=book_id)

    transactions = txns.order_by(Transaction.issued_date.desc()).all()
    members = Member.query.order_by(Member.name).all()
    books = Book.query.order_by(Book.title).all()
    return render_template('transactions/history.html', title='Issuance History',
                           transactions=transactions, members=members, books=books,
                           sel_member=member_id, sel_book=book_id)


@transactions_bp.route('/overdue')
@login_required
@admin_required
def overdue():
    all_active = Transaction.query.filter(Transaction.status != 'returned').all()
    for t in all_active:
        t.update_status()
    db.session.commit()
    overdue_list = Transaction.query.filter_by(status='overdue').order_by(Transaction.due_date).all()
    return render_template('transactions/overdue.html', title='Overdue Books',
                           transactions=overdue_list)
