import os
import logging
from dotenv import load_dotenv
from flask import Flask
from flask_login import LoginManager
from config import Config
from models import db, Admin, Setting

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

login_manager = LoginManager()
login_manager.login_view = 'admin.login'
login_manager.login_message_category = 'info'

DEFAULT_SETTINGS = {
    'whatsapp_url': '#', 'discord_url': '#', 'instagram_url': '#',
    'facebook_url': '#', 'twitter_url': '#', 'linkedin_url': '#',
    'footer_discord_url': '#', 'footer_github_url': '#',
    'footer_twitter_url': '#', 'footer_youtube_url': '#',
    'blog_url': '#', 'docs_url': '#', 'community_guide_url': '#',
    'privacy_url': '#', 'terms_url': '#',
    'contact_email': 'community@nextgendataminds.com',
    'contact_location': 'India \u2014 Online-first community',
    'footer_description': 'Empowering creators worldwide. Built with passion, driven by community.',
    'user_count': '0',
}


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)

    from routes.home import home_bp
    from routes.admin import admin_bp

    app.register_blueprint(home_bp)
    app.register_blueprint(admin_bp)

    _check_required_env_vars()

    @app.context_processor
    def inject_globals():
        admin = Admin.query.first()
        settings = {s.key: s.value for s in Setting.query.all()}
        return dict(
            rsvp_google_form_url=(admin.rsvp_google_form_url if admin else ''),
            settings=settings,
        )

    with app.app_context():
        _init_upload_folder(app)
        _init_database()
        _init_settings()

    return app


def _check_required_env_vars():
    required = {
        'SECRET_KEY': Config.SECRET_KEY,
        'DATABASE_URL': os.environ.get('DATABASE_URL'),
        'ADMIN_USERNAME': os.environ.get('ADMIN_USERNAME'),
        'ADMIN_EMAIL': os.environ.get('ADMIN_EMAIL'),
        'ADMIN_PASSWORD': os.environ.get('ADMIN_PASSWORD'),
    }
    for name, value in required.items():
        if not value:
            logger.warning("Environment variable %s is not set -- using default for local development", name)


def _init_upload_folder(app):
    try:
        os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
        logger.info("Upload folder ready at %s", app.config["UPLOAD_FOLDER"])
    except OSError as exc:
        logger.error("Failed to create upload folder %s: %s", app.config["UPLOAD_FOLDER"], exc)


def _init_database():
    try:
        db.create_all()
        logger.info("Database tables created successfully")
    except Exception as exc:
        logger.error("Database connection failed: %s", exc)
        raise


def _init_settings():
    if not Admin.query.first():
        admin = Admin(
            username=os.environ.get('ADMIN_USERNAME', 'admin'),
            email=os.environ.get('ADMIN_EMAIL', 'admin@nextgendataminds.com'),
        )
        admin.set_password(os.environ.get('ADMIN_PASSWORD', 'admin123'))
        db.session.add(admin)
        logger.info("Default admin account created: %s", admin.username)
    for key, value in DEFAULT_SETTINGS.items():
        if not Setting.query.filter_by(key=key).first():
            db.session.add(Setting(key=key, value=value))
    db.session.commit()


@login_manager.user_loader
def load_user(user_id):
    return Admin.query.get(int(user_id))


if __name__ == '__main__':
    app = create_app()
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False,
    )
