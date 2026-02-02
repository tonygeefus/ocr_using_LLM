/**
 * Main application module for Document Processing System
 */

// Application state
const app = {
    version: '2.0.0',
    initialized: false
};

/**
 * Initialize the application
 */
function initApp() {
    if (app.initialized) return;
    
    console.log(`Document Processing System v${app.version} - JavaScript loaded at:`, new Date().toISOString());
    
    // Initialize all modules
    try {
        // Auth module is initialized in auth.js
        // Document config module is initialized in document-config.js
        
        // Set up global error handling
        setupErrorHandling();
        
        // Set up utility functions
        setupUtilities();
        
        app.initialized = true;
        console.log('Application initialized successfully');
        
    } catch (error) {
        console.error('Failed to initialize application:', error);
        showAlert('Application initialization failed. Please refresh the page.', 'danger');
    }
}

/**
 * Setup global error handling
 */
function setupErrorHandling() {
    // Handle unhandled promise rejections
    window.addEventListener('unhandledrejection', (event) => {
        console.error('Unhandled promise rejection:', event.reason);
        showAlert('An unexpected error occurred. Please try again.', 'danger');
    });
    
    // Handle general errors
    window.addEventListener('error', (event) => {
        console.error('Global error:', event.error);
    });
}

/**
 * Setup utility functions
 */
function setupUtilities() {
    // Add loading state management
    window.setLoadingState = function(elementId, isLoading) {
        const element = document.getElementById(elementId);
        if (element) {
            element.style.display = isLoading ? 'block' : 'none';
        }
    };
    
    // Add form validation utilities
    window.validateForm = function(formId) {
        const form = document.getElementById(formId);
        if (!form) return false;
        
        const inputs = form.querySelectorAll('input[required], select[required], textarea[required]');
        let isValid = true;
        
        inputs.forEach(input => {
            if (!input.value.trim()) {
                input.classList.add('is-invalid');
                isValid = false;
            } else {
                input.classList.remove('is-invalid');
            }
        });
        
        return isValid;
    };
    
    // Add file size validation
    window.validateFileSize = function(file, maxSizeMB = 10) {
        const maxSize = maxSizeMB * 1024 * 1024; // Convert to bytes
        return file.size <= maxSize;
    };
    
    // Add file type validation
    window.validateFileType = function(file, allowedTypes) {
        return allowedTypes.includes(file.type);
    };
    
    // Add debounce utility
    window.debounce = function(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    };
}

/**
 * Format file size for display
 */
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

/**
 * Format date for display
 */
function formatDate(dateString) {
    try {
        const date = new Date(dateString);
        return date.toLocaleString();
    } catch (error) {
        return dateString;
    }
}

/**
 * Copy text to clipboard
 */
async function copyToClipboard(text) {
    try {
        await navigator.clipboard.writeText(text);
        showAlert('Copied to clipboard!', 'success');
    } catch (error) {
        console.error('Failed to copy to clipboard:', error);
        showAlert('Failed to copy to clipboard', 'warning');
    }
}

/**
 * Download data as JSON file
 */
function downloadJSON(data, filename = 'data.json') {
    const jsonString = JSON.stringify(data, null, 2);
    const blob = new Blob([jsonString], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
}

/**
 * Show confirmation dialog
 */
function showConfirmDialog(message, onConfirm, onCancel = null) {
    if (confirm(message)) {
        if (typeof onConfirm === 'function') {
            onConfirm();
        }
    } else {
        if (typeof onCancel === 'function') {
            onCancel();
        }
    }
}

/**
 * Create loading overlay
 */
function createLoadingOverlay(message = 'Loading...') {
    const overlay = document.createElement('div');
    overlay.id = 'loading-overlay';
    overlay.className = 'position-fixed top-0 start-0 w-100 h-100 d-flex align-items-center justify-content-center';
    overlay.style.cssText = 'background-color: rgba(0,0,0,0.5); z-index: 9999;';
    
    overlay.innerHTML = `
        <div class="card text-center p-4">
            <div class="spinner-border text-primary mb-3" role="status">
                <span class="visually-hidden">Loading...</span>
            </div>
            <p class="mb-0">${message}</p>
        </div>
    `;
    
    document.body.appendChild(overlay);
    return overlay;
}

/**
 * Remove loading overlay
 */
function removeLoadingOverlay() {
    const overlay = document.getElementById('loading-overlay');
    if (overlay) {
        overlay.remove();
    }
}

/**
 * Handle API errors consistently
 */
function handleAPIError(error, context = '') {
    console.error(`API Error ${context}:`, error);
    
    let message = 'An unexpected error occurred';
    
    if (error.message) {
        message = error.message;
    } else if (typeof error === 'string') {
        message = error;
    }
    
    // Handle specific error types
    if (message.includes('401') || message.includes('Unauthorized')) {
        message = 'Session expired. Please log in again.';
        // Trigger logout
        if (typeof handleLogout === 'function') {
            setTimeout(handleLogout, 2000);
        }
    } else if (message.includes('403') || message.includes('Forbidden')) {
        message = 'You do not have permission to perform this action.';
    } else if (message.includes('404') || message.includes('Not Found')) {
        message = 'The requested resource was not found.';
    } else if (message.includes('500') || message.includes('Internal Server Error')) {
        message = 'Server error. Please try again later.';
    }
    
    showAlert(message, 'danger');
}

/**
 * Validate JSON key format
 */
function isValidJsonKey(key) {
    // Check if key matches pattern: lowercase letters, numbers, underscores only
    const pattern = /^[a-z0-9_]+$/;
    return pattern.test(key) && key.length > 0;
}

/**
 * Sanitize JSON key
 */
function sanitizeJsonKey(key) {
    return key
        .toLowerCase()
        .replace(/[^a-z0-9_]/g, '')
        .replace(/^_+|_+$/g, '') // Remove leading/trailing underscores
        .substring(0, 50); // Limit length
}

/**
 * Check if browser supports required features
 */
function checkBrowserSupport() {
    const requiredFeatures = [
        'fetch',
        'Promise',
        'localStorage',
        'FormData',
        'FileReader'
    ];
    
    const unsupported = requiredFeatures.filter(feature => !(feature in window));
    
    if (unsupported.length > 0) {
        showAlert(
            `Your browser does not support required features: ${unsupported.join(', ')}. Please update your browser.`,
            'danger'
        );
        return false;
    }
    
    return true;
}

// Initialize application when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    // Check browser support first
    if (!checkBrowserSupport()) {
        return;
    }
    
    // Initialize the application
    initApp();
});

// Export utilities for global use
window.app = app;
window.formatFileSize = formatFileSize;
window.formatDate = formatDate;
window.copyToClipboard = copyToClipboard;
window.downloadJSON = downloadJSON;
window.showConfirmDialog = showConfirmDialog;
window.createLoadingOverlay = createLoadingOverlay;
window.removeLoadingOverlay = removeLoadingOverlay;
window.handleAPIError = handleAPIError;
window.isValidJsonKey = isValidJsonKey;
window.sanitizeJsonKey = sanitizeJsonKey;
