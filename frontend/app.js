/**
 * Points Store - Frontend Application
 * Handles API communication and UI interactions
 */

// ============================================
// Configuration
// ============================================
const API_BASE_URL = '/api';
const TOKEN_REFRESH_INTERVAL = 14 * 60 * 1000; // 14 minutes

// ============================================
// State Management
// ============================================
const state = {
    user: null,
    accessToken: null,
    currentSection: 'home',
    products: {
        items: [],
        page: 1,
        pageSize: 20,
        total: 0
    },
    history: {
        items: [],
        page: 1,
        pageSize: 20,
        total: 0
    },
    merchantProducts: {
        items: [],
        page: 1,
        pageSize: 20,
        total: 0
    }
};

// ============================================
// API Client
// ============================================
async function apiRequest(endpoint, options = {}) {
    const url = endpoint.startsWith('http') ? endpoint : `${API_BASE_URL}${endpoint}`;

    const headers = {
        'Content-Type': 'application/json',
        ...options.headers
    };

    if (state.accessToken) {
        headers['Authorization'] = `Bearer ${state.accessToken}`;
    }

    try {
        const response = await fetch(url, {
            ...options,
            headers,
            credentials: 'include'
        });

        const data = await response.json();

        if (!response.ok) {
            throw {
                status: response.status,
                error: data.error || 'UNKNOWN_ERROR',
                message: data.message || '發生錯誤，請稍後再試'
            };
        }

        return data;
    } catch (error) {
        if (error.status) {
            throw error;
        }
        throw {
            status: 0,
            error: 'NETWORK_ERROR',
            message: '網路連線失敗，請檢查您的網路連線'
        };
    }
}

// ============================================
// Authentication
// ============================================
async function handleLogin(event) {
    event.preventDefault();

    const email = document.getElementById('login-email').value;
    const password = document.getElementById('login-password').value;
    const errorEl = document.getElementById('login-error');

    try {
        errorEl.textContent = '';
        const data = await apiRequest('/auth/login', {
            method: 'POST',
            body: JSON.stringify({ email, password })
        });

        state.accessToken = data.data.access_token;
        state.user = data.data.user;

        saveUserToStorage();
        updateUI();
        closeModal('login');
        showToast('登入成功！', 'success');

        // Start token refresh
        startTokenRefresh();

        // Load data
        loadProducts();
    } catch (error) {
        errorEl.textContent = error.message;
    }
}

async function handleRegister(event) {
    event.preventDefault();

    const name = document.getElementById('register-name').value;
    const email = document.getElementById('register-email').value;
    const password = document.getElementById('register-password').value;
    const role = document.getElementById('register-role').value;
    const merchantName = document.getElementById('register-merchant-name').value;
    const errorEl = document.getElementById('register-error');

    try {
        errorEl.textContent = '';

        const body = { name, email, password, role };
        if (role === 'merchant' && merchantName) {
            body.merchant_name = merchantName;
        }

        const data = await apiRequest('/auth/register', {
            method: 'POST',
            body: JSON.stringify(body)
        });

        state.accessToken = data.data.access_token;
        state.user = data.data.user;

        saveUserToStorage();
        updateUI();
        closeModal('register');
        showToast('註冊成功！歡迎加入', 'success');

        startTokenRefresh();
        loadProducts();
    } catch (error) {
        errorEl.textContent = error.message;
    }
}

async function refreshToken() {
    try {
        const data = await apiRequest('/auth/refresh', {
            method: 'POST'
        });

        state.accessToken = data.data.access_token;
        saveUserToStorage();
    } catch (error) {
        console.error('Token refresh failed:', error);
        logout();
    }
}

function startTokenRefresh() {
    setInterval(refreshToken, TOKEN_REFRESH_INTERVAL);
}

function logout() {
    apiRequest('/auth/logout', { method: 'POST' }).catch(() => { });

    state.user = null;
    state.accessToken = null;

    localStorage.removeItem('user');
    localStorage.removeItem('accessToken');

    updateUI();
    showSection('home');
    showToast('已登出', 'success');
}

function saveUserToStorage() {
    if (state.user) {
        localStorage.setItem('user', JSON.stringify(state.user));
    }
    if (state.accessToken) {
        localStorage.setItem('accessToken', state.accessToken);
    }
}

