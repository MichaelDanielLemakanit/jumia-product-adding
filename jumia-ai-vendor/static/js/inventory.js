document.addEventListener("DOMContentLoaded", () => {
    // Determine which page we are on and load relevant data
    if (document.getElementById('low-stock-table-body')) {
        loadDashboardData();
    }
    if (document.getElementById('full-inventory-body')) {
        loadFullInventory();
    }
});

async function loadDashboardData() {
    try {
        const response = await fetch('/api/inventory');
        const data = await response.json();
        const products = data.products || [];

        const lowStockItems = products.filter(p => p.is_low_stock);
        
        // Update metric badges
        document.getElementById('low-stock-count').innerText = lowStockItems.length;
        document.getElementById('total-stock-count').innerText = products.length;

        // Populate Table
        const tbody = document.getElementById('low-stock-table-body');
        if (lowStockItems.length === 0) {
            tbody.innerHTML = `<tr><td colspan="5" class="p-4 text-center text-green-600 font-medium">✨ All stock levels are sufficient!</td></tr>`;
            return;
        }

        tbody.innerHTML = lowStockItems.map(item => `
            <tr class="hover:bg-red-50/50">
                <td class="p-3 font-medium flex items-center space-x-3">
                    <img src="${item.image_url}" class="w-10 h-10 object-cover rounded border">
                    <span>${item.name}</span>
                </td>
                <td class="p-3 text-gray-500 font-mono text-xs">${item.sku}</td>
                <td class="p-3">${item.price}</td>
                <td class="p-3 font-bold text-red-600">${item.stock} left</td>
                <td class="p-3"><span class="bg-red-100 text-red-700 px-2 py-1 rounded text-xs font-bold">REORDER</span></td>
            </tr>
        `).join('');
    } catch (err) {
        console.error("Error fetching stock:", err);
    }
}

async function loadFullInventory() {
    try {
        const response = await fetch('/api/inventory');
        const data = await response.json();
        const products = data.products || [];

        const tbody = document.getElementById('full-inventory-body');
        tbody.innerHTML = products.map(item => `
            <tr class="hover:bg-gray-50">
                <td class="p-4 font-medium flex items-center space-x-3">
                    <img src="${item.image_url}" class="w-10 h-10 object-cover rounded border">
                    <span>${item.name}</span>
                </td>
                <td class="p-4 text-gray-500 font-mono text-xs">${item.sku}</td>
                <td class="p-4">${item.price}</td>
                <td class="p-4 font-bold ${item.is_low_stock ? 'text-red-600' : 'text-gray-800'}">${item.stock}</td>
                <td class="p-4">
                    ${item.is_low_stock 
                        ? '<span class="bg-red-100 text-red-700 px-2.5 py-1 rounded-full text-xs font-bold">⚠️ Low Stock</span>' 
                        : '<span class="bg-green-100 text-green-700 px-2.5 py-1 rounded-full text-xs font-bold">In Stock</span>'}
                </td>
            </tr>
        `).join('');
    } catch (err) {
        console.error("Error loading inventory:", err);
    }
}