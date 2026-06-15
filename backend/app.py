import eventlet
eventlet.monkey_patch()
import os,sys,click
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from flask import Flask
from flask_cors import CORS
from flask_migrate import Migrate
from flask_login import LoginManager
from extensions import db, bcrypt, mail
from routes.auth import auth_bp
from routes.admin import admin_bp
from routes.user import user_bp
from routes.quiz import quiz_bp
from routes.score import score_bp
from routes.search import search_bp
from flask_jwt_extended import JWTManager
from flask_mail import Message
from dotenv import load_dotenv
from models import User, Quiz, Question, Option, Subject, Chapter, Score, QuizAttempt
from flask_jwt_extended import jwt_required, get_jwt_identity, current_user, JWTManager




load_dotenv() 

migrate = Migrate()
login_manager = LoginManager()
jwt = JWTManager()
def create_app():
    app = Flask(__name__)
    app.config['CORS_SUPPORTS_CREDENTIALS'] = True

    os.makedirs(app.instance_path, exist_ok=True)

    # Core Config
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(app.instance_path, 'quizmaster.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'supersecretkey')

    # Mail Config
    app.config['MAIL_SERVER'] = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
    app.config['MAIL_PORT'] = int(os.getenv('MAIL_PORT', 587))
    app.config['MAIL_USE_TLS'] = os.getenv('MAIL_USE_TLS')
    app.config['MAIL_USERNAME'] = os.getenv('MAIL_USERNAME')
    app.config['MAIL_PASSWORD'] = os.getenv('MAIL_PASSWORD')
    app.config['MAIL_DEFAULT_SENDER'] = os.getenv('MAIL_DEFAULT_SENDER', app.config['MAIL_USERNAME'])
    app.config['JWT_SECRET_KEY'] = app.config['SECRET_KEY']

    # Initialize extensions
    jwt.init_app(app)  
    @jwt.user_lookup_loader
    def user_lookup_callback(_jwt_header, jwt_data):
        identity = jwt_data["sub"]
        return User.query.get(identity)
    db.init_app(app)
    bcrypt.init_app(app)
    
    migrate.init_app(app, db)
    login_manager.init_app(app)
    mail.init_app(app)
    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    # Configure CORS
    CORS(app,
         resources={
             r"/user/*": {"origins": "http://localhost:5173"},
             r"/auth/*": {"origins": "http://localhost:5173"},
             r"/quiz/*": {"origins": "http://localhost:5173"},
             r"/score/*": {"origins": "http://localhost:5173"},
         },
         supports_credentials=True,
         expose_headers=["Content-Type", "Authorization"],
         allow_headers=["Content-Type", "Authorization"],
         methods=["GET", "POST", "OPTIONS", "PUT", "DELETE"]
    )


    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(user_bp, url_prefix='/user')
    app.register_blueprint(quiz_bp, url_prefix='/quiz')
    app.register_blueprint(score_bp, url_prefix='/score')
    app.register_blueprint(search_bp, url_prefix='/search')

    @app.route('/')
    def index():
        return "✅ QuizMasterV2 Backend is running."

 #to init DB and admin
    @app.cli.command("init-db")
    def init_db():
        with app.app_context():
            db.create_all()
            click.echo("📦 Database tables created.")

            admin_email = '23f2000506@ds.study.iitm.ac.in'
            admin = User.query.filter_by(email=admin_email).first()
            if not admin:
                admin = User(
                    full_name='admin',
                    email=admin_email,
                    is_admin=True
                )
                admin.set_password('admin123')
                db.session.add(admin)
                db.session.commit()
                click.echo("✅ Admin user created.")
            else:
                click.echo("⚠️ Admin already exists.")

    return app

def send_email_reminder(to_email: str, subject: str, body: str):
    from celery_worker import send_reminder_email
    send_reminder_email.delay(to_email, subject, body)
if __name__ == "__main__":
    app = create_app()
    print("🚀 Starting QuizMasterV2 backend on http://127.0.0.1:5000")
    app.run(debug=True)
