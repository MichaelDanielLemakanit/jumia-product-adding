import os
import cloudinary
import cloudinary.uploader

def init_cloudinary():
    """Initializes Cloudinary configuration with API keys."""
    cloudinary.config(
        cloud_name=os.getenv("CLOUDINARY_CLOUD_NAME"),
        api_key=os.getenv("CLOUDINARY_API_KEY"),
        api_secret=os.getenv("CLOUDINARY_API_SECRET"),
        secure=True
    )

def upload_to_cloudinary(image_file, folder="jumia_products"):
    """
    Uploads an image file object to Cloudinary.
    Returns: Direct HTTPS URL string required by Jumia Vendor Center.
    """
    init_cloudinary()
    
    upload_result = cloudinary.uploader.upload(
        image_file,
        folder=folder,
        use_filename=True,
        unique_filename=True
    )
    
    return upload_result.get("secure_url")