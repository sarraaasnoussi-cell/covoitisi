from app.models import Utilisateur
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError
from wtforms import StringField, PasswordField, SubmitField
from flask_wtf import FlaskForm



class InscriptionForm(FlaskForm):
    nom = StringField("Nom", validators=[DataRequired(), Length(max=80)])
    email = StringField("Email", validators=[DataRequired(), Email()])
    telephone = StringField("Téléphone", validators=[Length(max=20)])
    mot_de_passe = PasswordField(
        "Mot de passe", validators=[DataRequired(), Length(min=6)]
    )
    confirmation = PasswordField(
        "Confirmer le mot de passe",
        validators=[DataRequired(), EqualTo("mot_de_passe", message="Les mots de passe ne correspondent pas.")],
    )
    submit = SubmitField("S'inscrire")

    def validate_email(self, field):
        if Utilisateur.query.filter_by(email=field.data.lower()).first():
            raise ValidationError("Cet email est déjà utilisé.")


class ConnexionForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    mot_de_passe = PasswordField("Mot de passe", validators=[DataRequired()])
    submit = SubmitField("Se connecter")
