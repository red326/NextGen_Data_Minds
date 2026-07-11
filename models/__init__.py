from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

from .admin import Admin
from .application import Application
from .member import Member
from .event import Event
from .rsvp import Rsvp
from .setting import Setting
