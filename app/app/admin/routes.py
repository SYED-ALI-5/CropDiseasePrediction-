import os
from datetime import datetime, timedelta
from flask import render_template, request, flash, redirect, url_for, jsonify
from flask_login import login_required, current_user
from functools import wraps
from sqlalchemy import func
from . import admin_bp
from ..models.user import User
from ..models.prediction import Prediction
from ..models.model_config import ModelConfig
from ..extensions import db
from ..prediction.model_loader import MODELS_DIR

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if current_user.role != 'admin':
            flash('You do not have permission to access this page.', 'danger')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function

@admin_bp.route('/')
@login_required
@admin_required
def dashboard():
    total_users = User.query.count()
    total_preds = Prediction.query.count()
    
    today = datetime.utcnow().date()
    # SQLite friendly date matching
    today_preds = Prediction.query.filter(func.date(Prediction.created_at) == today).count()
    
    active_models = ModelConfig.query.filter_by(is_enabled=True).count()
    
    recent = Prediction.query.order_by(Prediction.created_at.desc()).limit(10).all()
    
    dates = [(today - timedelta(days=i)) for i in range(6, -1, -1)]
    labels = [d.strftime('%b %d') for d in dates]
    bar_data = []
    for d in dates:
        count = Prediction.query.filter(func.date(Prediction.created_at) == d).count()
        bar_data.append(count)
        
    model_stats = db.session.query(Prediction.model_used, func.count(Prediction.id)).group_by(Prediction.model_used).all()
    pie_labels = [m[0] for m in model_stats]
    pie_data = [m[1] for m in model_stats]
    
    return render_template('admin/overview.html', 
                           total_users=total_users, 
                           total_preds=total_preds,
                           today_preds=today_preds,
                           active_models=active_models,
                           recent=recent,
                           bar_labels=labels, bar_data=bar_data,
                           pie_labels=pie_labels, pie_data=pie_data)

@admin_bp.route('/users')
@login_required
@admin_required
def users():
    all_users = User.query.order_by(User.created_at.desc()).all()
    return render_template('admin/users.html', users=all_users)

@admin_bp.route('/users/<int:id>/toggle-active', methods=['POST'])
@login_required
@admin_required
def toggle_active(id):
    user = User.query.get_or_404(id)
    if user.id == current_user.id:
        flash("You cannot deactivate yourself.", "danger")
    else:
        user.is_active_user = not user.is_active_user
        db.session.commit()
        flash(f"User {user.username} is now {'active' if user.is_active_user else 'inactive'}.", "success")
    return redirect(url_for('admin.users'))

@admin_bp.route('/users/<int:id>/toggle-role', methods=['POST'])
@login_required
@admin_required
def toggle_role(id):
    user = User.query.get_or_404(id)
    if user.id == current_user.id:
        flash("You cannot change your own role.", "danger")
    else:
        user.role = 'admin' if user.role == 'user' else 'user'
        db.session.commit()
        flash(f"User {user.username} role changed to {user.role}.", "success")
    return redirect(url_for('admin.users'))

@admin_bp.route('/models')
@login_required
@admin_required
def models():
    valid_exts = ['.keras', '.pkl', '.pt', '.pth']
    db_configs = {c.model_filename: c for c in ModelConfig.query.all()}
    
    files_in_dir = set()
    if os.path.exists(MODELS_DIR):
        for filename in os.listdir(MODELS_DIR):
            ext = os.path.splitext(filename)[1].lower()
            if ext in valid_exts:
                files_in_dir.add(filename)
                if filename not in db_configs:
                    display_name = filename.replace(ext, '').replace('_', ' ').title()
                    new_config = ModelConfig(model_filename=filename, display_name=display_name, is_enabled=True)
                    db.session.add(new_config)
                    db.session.commit()
                    db_configs[filename] = new_config
                    
    model_list = []
    for config in ModelConfig.query.all():
        exists = config.model_filename in files_in_dir
        size = 0
        if exists:
            size = os.path.getsize(os.path.join(MODELS_DIR, config.model_filename))
        
        model_list.append({
            'config': config,
            'exists': exists,
            'size': size,
            'ext': os.path.splitext(config.model_filename)[1]
        })
        
    return render_template('admin/models.html', models=model_list)

@admin_bp.route('/models/<filename>/toggle', methods=['POST'])
@login_required
@admin_required
def toggle_model(filename):
    config = ModelConfig.query.filter_by(model_filename=filename).first_or_404()
    config.is_enabled = not config.is_enabled
    db.session.commit()
    flash(f"Model {filename} is now {'enabled' if config.is_enabled else 'disabled'}.", "success")
    return redirect(url_for('admin.models'))

@admin_bp.route('/predictions')
@login_required
@admin_required
def predictions():
    page = request.args.get('page', 1, type=int)
    model_filter = request.args.get('model')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    query = Prediction.query
    
    if model_filter:
        query = query.filter(Prediction.model_used == model_filter)
    if start_date:
        query = query.filter(func.date(Prediction.created_at) >= start_date)
    if end_date:
        query = query.filter(func.date(Prediction.created_at) <= end_date)
        
    pagination = query.order_by(Prediction.created_at.desc()).paginate(page=page, per_page=20, error_out=False)
    models = ModelConfig.query.all()
    
    return render_template('admin/predictions.html', 
                           pagination=pagination, 
                           models=models, 
                           model_filter=model_filter,
                           start_date=start_date,
                           end_date=end_date)
