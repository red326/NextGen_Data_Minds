from flask import Blueprint, render_template, request, jsonify, redirect, url_for
from models.application import Application
from models.member import Member
from models.event import Event
from models.rsvp import Rsvp
from models import db

home_bp = Blueprint('home', __name__)


@home_bp.route('/')
def index():
    members = Member.query.order_by(Member.created_at.desc()).limit(6).all()
    events = Event.query.order_by(Event.date.asc()).limit(6).all()
    member_count = Member.query.count()
    event_count = Event.query.count()
    application_count = Application.query.count()
    return render_template('index.html', members=members, events=events,
                          member_count=member_count, event_count=event_count,
                          application_count=application_count)


@home_bp.route('/community')
def community():
    return redirect(url_for('home.about'))


@home_bp.route('/about')
def about():
    return render_template('about.html')


@home_bp.route('/members')
def members():
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '', type=str)
    query = Member.query
    if search:
        query = query.filter(Member.name.ilike(f'%{search}%') | Member.role.ilike(f'%{search}%'))
    pagination = query.order_by(Member.created_at.desc()).paginate(page=page, per_page=12, error_out=False)
    return render_template('members.html', members=pagination.items, pagination=pagination, search=search)


@home_bp.route('/events')
def events():
    page = request.args.get('page', 1, type=int)
    query = Event.query.order_by(Event.date.asc())
    pagination = query.paginate(page=page, per_page=10, error_out=False)
    return render_template('events.html', events=pagination.items, pagination=pagination)


@home_bp.route('/contact')
def contact():
    return render_template('contact.html')


@home_bp.route('/contact/submit', methods=['POST'])
def contact_submit():
    data = request.form
    name = data.get('name', '').strip()
    email = data.get('email', '').strip()
    subject = data.get('subject', '').strip()
    message = data.get('message', '').strip()

    if not name or not email or not message:
        return jsonify({'success': False, 'message': 'Name, email, and message are required.'}), 400

    contact = Application(
        full_name=name,
        email=email,
        phone='',
        college='',
        year='',
        skill='',
        availability='',
        social=subject,
        reason=message,
        status='pending'
    )
    db.session.add(contact)
    db.session.commit()

    return jsonify({'success': True, 'message': 'Message sent successfully! We\'ll get back to you soon.'})


@home_bp.route('/apply', methods=['POST'])
def apply():
    data = request.form
    if not data.get('fullName') or not data.get('email') or not data.get('phone'):
        return jsonify({'success': False, 'message': 'Required fields are missing'}), 400

    application = Application(
        full_name=data['fullName'],
        email=data['email'],
        phone=data['phone'],
        college=data.get('college', ''),
        year=data.get('year', ''),
        skill=data.get('skill', ''),
        availability=data.get('availability', ''),
        social=data.get('social', ''),
        reason=data.get('reason', ''),
        status='pending'
    )
    db.session.add(application)
    db.session.commit()
    return jsonify({'success': True, 'message': 'Application submitted successfully'})


@home_bp.route('/rsvp', methods=['POST'])
def rsvp():
    data = request.form
    rsvp = Rsvp(
        full_name=data.get('full_name', ''),
        email=data.get('email', ''),
        phone=data.get('phone', ''),
        event_id=data.get('event_id', type=int) or None,
        event_title=data.get('event_title', '')
    )
    db.session.add(rsvp)
    db.session.commit()
    return jsonify({'success': True})
