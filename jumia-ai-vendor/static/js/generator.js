// Image File Previewing & AI Generation Trigger
function previewSelectedImage(event) {
    const file = event.target.files[0];
    if (file) {
        const reader = new FileReader();
        reader.onload = function(e) {
            document.getElementById('image-preview').src = e.target.result;
            document.getElementById('image-preview').classList.remove('hidden');
            document.getElementById('upload-placeholder').classList.add('hidden');
            document.getElementById('btn-generate').disabled = false;
        }
        reader.readAsDataURL(file);
    }
}

async function generateProductWithAI() {
    const imageInput = document.getElementById('image-input');
    if (!imageInput.files[0]) return;

    const formData = new FormData();
    formData.append('image', imageInput.files[0]);

    // UI Loading state
    document.getElementById('loading-spinner').classList.remove('hidden');
    document.getElementById('btn-generate').disabled = true;

    try {
        const response = await fetch('/api/generate-product', {
            method: 'POST',
            body: formData
        });

        const result = await response.json();
        
        if (result.success) {
            const data = result.data;
            document.getElementById('out-title').value = data.title || '';
            document.getElementById('out-category').value = data.category || '';
            document.getElementById('out-description').value = data.description || '';
        } else {
            alert("Error generating product details: " + result.error);
        }
    } catch (err) {
        alert("Failed to communicate with AI server.");
        console.error(err);
    } finally {
        document.getElementById('loading-spinner').classList.add('hidden');
        document.getElementById('btn-generate').disabled = false;
    }
}

async function publishToJumia() {
    const payload = {
        title: document.getElementById('out-title').value,
        category: document.getElementById('out-category').value,
        price: document.getElementById('out-price').value,
        description: document.getElementById('out-description').value
    };

    const response = await fetch('/api/publish-product', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
    });

    const result = await response.json();
    alert(result.message);
}