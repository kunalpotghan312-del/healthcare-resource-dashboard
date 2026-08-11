from app import create_app
from app.extensions import db
from app import models  # noqa: F401 ensures models are registered before create_all

app = create_app()

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)