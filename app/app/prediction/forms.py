from flask_wtf import FlaskForm
from wtforms import FileField, SelectField, SubmitField
from wtforms.validators import DataRequired

class PredictionForm(FlaskForm):
    model = SelectField('Model', validators=[DataRequired()], choices=[])
    image = FileField('Image', validators=[DataRequired()])
    submit = SubmitField('Run Analysis')