from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.reservations import reservations_bp
from app.models import Reservation, Book, Member
from app import db
from app.utils import admin_required


@reservations_bp.route('/')
@login_required
@admin_required
def index():
    status = request.args.get('status', '').strip()
    res_query = Reservation.query
    if status:
        res_query = res_query.filter_by(status=status)
    reservations = res_query.order_by(Reservation.reserved_date.desc()).all()
    return render_template('reservations/index.html', title='Reservations',
                           reservations=reservations, status_filter=status)


@reservations_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    books = Book.query.order_by(Book.title).all()
    members = Member.query.filter_by(is_active=True).order_by(Member.name).all()

    if request.method == 'POST':
        book_id = request.form.get('book_id', type=int)
        member_id = request.form.get('member_id', type=int)

        errors = []
        book = Book.query.get(book_id)
        member = Member.query.get(member_id)
        if not book:
            errors.append('Please select a valid book.')
        if not member:
            errors.append('Please select a valid member.')
        # Check for duplicate pending reservation
        if book and member:
            dup = Reservation.query.filter_by(
                book_id=book_id, member_id=member_id, status='pending').first()
            if dup:
                errors.append(f'{member.name} already has a pending reservation for "{book.title}".')

        if errors:
            for e in errors:
                flash(e, 'danger')
            return render_template('reservations/form.html', title='Make Reservation',
                                   books=books, members=members)

        reservation = Reservation(book_id=book_id, member_id=member_id, status='pending')
        db.session.add(reservation)
        db.session.commit()
        flash(f'Reservation made for "{book.title}" by {member.name}.', 'success')
        return redirect(url_for('reservations.index'))

    return render_template('reservations/form.html', title='Make Reservation',
                           books=books, members=members)


@reservations_bp.route('/cancel/<int:res_id>', methods=['POST'])
@login_required
def cancel(res_id):
    reservation = Reservation.query.get_or_404(res_id)
    if reservation.status != 'pending':
        flash('Only pending reservations can be cancelled.', 'warning')
        return redirect(url_for('reservations.index'))
    reservation.status = 'cancelled'
    db.session.commit()
    flash(f'Reservation for "{reservation.book.title}" cancelled.', 'success')
    return redirect(url_for('reservations.index'))


@reservations_bp.route('/fulfill/<int:res_id>', methods=['POST'])
@login_required
@admin_required
def fulfill(res_id):
    reservation = Reservation.query.get_or_404(res_id)
    if reservation.status != 'pending':
        flash('Only pending reservations can be fulfilled.', 'warning')
        return redirect(url_for('reservations.index'))
    reservation.status = 'fulfilled'
    db.session.commit()
    flash(f'Reservation fulfilled for "{reservation.book.title}".', 'success')
    return redirect(url_for('reservations.index'))
