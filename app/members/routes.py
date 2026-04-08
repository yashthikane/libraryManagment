from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required
from app.members import members_bp
from app.models import Member, User
from app import db
from app.utils import admin_required


@members_bp.route('/')
@login_required
@admin_required
def index():
    query = request.args.get('q', '').strip()
    status = request.args.get('status', '').strip()

    members_query = Member.query
    if query:
        search = f'%{query}%'
        members_query = members_query.filter(
            db.or_(Member.name.ilike(search), Member.email.ilike(search),
                   Member.phone.ilike(search))
        )
    if status == 'active':
        members_query = members_query.filter_by(is_active=True)
    elif status == 'inactive':
        members_query = members_query.filter_by(is_active=False)

    members = members_query.order_by(Member.name).all()
    return render_template('members/index.html', title='Members', members=members,
                           query=query, status=status)


@members_bp.route('/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        address = request.form.get('address', '').strip()

        errors = []
        if not name:
            errors.append('Name is required.')
        if not email or '@' not in email:
            errors.append('A valid email is required.')
        if Member.query.filter_by(email=email).first():
            errors.append('A member with this email already exists.')

        if errors:
            for e in errors:
                flash(e, 'danger')
            return render_template('members/form.html', title='Add Member', member=None, action='add')

        member = Member(name=name, email=email, phone=phone, address=address)
        db.session.add(member)
        db.session.commit()
        flash(f'Member "{name}" added successfully!', 'success')
        return redirect(url_for('members.index'))
    return render_template('members/form.html', title='Add Member', member=None, action='add')


@members_bp.route('/edit/<int:member_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit(member_id):
    member = Member.query.get_or_404(member_id)
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        address = request.form.get('address', '').strip()
        is_active = request.form.get('is_active') == 'on'

        errors = []
        if not name:
            errors.append('Name is required.')
        if not email or '@' not in email:
            errors.append('A valid email is required.')
        dup = Member.query.filter_by(email=email).first()
        if dup and dup.id != member_id:
            errors.append('Another member with this email exists.')

        if errors:
            for e in errors:
                flash(e, 'danger')
            return render_template('members/form.html', title='Edit Member', member=member, action='edit')

        member.name = name
        member.email = email
        member.phone = phone
        member.address = address
        member.is_active = is_active
        db.session.commit()
        flash(f'Member "{name}" updated successfully!', 'success')
        return redirect(url_for('members.index'))
    return render_template('members/form.html', title='Edit Member', member=member, action='edit')


@members_bp.route('/delete/<int:member_id>', methods=['POST'])
@login_required
@admin_required
def delete(member_id):
    member = Member.query.get_or_404(member_id)
    active = member.transactions.filter_by(status='issued').count()
    if active > 0:
        flash(f'Cannot delete "{member.name}": {active} book(s) still issued.', 'danger')
        return redirect(url_for('members.index'))
    db.session.delete(member)
    db.session.commit()
    flash(f'Member "{member.name}" deleted successfully.', 'success')
    return redirect(url_for('members.index'))
