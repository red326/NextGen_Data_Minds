import os
from flask import Flask
from flask_login import LoginManager
from config import Config
from models import db, Admin, Setting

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

    @app.context_processor
    def inject_globals():
        admin = Admin.query.first()
        settings = {s.key: s.value for s in Setting.query.all()}
        return dict(
            rsvp_google_form_url=(admin.rsvp_google_form_url if admin else ''),
            settings=settings,
        )

    with app.app_context():
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        db.create_all()
        if not Admin.query.first():
            admin = Admin(
                username=os.environ.get('ADMIN_USERNAME', 'admin'),
                email=os.environ.get('ADMIN_EMAIL', 'admin@nextgendataminds.com'),
            )
            admin.set_password(os.environ.get('ADMIN_PASSWORD', 'admin123'))
            db.session.add(admin)
        for key, value in DEFAULT_SETTINGS.items():
            if not Setting.query.filter_by(key=key).first():
                db.session.add(Setting(key=key, value=value))
        db.session.commit()

    return app


@login_manager.user_loader
def load_user(user_id):
    return Admin.query.get(int(user_id))


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
