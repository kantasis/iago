from flask import Blueprint


stripe_bp = Blueprint("stripe", __name__)

from app.blueprints.stripe import routes