function loadUserFromStorage() {
    const user = localStorage.getItem('user');
    const token = localStorage.getItem('accessToken');

    if (user && token) {
        state.user = JSON.parse(user);
        state.accessToken = token;

        // Verify token is still valid
        refreshToken().catch(() => {
            state.user = null;
            state.accessToken = null;
            localStorage.removeItem('user');
            localStorage.removeItem('accessToken');
        });
    }
}

// ============================================
// Products
// ============================================
async function loadProducts() {
    const loading = document.getElementById('products-loading');
    const grid = document.getElementById('products-grid');

    try {
        loading.classList.add('active');
        grid.innerHTML = '';

        const search = document.getElementById('search-input').value;
        const [sortBy, sortOrder] = document.getElementById('sort-select').value.split('-');

        const params = new URLSearchParams({
            page: state.products.page,
            page_size: state.products.pageSize,
            sort_by: sortBy,
            sort_order: sortOrder
        });

        if (search) {
            params.append('search', search);
        }

        const data = await apiRequest(`/products?${params}`);

        state.products.items = data.data;
        state.products.total = data.total;

        renderProducts();
        renderPagination('products');
    } catch (error) {
        showToast(error.message, 'error');
    } finally {
        loading.classList.remove('active');
    }
}

function renderProducts() {
    const grid = document.getElementById('products-grid');

    if (state.products.items.length === 0) {
        grid.innerHTML = `
            <div class="empty-state" style="grid-column: 1 / -1;">
                <div class="empty-state-icon">📦</div>
                <div class="empty-state-title">沒有找到商品</div>
                <p>請嘗試不同的搜尋條件</p>
            </div>
        `;
        return;
    }

    grid.innerHTML = state.products.items.map(product => `
        <div class="product-card" onclick="showProductDetail(${product.id})">
            ${product.image_url
            ? `<img class="product-image" src="${product.image_url}" alt="${product.name}" onerror="this.outerHTML='<div class=\\'product-image-placeholder\\'>🎁</div>'">`
            : '<div class="product-image-placeholder">🎁</div>'
        }
            <div class="product-info">
                <h3 class="product-name">${escapeHtml(product.name)}</h3>
                <p class="product-merchant">${product.merchant ? escapeHtml(product.merchant.name) : ''}</p>
                <div class="product-footer">
                    <span class="product-points">💎 ${product.points_required}</span>
                    <span class="product-stock ${product.stock === 0 ? 'out' : product.stock < 10 ? 'low' : ''}">
                        ${product.stock === 0 ? '已售完' : `庫存 ${product.stock}`}
                    </span>
                </div>
            </div>
        </div>
    `).join('');
}

let searchTimeout;
function searchProducts() {
    clearTimeout(searchTimeout);
    searchTimeout = setTimeout(() => {
        state.products.page = 1;
        loadProducts();
    }, 300);
}

async function showProductDetail(productId) {
    try {
        const data = await apiRequest(`/products/${productId}`);
        const product = data.data;

        const detail = document.getElementById('product-detail');
        detail.innerHTML = `
            <div>
                ${product.image_url
                ? `<img class="product-detail-image" src="${product.image_url}" alt="${product.name}" onerror="this.outerHTML='<div class=\\'product-detail-image-placeholder\\'>🎁</div>'">`
                : '<div class="product-detail-image-placeholder">🎁</div>'
            }
            </div>
            <div class="product-detail-info">
                <h2>${escapeHtml(product.name)}</h2>
                <p class="product-detail-merchant">${product.merchant ? escapeHtml(product.merchant.name) : ''}</p>
                <p class="product-detail-description">${escapeHtml(product.description || '暫無描述')}</p>
                <div class="product-detail-points">💎 ${product.points_required} 點</div>
                <p class="product-detail-stock ${product.stock === 0 ? 'out' : ''}">
                    ${product.stock === 0 ? '已售完' : `庫存：${product.stock}`}
                </p>
                ${product.stock > 0 ? `
                    <div class="redeem-quantity">
                        <button class="quantity-btn" onclick="changeQuantity(-1)">-</button>
                        <span class="quantity-value" id="redeem-quantity">1</span>
                        <button class="quantity-btn" onclick="changeQuantity(1)">+</button>
                    </div>
                    <button class="btn btn-primary btn-block" onclick="redeemProduct(${product.id}, ${product.points_required})" ${!state.user ? 'disabled' : ''}>
                        ${state.user ? '立即兌換' : '請先登入'}
                    </button>
                ` : ''}
            </div>
        `;

        showModal('product');
    } catch (error) {
        showToast(error.message, 'error');
    }
}

