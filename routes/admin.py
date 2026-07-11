import os
import hashlib
from datetime import datetime, date
from werkzeug.utils import secure_filename
from flask import (Blueprint, render_template, request, redirect,
                   url_for, flash, jsonify, current_app)
from flask_login import login_user, logout_user, login_required, current_user
from models import db
from models.admin import Admin

from models.member import Member
from models.event import Event
from models.rsvp import Rsvp
from models.application import Application
from models.setting import Setting

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


def admin_required(f):
    from functools import wraps
    @wraps(f)
    @login_required
    def decorated(*args, **kwargs):
        if not isinstance(current_user, Admin):
            flash('Access denied.', 'error')
            return redirect(url_for('admin.login'))
        return f(*args, **kwargs)
    return decorated


@admin_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('admin.dashboard'))
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        admin = Admin.query.filter_by(username=username).first()
        if admin and admin.check_password(password):
            login_user(admin)
            flash('Welcome back!', 'success')
            return redirect(url_for('admin.dashboard'))
        flash('Invalid username or password.', 'error')
    return render_template('admin/login.html')


@admin_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('admin.login'))


@admin_bp.route('/dashboard')
@admin_required
def dashboard():
    total_members = Member.query.count()
    total_events = Event.query.count()
    total_rsvps = Rsvp.query.count()
    recent_members = Member.query.order_by(Member.created_at.desc()).limit(5).all()

    return render_template('admin/dashboard.html',
                           total_members=total_members,
                           total_events=total_events,
                           total_rsvps=total_rsvps,
                           recent_members=recent_members)



@admin_bp.route('/members')
@admin_required
def members():
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '', type=str)
    query = Member.query
    if search:
        query = query.filter(
            Member.name.ilike(f'%{search}%') |
            Member.role.ilike(f'%{search}%') |
            Member.email.ilike(f'%{search}%')
        )
    pagination = query.order_by(Member.created_at.desc()).paginate(page=page, per_page=15, error_out=False)
    return render_template('admin/members.html', members=pagination.items, pagination=pagination, search=search)


@admin_bp.route('/members/add', methods=['POST'])
@admin_required
def add_member():
    name = request.form.get('name', '').strip()
    role = request.form.get('role', '').strip()
    email = request.form.get('email', '').strip()
    status = request.form.get('status', 'online')

    if not name or not role or not email:
        flash('Name, role, and email are required.', 'error')
        return redirect(url_for('admin.members'))

    if Member.query.filter_by(email=email).first():
        flash('A member with this email already exists.', 'error')
        return redirect(url_for('admin.members'))

    avatar = ''
    if 'avatar' in request.files:
        file = request.files['avatar']
        if file and file.filename:
            ext = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else ''
            if ext in ('png', 'jpg', 'jpeg', 'gif', 'webp'):
                filename = f"member_{hashlib.md5(email.encode()).hexdigest()[:8]}.{ext}"
                file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
                avatar = f"uploads/{filename}"

    linkedin_url = request.form.get('linkedin_url', '').strip()
    github_url = request.form.get('github_url', '').strip()

    member = Member(name=name, role=role, email=email, status=status,
                    avatar=avatar, linkedin_url=linkedin_url, github_url=github_url)
    db.session.add(member)
    db.session.commit()
    flash('Member added successfully.', 'success')
    return redirect(url_for('admin.members'))


@admin_bp.route('/members/<int:id>/edit', methods=['POST'])
@admin_required
def edit_member(id):
    member = Member.query.get_or_404(id)
    member.name = request.form.get('name', member.name).strip()
    member.role = request.form.get('role', member.role).strip()
    member.status = request.form.get('status', member.status)
    member.linkedin_url = request.form.get('linkedin_url', '').strip()
    member.github_url = request.form.get('github_url', '').strip()

    if 'avatar' in request.files:
        file = request.files['avatar']
        if file and file.filename:
            ext = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else ''
            if ext in ('png', 'jpg', 'jpeg', 'gif', 'webp'):
                filename = f"member_{hashlib.md5(member.email.encode()).hexdigest()[:8]}.{ext}"
                file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
                member.avatar = f"uploads/{filename}"

    db.session.commit()
    flash('Member updated.', 'success')
    return redirect(url_for('admin.members'))


