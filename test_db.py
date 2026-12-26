
from app import create_app, db
from app.models import User, File

app = create_app()

with app.app_context():
    db.create_all()

    print("Database tables created successfully!")
    print("Available tables:", list(db.metadata.tables.keys()))