let currentQuantity = 1;
function changeQuantity(delta) {
    currentQuantity = Math.max(1, Math.min(10, currentQuantity + delta));
    document.getElementById('redeem-quantity').textContent = currentQuantity;
}

async function redeemProduct(productId, pointsRequired) {
    if (!state.user) {
        showModal('login');
        return;
    }

    const totalCost = pointsRequired * currentQuantity;

    if (state.user.points < totalCost) {
        showToast(`點數不足！需要 ${totalCost} 點，目前餘額 ${state.user.points} 點`, 'error');
        return;
    }

    if (!confirm(`確定要兌換嗎？將扣除 ${totalCost} 點`)) {
        return;
    }

    try {
        const data = await apiRequest('/redemptions', {
            method: 'POST',
            body: JSON.stringify({
                product_id: productId,
                quantity: currentQuantity,
                idempotency_key: `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`
            })
        });

        // Update user points
        state.user.points = data.data.remaining_points;
        saveUserToStorage();
        updateUI();

        closeModal('product');
        showToast('兌換成功！', 'success');

        // Reload products to update stock
        loadProducts();

        // Reset quantity
        currentQuantity = 1;
    } catch (error) {
        showToast(error.message, 'error');
    }
}

// ============================================
// Top-up
// ============================================
function showTopupModal() {
    document.getElementById('topup-amount').value = '';
    document.getElementById('topup-error').textContent = '';
    showModal('topup');
}

function setTopupAmount(amount) {
    document.getElementById('topup-amount').value = amount;
}

async function handleTopup(event) {
    event.preventDefault();

    const amount = parseInt(document.getElementById('topup-amount').value);
    const errorEl = document.getElementById('topup-error');

    if (!amount || amount < 1) {
        errorEl.textContent = '請輸入有效金額';
        return;
    }

    try {
        errorEl.textContent = '';

        const data = await apiRequest('/users/me/topup', {
            method: 'POST',
            body: JSON.stringify({ amount })
        });

        state.user.points = data.data.new_balance;
        saveUserToStorage();
        updateUI();

        closeModal('topup');
        showToast(`儲值成功！新餘額：${data.data.new_balance} 點`, 'success');
    } catch (error) {
        errorEl.textContent = error.message;
    }
}

// ============================================
// Redemption History
// ============================================
async function loadHistory() {
    const list = document.getElementById('history-list');

    try {
        list.innerHTML = '<div class="loading active"><div class="spinner"></div><span>載入中...</span></div>';

        const params = new URLSearchParams({
            page: state.history.page,
            page_size: state.history.pageSize
        });

        const data = await apiRequest(`/redemptions?${params}`);

        state.history.items = data.data;
        state.history.total = data.total;

        renderHistory();
        renderPagination('history');
    } catch (error) {
        list.innerHTML = `<div class="empty-state"><div class="empty-state-icon">❌</div><p>${error.message}</p></div>`;
    }
}

function renderHistory() {
    const list = document.getElementById('history-list');

    if (state.history.items.length === 0) {
        list.innerHTML = `
            <div class="empty-state">
                <div class="empty-state-icon">📋</div>
                <div class="empty-state-title">還沒有兌換紀錄</div>
                <p>快去兌換喜歡的商品吧！</p>
            </div>
        `;
        return;
    }

    list.innerHTML = state.history.items.map(item => `
        <div class="history-item">
            ${item.product?.image_url
            ? `<img class="history-image" src="${item.product.image_url}" alt="${item.product.name}" onerror="this.outerHTML='<div class=\\'history-image-placeholder\\'>🎁</div>'">`
            : '<div class="history-image-placeholder">🎁</div>'
        }
            <div class="history-info">
                <div class="history-name">${item.product ? escapeHtml(item.product.name) : '商品已下架'}</div>
                <div class="history-date">${formatDate(item.created_at)} · 數量：${item.quantity}</div>
            </div>
            <div class="history-meta">
                <div class="history-points">-${item.points_cost} 點</div>
                <span class="history-status ${item.status}">${item.status === 'success' ? '成功' : '失敗'}</span>
            </div>
        </div>
    `).join('');
}

