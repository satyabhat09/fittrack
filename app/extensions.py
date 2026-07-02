"""
Flask extension instances.

Defined here (not in __init__.py) so models, blueprints, and services can
import `db`, `cache`, etc. without circular-import issues. Each extension
is bound to the app later via `extension.init_app(app)` in the factory.
"""
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_caching import Cache
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
cache = Cache()
limiter = Limiter(key_func=get_remote_address)

login_manager.login_view = "auth.login"
login_manager.login_message_category = "info"
