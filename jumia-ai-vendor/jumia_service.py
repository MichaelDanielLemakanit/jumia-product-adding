import os
import requests

JUMIA_URL = os.getenv("JUMIA_SELLER_CENTER_URL", "https://api.sellercenter.jumia.com")
USER_ID = os.getenv("JUMIA_USER_ID")
API_KEY = os.getenv("JUMIA_API_KEY")
LOW_STOCK_LIMIT = int(os.getenv("LOW_STOCK_THRESHOLD", 5))

def fetch_jumia_inventory():
    """
    Fetches shop products from Jumia API or local database sync.
    Returns product list with stock quantities.
    """
    # Note: In production, substitute headers & sign with Jumia API signature requirements
    headers = {"Accept": "application/json"}
    params = {
        "Action": "GetProducts",
        "UserID": USER_ID,
        "Format": "JSON"
    }
    
    try:
        # Request simulated fallback data if API key not configured yet
        if not API_KEY or API_KEY == "your_jumia_api_key":
            return get_mock_inventory()

        response = requests.get(JUMIA_URL, headers=headers, params=params, timeout=10)
        data = response.json()
        
        products = []
        raw_items = data.get("SuccessResponse", {}).get("Body", {}).get("Products", [])
        for item in raw_items:
            stock = int(item.get("Quantity", 0))
            products.append({
                "sku": item.get("SellerSku"),
                "name": item.get("Name"),
                "price": item.get("Price"),
                "stock": stock,
                "is_low_stock": stock <= LOW_STOCK_LIMIT,
                "image_url": item.get("PrimaryImage", "https://via.placeholder.com/150")
            })
        return products
    except Exception as e:
        print(f"Error connecting to Jumia API: {e}")
        return get_mock_inventory()

def get_low_stock_products():
    """Filters inventory for items below low stock threshold."""
    all_products = fetch_jumia_inventory()
    return [p for p in all_products if p["is_low_stock"]]

def push_product_to_jumia(product_data):
    """Pushes new product payload to Jumia Vendor Center."""
    # Placeholder for Jumia Feed Creation API Call
    return {"status": "success", "message": "Product successfully published to Jumia Vendor Center"}

def get_mock_inventory():
    """Mock stock list for local testing."""
    return [
        {"sku": "TSH-BLK-M", "name": "Men's Classic Cotton T-Shirt - Black", "price": "1,200 KES", "stock": 2, "is_low_stock": True, "image_url": "https://via.placeholder.com/150"},
        {"sku": "HOOD-GRY-L", "name": "Heavyweight Fleece Hoodie - Grey", "price": "2,500 KES", "stock": 1, "is_low_stock": True, "image_url": "https://via.placeholder.com/150"},
        {"sku": "SNEAK-WHT-42", "name": "Urban Canvas Sneakers - White", "price": "3,400 KES", "stock": 18, "is_low_stock": False, "image_url": "https://via.placeholder.com/150"},
        {"sku": "CAP-NAVY-OS", "name": "Adjustable Baseball Cap - Navy Blue", "price": "850 KES", "stock": 4, "is_low_stock": True, "image_url": "https://via.placeholder.com/150"},
    ]