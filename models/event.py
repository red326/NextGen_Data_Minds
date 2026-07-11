from . import db


class Event(db.Model):
    __tablename__ = 'events'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, default='')
    date = db.Column(db.Date, nullable=False)
    time = db.Column(db.String(20), default='')
    type = db.Column(db.String(50), default='')
    tag = db.Column(db.String(50), default='')
    attendees = db.Column(db.Integer, default=0)
    banner = db.Column(db.String(200), default='')
    featured = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())

    rsvps = db.relationship('Rsvp', backref='event_ref', lazy='dynamic', cascade='all, delete-orphan')
