from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Product(db.Model):
    __tablename__ = 'products'

    id = db.Column(db.Integer, primary_key=True)
    sku = db.Column(db.String(100), unique=True, nullable=False)
    title = db.Column(db.String(255), nullable=False)
    category = db.Column(db.String(100), nullable=True)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    stock = db.Column(db.Integer, nullable=False, default=0)
    description = db.Column(db.Text, nullable=True)
    image_url = db.Column(db.Text, nullable=False)  # Stores public Cloudinary URL
    published_to_jumia = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self, low_stock_threshold=5):
        return {
            "id": self.id,
            "sku": self.sku,
            "name": self.title,
            "price": f"{self.price:,.2f} KES",
            "stock": self.stock,
            "is_low_stock": self.stock <= low_stock_threshold,
            "image_url": self.image_url,
            "published": self.published_to_jumia
        }