from flask import Blueprint

bank_bp = Blueprint('bank', __name__, url_prefix='/bank')

from . import routes