@admin_bp.route('/members/<int:id>/delete', methods=['POST'])
@admin_required
def delete_member(id):
    member = Member.query.get_or_404(id)
    if member.avatar:
        avatar_path = os.path.join(current_app.config['UPLOAD_FOLDER'], os.path.basename(member.avatar))
        if os.path.exists(avatar_path):
            os.remove(avatar_path)
    db.session.delete(member)
    db.session.commit()
    flash('Member deleted.', 'success')
    return redirect(url_for('admin.members'))


@admin_bp.route('/events')
@admin_required
def events():
    page = request.args.get('page', 1, type=int)
    query = Event.query.order_by(Event.date.desc())
    pagination = query.paginate(page=page, per_page=15, error_out=False)
    return render_template('admin/events.html', events=pagination.items, pagination=pagination)


@admin_bp.route('/events/add', methods=['POST'])
@admin_required
def add_event():
    title = request.form.get('title', '').strip()
    description = request.form.get('description', '').strip()
    event_date_str = request.form.get('date', '')
    time = request.form.get('time', '')
    event_type = request.form.get('type', '')
    tag = request.form.get('tag', '')
    attendees = request.form.get('attendees', 0, type=int)
    featured = request.form.get('featured') == 'on'

    if not title or not event_date_str:
        flash('Title and date are required.', 'error')
        return redirect(url_for('admin.events'))

    try:
        event_date = datetime.strptime(event_date_str, '%Y-%m-%d').date()
    except ValueError:
        flash('Invalid date format.', 'error')
        return redirect(url_for('admin.events'))

    banner = ''
    if 'banner' in request.files:
        file = request.files['banner']
        if file and file.filename:
            ext = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else ''
            if ext in ('png', 'jpg', 'jpeg', 'gif', 'webp'):
                filename = f"event_{hashlib.md5(title.encode()).hexdigest()[:8]}.{ext}"
                file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
                banner = f"uploads/{filename}"

    event = Event(title=title, description=description, date=event_date,
                  time=time, type=event_type, tag=tag, attendees=attendees, featured=featured, banner=banner)
    db.session.add(event)
    db.session.commit()
    flash('Event created.', 'success')
    return redirect(url_for('admin.events'))


@admin_bp.route('/events/<int:id>/edit', methods=['POST'])
@admin_required
def edit_event(id):
    event = Event.query.get_or_404(id)
    event.title = request.form.get('title', event.title).strip()
    event.description = request.form.get('description', event.description).strip()
    event.time = request.form.get('time', event.time)
    event.type = request.form.get('type', event.type)
    event.tag = request.form.get('tag', event.tag)
    event.featured = request.form.get('featured') == 'on'

    event_date_str = request.form.get('date', '')
    if event_date_str:
        try:
            event.date = datetime.strptime(event_date_str, '%Y-%m-%d').date()
        except ValueError:
            pass

    if 'banner' in request.files:
        file = request.files['banner']
        if file and file.filename:
            ext = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else ''
            if ext in ('png', 'jpg', 'jpeg', 'gif', 'webp'):
                filename = f"event_{hashlib.md5(event.title.encode()).hexdigest()[:8]}.{ext}"
                file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
                event.banner = f"uploads/{filename}"

    db.session.commit()
    flash('Event updated.', 'success')
    return redirect(url_for('admin.events'))


