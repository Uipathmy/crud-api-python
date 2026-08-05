from flask import jsonify


def error_response(message: str, status_code: int = 400):
    return jsonify({"error": message}), status_code


def register_error_handlers(app):
    @app.errorhandler(404)
    def not_found(_error):
        return error_response("Resource not found.", 404)
