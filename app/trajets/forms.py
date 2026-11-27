from datetime import datetime

from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField, FloatField, DateTimeLocalField, SubmitField
from wtforms.validators import DataRequired, NumberRange, Length, ValidationError


class TrajetForm(FlaskForm):
    ville_depart = StringField("Ville de départ", validators=[DataRequired(), Length(max=80)])
    ville_arrivee = StringField("Ville d'arrivée", validators=[DataRequired(), Length(max=80)])
    date_heure = DateTimeLocalField(
        "Date et heure", format="%Y-%m-%dT%H:%M", validators=[DataRequired()]
    )
    places_totales = IntegerField(
        "Nombre de places", validators=[DataRequired(), NumberRange(min=1, max=8)]
    )
    prix = FloatField("Prix par place (DT)", validators=[NumberRange(min=0)])
    submit = SubmitField("Enregistrer")

    def validate_date_heure(self, field):
        if field.data and field.data < datetime.now():
            raise ValidationError("La date doit être dans le futur.")