@admin_bp.route('/events/<int:id>/delete', methods=['POST'])
@admin_required
def delete_event(id):
    event = Event.query.get_or_404(id)
    if event.banner:
        banner_path = os.path.join(current_app.config['UPLOAD_FOLDER'], os.path.basename(event.banner))
        if os.path.exists(banner_path):
            os.remove(banner_path)
    db.session.delete(event)
    db.session.commit()
    flash('Event deleted.', 'success')
    return redirect(url_for('admin.events'))


@admin_bp.route('/analytics')
@admin_required
def analytics():
    total_members = Member.query.count()
    total_events = Event.query.count()

    role_counts = db.session.execute(db.text("""
        SELECT role, COUNT(*) as count
        FROM members
        WHERE role != ''
        GROUP BY role
        ORDER BY count DESC
    """)).fetchall()
    role_labels = [r.role for r in role_counts]
    role_data = [r.count for r in role_counts]

    return render_template('admin/analytics.html',
                           total_members=total_members,
                           total_events=total_events,
                           role_labels=role_labels,
                           role_data=role_data)


@admin_bp.route('/settings', methods=['GET', 'POST'])
@admin_required
def settings():
    if request.method == 'POST':
        action = request.form.get('action', '')

        if action == 'profile':
            new_username = request.form.get('username', '').strip()
            new_email = request.form.get('email', '').strip()
            password = request.form.get('password', '')
            new_password = request.form.get('new_password', '')

            if new_username:
                current_user.username = new_username
            if new_email:
                current_user.email = new_email
            if password and current_user.check_password(password):
                if new_password:
                    current_user.set_password(new_password)
                    flash('Password updated.', 'success')
            elif password:
                flash('Current password is incorrect.', 'error')
            db.session.commit()
            flash('Profile saved.', 'success')

        elif action == 'site':
            setting_keys = [
                'whatsapp_url', 'discord_url', 'instagram_url',
                'facebook_url', 'twitter_url', 'linkedin_url',
                'footer_discord_url', 'footer_github_url',
                'footer_twitter_url', 'footer_youtube_url',
                'blog_url', 'docs_url', 'community_guide_url',
                'privacy_url', 'terms_url',
                'contact_email', 'contact_location', 'footer_description',
                'user_count',
            ]
            for key in setting_keys:
                value = request.form.get(key, '').strip()
                setting = Setting.query.filter_by(key=key).first()
                if setting:
                    setting.value = value
                else:
                    db.session.add(Setting(key=key, value=value))
            db.session.commit()
            flash('Site settings saved.', 'success')

        return redirect(url_for('admin.settings'))

    settings_dict = {s.key: s.value for s in Setting.query.all()}
    return render_template('admin/settings.html', site_settings=settings_dict)


@admin_bp.route('/rsvps')
@admin_required
def rsvps():
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '', type=str)
    query = Rsvp.query
    if search:
        query = query.filter(
            Rsvp.full_name.ilike(f'%{search}%') |
            Rsvp.email.ilike(f'%{search}%')
        )
    pagination = query.order_by(Rsvp.created_at.desc()).paginate(page=page, per_page=15, error_out=False)
    admin = Admin.query.first()
    return render_template('admin/rsvps.html', rsvps=pagination.items, pagination=pagination, search=search, google_form_url=(admin.rsvp_google_form_url if admin else ''))


@admin_bp.route('/rsvps/settings', methods=['POST'])
@admin_required
def update_rsvp_settings():
    url = request.form.get('rsvp_google_form_url', '').strip()
    admin = Admin.query.first()
    if admin:
        admin.rsvp_google_form_url = url
        db.session.commit()
        flash('RSVP settings saved.', 'success')
    return redirect(url_for('admin.rsvps'))


@admin_bp.route('/rsvps/<int:id>/delete', methods=['POST'])
@admin_required
def delete_rsvp(id):
    try:
        rsvp = Rsvp.query.get_or_404(id)
        db.session.delete(rsvp)
        db.session.commit()
        flash('RSVP deleted.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting RSVP: {str(e)}', 'error')
    return redirect(url_for('admin.rsvps'))