// ============================================
// Merchant Products
// ============================================
async function loadMerchantProducts() {
    const container = document.getElementById('merchant-products');

    try {
        container.innerHTML = '<div class="loading active"><div class="spinner"></div><span>載入中...</span></div>';

        const data = await apiRequest('/products/merchant/my-products');

        state.merchantProducts.items = data.data;
        state.merchantProducts.total = data.total;

        renderMerchantProducts();
    } catch (error) {
        container.innerHTML = `<div class="empty-state"><div class="empty-state-icon">❌</div><p>${error.message}</p></div>`;
    }
}

function renderMerchantProducts() {
    const container = document.getElementById('merchant-products');

    if (state.merchantProducts.items.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <div class="empty-state-icon">📦</div>
                <div class="empty-state-title">還沒有商品</div>
                <p>點擊「新增商品」開始上架吧！</p>
            </div>
        `;
        return;
    }

    container.innerHTML = state.merchantProducts.items.map(product => `
        <div class="merchant-product-item">
            ${product.image_url
            ? `<img class="merchant-product-image" src="${product.image_url}" alt="${product.name}" onerror="this.outerHTML='<div class=\\'history-image-placeholder\\'>🎁</div>'">`
            : '<div class="history-image-placeholder" style="width:100px;height:100px;">🎁</div>'
        }
            <div class="merchant-product-info">
                <div class="merchant-product-name">${escapeHtml(product.name)}</div>
                <div class="merchant-product-meta">
                    <span>💎 ${product.points_required} 點</span>
                    <span>庫存：${product.stock}</span>
                </div>
                <div class="merchant-product-status">
                    <span class="status-badge ${product.status}">${product.status === 'active' ? '上架中' : '已下架'}</span>
                </div>
            </div>
            <div class="merchant-product-actions">
                <button class="btn btn-secondary btn-sm" onclick="editProduct(${product.id})">編輯</button>
                <button class="btn btn-${product.status === 'active' ? 'danger' : 'success'} btn-sm" onclick="toggleProductStatus(${product.id}, '${product.status}')">
                    ${product.status === 'active' ? '下架' : '上架'}
                </button>
            </div>
        </div>
    `).join('');
}

function showProductModal(productId = null) {
    const title = document.getElementById('product-form-title');
    const form = document.getElementById('product-form');

    form.reset();
    document.getElementById('product-form-id').value = productId || '';
    document.getElementById('product-form-error').textContent = '';

    if (productId) {
        title.textContent = '編輯商品';
        const product = state.merchantProducts.items.find(p => p.id === productId);
        if (product) {
            document.getElementById('product-form-name').value = product.name;
            document.getElementById('product-form-description').value = product.description || '';
            document.getElementById('product-form-points').value = product.points_required;
            document.getElementById('product-form-stock').value = product.stock;
            document.getElementById('product-form-image').value = product.image_url || '';
        }
    } else {
        title.textContent = '新增商品';
    }

    showModal('product-form');
}

function editProduct(productId) {
    showProductModal(productId);
}

async function handleProductSubmit(event) {
    event.preventDefault();

    const productId = document.getElementById('product-form-id').value;
    const errorEl = document.getElementById('product-form-error');

    const body = {
        name: document.getElementById('product-form-name').value,
        description: document.getElementById('product-form-description').value || null,
        points_required: parseInt(document.getElementById('product-form-points').value),
        stock: parseInt(document.getElementById('product-form-stock').value),
        image_url: document.getElementById('product-form-image').value || null
    };

    try {
        errorEl.textContent = '';

        if (productId) {
            await apiRequest(`/products/${productId}`, {
                method: 'PUT',
                body: JSON.stringify(body)
            });
            showToast('商品更新成功！', 'success');
        } else {
            await apiRequest('/products', {
                method: 'POST',
                body: JSON.stringify(body)
            });
            showToast('商品新增成功！', 'success');
        }

        closeModal('product-form');
        loadMerchantProducts();
    } catch (error) {
        errorEl.textContent = error.message;
    }
}

async function toggleProductStatus(productId, currentStatus) {
    const newStatus = currentStatus === 'active' ? 'inactive' : 'active';

    try {
        await apiRequest(`/products/${productId}/status`, {
            method: 'PATCH',
            body: JSON.stringify({ status: newStatus })
        });

        showToast(`商品已${newStatus === 'active' ? '上架' : '下架'}`, 'success');
        loadMerchantProducts();
    } catch (error) {
        showToast(error.message, 'error');
    }
}

// ============================================
// UI Utilities
// ============================================
function showSection(section) {
    // Update nav links
    document.querySelectorAll('.nav-link').forEach(link => {
        link.classList.toggle('active', link.dataset.section === section);
    });

    // Show section
    document.querySelectorAll('.section').forEach(s => {
        s.classList.remove('active');
    });
    document.getElementById(`section-${section}`).classList.add('active');

    state.currentSection = section;

    // Load data for section
    if (section === 'home') {
        loadProducts();
    } else if (section === 'history' && state.user) {
        loadHistory();
    } else if (section === 'merchant' && state.user?.role === 'merchant') {
        loadMerchantProducts();
    }
}

function showModal(name) {
    document.getElementById(`modal-${name}`).classList.add('active');
    document.body.style.overflow = 'hidden';
}

function closeModal(name) {
    document.getElementById(`modal-${name}`).classList.remove('active');
    document.body.style.overflow = '';
}

function toggleMerchantName() {
    const role = document.getElementById('register-role').value;
    const group = document.getElementById('merchant-name-group');
    group.style.display = role === 'merchant' ? 'block' : 'none';
}

function toggleUserDropdown() {
    document.getElementById('user-dropdown').classList.toggle('active');
}

// Close dropdown when clicking outside
document.addEventListener('click', (e) => {
    if (!e.target.closest('.user-menu')) {
        document.getElementById('user-dropdown')?.classList.remove('active');
    }
});

function updateUI() {
    const authButtons = document.getElementById('auth-buttons');
    const userMenu = document.getElementById('user-menu');
    const pointsDisplay = document.getElementById('points-display');
    const navHistory = document.getElementById('nav-history');
    const navMerchant = document.getElementById('nav-merchant');

    if (state.user) {
        authButtons.style.display = 'none';
        userMenu.style.display = 'block';
        pointsDisplay.style.display = 'flex';
        navHistory.style.display = 'block';

        document.getElementById('user-avatar').textContent = state.user.name.charAt(0).toUpperCase();
        document.getElementById('user-name').textContent = state.user.name;
        document.getElementById('user-points').textContent = state.user.points;
        document.getElementById('dropdown-email').textContent = state.user.email;
        document.getElementById('dropdown-role').textContent = state.user.role === 'merchant' ? '商家' : '用戶';

        if (state.user.role === 'merchant') {
            navMerchant.style.display = 'block';
        } else {
            navMerchant.style.display = 'none';
        }
    } else {
        authButtons.style.display = 'flex';
        userMenu.style.display = 'none';
        pointsDisplay.style.display = 'none';
        navHistory.style.display = 'none';
        navMerchant.style.display = 'none';
    }
}

function showToast(message, type = 'success') {
    const container = document.getElementById('toast-container');
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;

    const icon = type === 'success' ? '✓' : type === 'error' ? '✗' : '⚠';
    toast.innerHTML = `
        <span class="toast-icon">${icon}</span>
        <span>${escapeHtml(message)}</span>
    `;

    container.appendChild(toast);

    setTimeout(() => {
        toast.remove();
    }, 3000);
}

function renderPagination(type) {
    const data = state[type === 'products' ? 'products' : 'history'];
    const container = document.getElementById(`${type}-pagination`);
    const totalPages = Math.ceil(data.total / data.pageSize);

    if (totalPages <= 1) {
        container.innerHTML = '';
        return;
    }

    let html = '';

    // Previous button
    html += `<button class="page-btn" onclick="changePage('${type}', ${data.page - 1})" ${data.page === 1 ? 'disabled' : ''}>‹</button>`;

    // Page numbers
    for (let i = 1; i <= totalPages; i++) {
        if (i === 1 || i === totalPages || (i >= data.page - 1 && i <= data.page + 1)) {
            html += `<button class="page-btn ${i === data.page ? 'active' : ''}" onclick="changePage('${type}', ${i})">${i}</button>`;
        } else if (i === data.page - 2 || i === data.page + 2) {
            html += '<span style="color: var(--color-text-muted);">...</span>';
        }
    }

    // Next button
    html += `<button class="page-btn" onclick="changePage('${type}', ${data.page + 1})" ${data.page === totalPages ? 'disabled' : ''}>›</button>`;

    container.innerHTML = html;
}

function changePage(type, page) {
    if (type === 'products') {
        state.products.page = page;
        loadProducts();
    } else {
        state.history.page = page;
        loadHistory();
    }
}

function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('zh-TW', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

// ============================================
// Initialization
// ============================================
document.addEventListener('DOMContentLoaded', () => {
    loadUserFromStorage();
    updateUI();
    loadProducts();
});
