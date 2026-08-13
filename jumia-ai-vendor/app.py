import os
import random
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

from models import db, Product
from cloudinary_service import upload_to_cloudinary
from ai_service import generate_product_details
from jumia_service import push_product_to_jumia

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-key")

# Database URL handler (handles postgres:// to postgresql:// fix for cloud providers like Render/Heroku)
db_url = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/jumia_db")
if db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql://", 1)

app.config["SQLALCHEMY_DATABASE_URI"] = db_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Initialize SQLAlchemy with Flask app
db.init_app(app)

# Automatically create tables in PostgreSQL on server startup
with app.app_context():
    db.create_all()

LOW_STOCK_LIMIT = int(os.getenv("LOW_STOCK_THRESHOLD", 5))

# --- HTML VIEWS ---

@app.route('/')
def dashboard():
    return render_template('dashboard.html')

@app.route('/add-product')
def add_product_page():
    return render_template('add_product.html')

@app.route('/inventory')
def inventory_page():
    return render_template('inventory.html')

# --- REST API ENDPOINTS ---

@app.route('/api/inventory', methods=['GET'])
def api_inventory():
    """Retrieves all store products directly from PostgreSQL."""
    products = Product.query.order_by(Product.created_at.desc()).all()
    product_list = [p.to_dict(LOW_STOCK_LIMIT) for p in products]
    return jsonify({"products": product_list, "total": len(product_list)})

@app.route('/api/generate-product', methods=['POST'])
def api_generate_product():
    """
    1. Receives uploaded photo and stores it on Cloudinary.
    2. Runs AI Vision model on image stream to generate titles and descriptions.
    3. Returns combined product metadata along with hosted Cloudinary URL.
    """
    if 'image' not in request.files:
        return jsonify({"error": "No image uploaded"}), 400
    
    file = request.files['image']
    if file.filename == '':
        return jsonify({"error": "No image selected"}), 400

    try:
        # Step 1: Upload to Cloudinary to generate direct HTTPS URL
        hosted_image_url = upload_to_cloudinary(file)

        # Step 2: Reset stream pointer and execute OpenAI Vision API
        file.seek(0)
        ai_data = generate_product_details(file)
        
        # Step 3: Attach hosted Cloudinary URL to output payload
        ai_data["image_url"] = hosted_image_url

        return jsonify({"success": True, "data": ai_data})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/publish-product', methods=['POST'])
def api_publish_product():
    """Saves new product to PostgreSQL and pushes listing payload to Jumia."""
    data = request.json
    if not data or 'title' not in data:
        return jsonify({"error": "Invalid payload"}), 400

    try:
        # Save product record into PostgreSQL
        new_product = Product(
            sku=data.get('sku', f"JUM-{random.randint(1000, 9999)}"),
            title=data['title'],
            category=data.get('category'),
            price=float(data.get('price', 0)),
            stock=int(data.get('stock', 10)),
            description=data.get('description'),
            image_url=data.get('image_url'),
            published_to_jumia=True
        )
        
        db.session.add(new_product)
        db.session.commit()

        # Call Jumia Vendor Center API
        jumia_res = push_product_to_jumia(data)

        return jsonify({
            "status": "success", 
            "message": "Product saved to PostgreSQL & published to Jumia Vendor Center!",
            "product": new_product.to_dict(LOW_STOCK_LIMIT)
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)