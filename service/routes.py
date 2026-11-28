from flask import jsonify, request, make_response, abort, url_for
from service.models import Account, DataValidationError
from service.common import status
from . import app


@app.errorhandler(DataValidationError)
def bad_request_err(err):
    return jsonify(status=400, error="Bad Request", message=str(err)), 400


@app.errorhandler(404)
def not_found_err(err):
    return jsonify(status=404, error="Not Found", message=str(err)), 404


@app.errorhandler(405)
def method_err(err):
    return jsonify(status=405, error="Method Not Allowed", message=str(err)), 405


@app.errorhandler(415)
def media_err(err):
    return jsonify(status=415, error="Unsupported Media Type", message=str(err)), 415


@app.route("/health")
def health():
    return jsonify(dict(status="OK")), status.HTTP_200_OK


@app.route("/")
def index():
    return jsonify(name="Account REST API Service", version="1.0"), status.HTTP_200_OK


@app.route("/accounts", methods=["POST"])
def create_accounts():
    if request.headers.get("Content-Type") != "application/json":
        abort(status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, "Content-Type must be application/json")
    account = Account().deserialize(request.get_json())
    account.create()
    loc = url_for("get_accounts", account_id=account.id, _external=True)
    return make_response(jsonify(account.serialize()), status.HTTP_201_CREATED, {"Location": loc})


@app.route("/accounts", methods=["GET"])
def list_accounts():
    return jsonify([a.serialize() for a in Account.all()]), status.HTTP_200_OK


@app.route("/accounts/<int:account_id>", methods=["GET"])
def get_accounts(account_id):
    account = Account.find(account_id)
    if not account:
        abort(status.HTTP_404_NOT_FOUND, f"Account {account_id} not found")
    return account.serialize(), status.HTTP_200_OK


@app.route("/accounts/<int:account_id>", methods=["PUT"])
def update_accounts(account_id):
    account = Account.find(account_id)
    if not account:
        abort(status.HTTP_404_NOT_FOUND, f"Account {account_id} not found")
    account.deserialize(request.get_json()).update()
    return account.serialize(), status.HTTP_200_OK


@app.route("/accounts/<int:account_id>", methods=["DELETE"])
def delete_accounts(account_id):
    account = Account.find(account_id)
    if account:
        account.delete()
    return "", status.HTTP_204_NO_CONTENT
