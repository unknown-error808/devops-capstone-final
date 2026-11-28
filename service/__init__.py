from flask import Flask
from flask_talisman import Talisman
from flask_cors import CORS
from service import config

app = Flask(__name__)
app.config.from_object(config)
talisman = Talisman(app)
CORS(app)

from service import routes, models  # noqa: F401 E402

models.Account.init_db(app)
