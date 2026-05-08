import os
from flask import Flask
from config import Config
from .extensions import db, login_manager, csrf

def create_app(config_class=None):
    app = Flask(__name__)
    if config_class:
        app.config.from_object(config_class)
    else:
        app.config.from_object(Config)
        
    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
    
    # Register blueprints
    from .auth.routes import auth_bp
    from .main.routes import main_bp
    from .prediction.routes import prediction_bp
    from .admin.routes import admin_bp
    
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(main_bp, url_prefix='/')
    app.register_blueprint(prediction_bp, url_prefix='/')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    
    # Ensure static/uploads exists
    os.makedirs(os.path.join(app.root_path, 'static', 'uploads'), exist_ok=True)
    
    @app.errorhandler(404)
    def page_not_found(e):
        from flask import render_template
        return render_template('errors/404.html'), 404

    @app.errorhandler(403)
    def forbidden(e):
        from flask import render_template
        return render_template('errors/403.html'), 403

    @app.errorhandler(500)
    def internal_server_error(e):
        from flask import render_template
        return render_template('errors/500.html'), 500
    
    # Database creation and seeding
    with app.app_context():
        db.create_all()
        
        # Seed admin user if it doesn't exist
        from .models.user import User
        from .models.prediction import Prediction
        from .models.model_config import ModelConfig
        if not User.query.first():
            admin_user = User(
                username='admin',
                email='admin@cropsense.com',
                role='admin'
            )
            admin_user.set_password('admin123')
            db.session.add(admin_user)
            db.session.commit()
            print("WARNING: Seeded default admin user (admin/admin123). Please change this password in production!")
            
    return app

@login_manager.user_loader
def load_user(user_id):
    from .models.user import User
    return User.query.get(int(user_id))
