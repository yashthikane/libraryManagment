from flask import render_template, redirect, url_for
from flask_login import login_required
from datetime import datetime
from app.dashboard import dashboard_bp
from app.models import Book, Member, Transaction, Reservation
from app import db


@dashboard_bp.route('/')
@login_required
def index():
    # Refresh overdue statuses
    active_txns = Transaction.query.filter(Transaction.status != 'returned').all()
    for t in active_txns:
        t.update_status()
    db.session.commit()

    stats = {
        'total_books': Book.query.count(),
        'total_copies': db.session.query(db.func.sum(Book.total_copies)).scalar() or 0,
        'available_copies': db.session.query(db.func.sum(Book.available_copies)).scalar() or 0,
        'total_members': Member.query.count(),
        'active_members': Member.query.filter_by(is_active=True).count(),
        'total_issued': Transaction.query.filter_by(status='issued').count(),
        'overdue_count': Transaction.query.filter_by(status='overdue').count(),
        'total_transactions': Transaction.query.count(),
        'pending_reservations': Reservation.query.filter_by(status='pending').count(),
        'total_fines': db.session.query(db.func.sum(Transaction.fine_amount)).scalar() or 0,
    }

    # Recent transactions (last 8)
    recent_transactions = (Transaction.query
                           .order_by(Transaction.issued_date.desc())
                           .limit(8).all())

    # Overdue items
    overdue_list = (Transaction.query
                    .filter_by(status='overdue')
                    .order_by(Transaction.due_date)
                    .limit(5).all())

    return render_template(
        'dashboard/index.html',
        title='Dashboard',
        stats=stats,
        recent_transactions=recent_transactions,
        overdue_list=overdue_list
    )
