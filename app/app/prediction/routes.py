import os
import uuid
from datetime import datetime
from flask import render_template, request, flash, redirect, url_for, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from . import prediction_bp
from .forms import PredictionForm
from .model_loader import get_available_models, load_model
from .model_loader import predict as run_prediction
from ..models.prediction import Prediction
from ..extensions import db

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@prediction_bp.route('/predict', methods=['GET', 'POST'])
@login_required
def predict():
    models = get_available_models()
    form = PredictionForm()
    form.model.choices = [(m['filename'], f"{m['display_name']} ({m['extension']})") for m in models]
    
    if form.validate_on_submit():
        file = form.image.data
        model_filename = form.model.data
        
        if file.filename == '':
            flash('No selected file', 'danger')
            return redirect(request.url)
            
        if not model_filename:
            flash('No model selected', 'danger')
            return redirect(request.url)
            
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            unique_filename = f"{uuid.uuid4().hex}_{filename}"
            upload_dir = os.path.join(current_app.root_path, 'static', 'uploads')
            os.makedirs(upload_dir, exist_ok=True)
            filepath = os.path.join(upload_dir, unique_filename)
            file.save(filepath)
            
            try:
                model = load_model(model_filename)
                if not model:
                    flash('Failed to load selected model', 'danger')
                    return redirect(request.url)
                    
                label, conf = run_prediction(model, filepath, model_filename)
                
                pred_record = Prediction(
                    user_id=current_user.id,
                    image_filename=unique_filename,
                    model_used=model_filename,
                    predicted_class=label,
                    confidence_score=conf
                )
                db.session.add(pred_record)
                db.session.commit()
                
                return render_template('prediction/predict.html', 
                                       form=form,
                                       models=models, 
                                       result={'label': label, 'confidence': round(conf * 100, 2), 'image': unique_filename})
            except Exception as e:
                flash(f'Error during prediction: {str(e)}', 'danger')
                return redirect(request.url)
        else:
            flash('Invalid file type. Only JPG, JPEG and PNG are allowed.', 'danger')
            return redirect(request.url)
            
    return render_template('prediction/predict.html', form=form, models=models)

@prediction_bp.route('/history')
@login_required
def history():
    page = request.args.get('page', 1, type=int)
    pagination = Prediction.query.filter_by(user_id=current_user.id)\
        .order_by(Prediction.created_at.desc())\
        .paginate(page=page, per_page=10, error_out=False)
        
    return render_template('prediction/history.html', pagination=pagination)
