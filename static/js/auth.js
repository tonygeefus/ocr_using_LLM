/**
 * Authentication module for Document Processing System
 */

// Global authentication state
let currentUser = null;
let authToken = null;

// DOM Elements
const loginForm = document.getElementById('login-form');
const adminDashboard = document.getElementById('admin-dashboard');
const userDashboard = document.getElementById('user-dashboard');
const appHeader = document.getElementById('app-header');
const userInfo = document.getElementById('user-info');

/**
 * Initialize authentication module
 */
function initAuth() {
    // Event listeners for Enter key on login
    document.getElementById('username').addEventListener('keyup', (e) => {
        if (e.key === 'Enter') document.getElementById('password').focus();
    });
    
    document.getElementById('password').addEventListener('keyup', (e) => {
        if (e.key === 'Enter') document.getElementById('login-btn').click();
    });
    
    // Login button event listener
    document.getElementById('login-btn').addEventListener('click', handleLogin);
    
    // Logout button event listeners
    document.getElementById('logout-btn').addEventListener('click', handleLogout);
    document.getElementById('user-logout-btn').addEventListener('click', handleLogout);
    document.getElementById('global-logout-btn').addEventListener('click', handleLogout);
}

/**
 * Handle user login
 */
async function handleLogin() {
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;
    
    if (!username || !password) {
        showAlert('Please enter username and password', 'warning');
        return;
    }
    
    try {
        const response = await fetch('/api/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ username, password })
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || 'Login failed');
        }
        
        // Save authentication state
        currentUser = data;
        authToken = data.access_token;
        
        // Store token in localStorage for persistence
        localStorage.setItem('authToken', authToken);
        localStorage.setItem('currentUser', JSON.stringify(currentUser));
        
        // Show appropriate dashboard
        showDashboard(data.role);
        
        showAlert(`Welcome ${data.username}!`, 'success');
        
    } catch (error) {
        showAlert(`Login failed: ${error.message}`, 'danger');
    }
}

/**
 * Handle user logout
 */
function handleLogout() {
    // Clear authentication state
    currentUser = null;
    authToken = null;
    
    // Clear localStorage
    localStorage.removeItem('authToken');
    localStorage.removeItem('currentUser');
    
    // Hide header and dashboards, show login form
    appHeader.style.display = 'none';
    adminDashboard.style.display = 'none';
    userDashboard.style.display = 'none';
    loginForm.parentElement.parentElement.parentElement.style.display = 'flex';
    
    // Clear form fields
    document.getElementById('username').value = '';
    document.getElementById('password').value = '';
    
    showAlert('Logged out successfully', 'info');
}

/**
 * Show appropriate dashboard based on user role
 */
function showDashboard(role) {
    loginForm.parentElement.parentElement.parentElement.style.display = 'none';
    
    // Show header and update user info
    appHeader.style.display = 'block';
    userInfo.textContent = `Logged in as ${currentUser.username} (${currentUser.role})`;
    
    if (role === 'admin') {
        adminDashboard.style.display = 'flex';
        loadDocuments();
    } else {
        userDashboard.style.display = 'flex';
        loadDocumentTypes();
    }
}

/**
 * Get authorization headers for API calls
 */
function getAuthHeaders() {
    if (!authToken) {
        throw new Error('No authentication token available');
    }
    
    return {
        'Authorization': `Bearer ${authToken}`,
        'Content-Type': 'application/json'
    };
}

/**
 * Get authorization headers for form data
 */
function getAuthHeadersForFormData() {
    if (!authToken) {
        throw new Error('No authentication token available');
    }
    
    return {
        'Authorization': `Bearer ${authToken}`
    };
}

/**
 * Check if user is authenticated
 */
function isAuthenticated() {
    return authToken !== null && currentUser !== null;
}

/**
 * Check if user has admin role
 */
function isAdmin() {
    return isAuthenticated() && currentUser.role === 'admin';
}

/**
 * Restore authentication state from localStorage
 */
function restoreAuthState() {
    const storedToken = localStorage.getItem('authToken');
    const storedUser = localStorage.getItem('currentUser');
    
    if (storedToken && storedUser) {
        try {
            authToken = storedToken;
            currentUser = JSON.parse(storedUser);
            
            // Verify token is still valid by making a test request
            fetch('/api/admin/documents', {
                headers: getAuthHeaders()
            }).then(response => {
                if (response.ok) {
                    showDashboard(currentUser.role);
                } else {
                    // Token is invalid, clear auth state
                    handleLogout();
                }
            }).catch(() => {
                // Network error or token invalid
                handleLogout();
            });
            
        } catch (error) {
            // Invalid stored data, clear it
            handleLogout();
        }
    }
}

/**
 * Show alert message
 */
function showAlert(message, type = 'info') {
    // Create alert element
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
    alertDiv.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    // Add to body
    document.body.appendChild(alertDiv);
    
    // Auto-remove after 5 seconds
    setTimeout(() => {
        if (alertDiv.parentNode) {
            alertDiv.remove();
        }
    }, 5000);
}

// Initialize authentication when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    initAuth();
    restoreAuthState();
});
