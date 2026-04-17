# Create your Flask application here
# Custom exception: ValidationError
# Error handlers: errorhandler(404), errorhandler(500), errorhandler(ValidationError)
# Routes: /, /error-demo, /trigger-404, /trigger-500, /trigger-custom
# See README.md for complete code
from flask import Flask, render_template, abort
from config import Config


# Custom Exception Class
class ValidationError(Exception):
    """Custom validation error exception."""
    
    def __init__(self, message="Validation failed"):
        self.message = message
        super().__init__(self.message)


# Application Factory
def create_app(config_class=Config):
    """Create and configure the Flask application."""
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    return app


# Initialize application
app = create_app()


# ==================== Routes ====================

@app.route('/')
def home():
    """Home page route."""
    return render_template('index.html'), 200


@app.route('/error-demo')
def error_demo():
    """Error demo page route."""
    return render_template('error_demo.html'), 200


@app.route('/trigger-404')
def trigger_404():
    """Trigger a 404 Not Found error."""
    abort(404)


@app.route('/trigger-500')
def trigger_500():
    """Trigger a 500 Internal Server Error."""
    raise RuntimeError("This is a simulated internal server error")


@app.route('/trigger-custom')
def trigger_custom():
    """Trigger a custom ValidationError."""
    raise ValidationError("Invalid input: demo custom exception")


# ==================== Error Handlers ====================

@app.errorhandler(404)
def not_found_error(error):
    """Handle 404 Not Found errors."""
    return render_template('errors/404.html'), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 Internal Server errors."""
    return render_template('errors/500.html'), 500


@app.errorhandler(ValidationError)
def validation_error(error):
    """Handle custom ValidationError exceptions."""
    return render_template('errors/custom.html', error=error), 400


if __name__ == '__main__':
    app.run(debug=app.config['DEBUG'], port=5000)