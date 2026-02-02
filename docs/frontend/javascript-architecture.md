# 🎨 Frontend JavaScript Architecture

> **Modern Frontend Architecture with Vanilla JavaScript**

## 📋 Overview

This document details the frontend architecture, JavaScript module organization, and UI patterns used in the OCR Document Processing System's web interface.

---

## 🏗️ Frontend Architecture

### **Architecture Overview**

```
┌─────────────────────────────────────────────────────────────────┐
│                    Frontend Architecture                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐ │
│  │   Presentation  │  │   Application   │  │   Data Layer    │ │
│  │     Layer       │  │     Layer       │  │                 │ │
│  │                 │  │                 │  │                 │ │
│  │ • Bootstrap UI  │  │ • App Logic     │  │ • API Client    │ │
│  │ • HTML Template │  │ • State Mgmt    │  │ • Local Storage │ │
│  │ • CSS Styling   │  │ • Event Handling│  │ • Session Mgmt  │ │
│  │ • Responsive    │  │ • Navigation    │  │ • Data Caching  │ │
│  │   Design        │  │ • Validation    │  │                 │ │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘ │
│           │                       │                       │    │
│           │ DOM Manipulation      │ API Calls             │    │
│           ├──────────────────────►├──────────────────────►│    │
│           │                       │                       │    │
│           │ UI Updates            │ Data Flow             │    │
│           │◄──────────────────────┼──────────────────────◄│    │
│           │                       │                       │    │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                    FastAPI Backend                             │
│                                                                 │
│  • RESTful API Endpoints                                       │
│  • JWT Authentication                                          │
│  • Document Processing                                         │
│  • Real-time Status Updates                                    │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📁 Module Structure

### **JavaScript Module Organization**

```
static/js/
├── app.js                      # Main application controller
├── auth.js                     # Authentication & session management
├── document-config.js          # Document configuration UI
└── enhanced-field-config.js    # Enhanced field management
```

### **Module Dependencies**

```
┌─────────────────┐
│     app.js      │ ◄─── Main Application Entry Point
│                 │
│ • Init System   │
│ • Route Handler │
│ • Global State  │
│ • Error Handler │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│    auth.js      │    │document-config  │    │enhanced-field   │
│                 │    │     .js         │    │   -config.js    │
│ • Login/Logout  │    │                 │    │                 │
│ • Token Mgmt    │    │ • Config UI     │    │ • Field Builder │
│ • Role Check    │    │ • Form Handler  │    │ • Array Fields  │
│ • Session       │    │ • Validation    │    │ • Nested Fields │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

---

## 🔧 Core Modules

### **1. Application Controller (app.js)**

```javascript
/**
 * Main application controller
 * Handles initialization, routing, and global state management
 */
class OCRApp {
    constructor() {
        this.currentUser = null;
        this.currentView = 'login';
        this.apiClient = new APIClient();
        this.eventBus = new EventBus();
        
        this.init();
    }
    
    /**
     * Initialize application
     */
    init() {
        console.log('Initializing OCR Document Processing System...');
        
        // Check for existing session
        this.checkExistingSession();
        
        // Setup global event listeners
        this.setupEventListeners();
        
        // Initialize UI components
        this.initializeComponents();
        
        // Setup error handling
        this.setupErrorHandling();
        
        console.log('Application initialized successfully');
    }
    
    /**
     * Check for existing authentication session
     */
    checkExistingSession() {
        const token = localStorage.getItem('auth_token');
        const userData = localStorage.getItem('user_data');
        
        if (token && userData) {
            try {
                this.currentUser = JSON.parse(userData);
                this.apiClient.setAuthToken(token);
                this.showDashboard();
            } catch (error) {
                console.error('Invalid session data:', error);
                this.clearSession();
                this.showLogin();
            }
        } else {
            this.showLogin();
        }
    }
    
    /**
     * Setup global event listeners
     */
    setupEventListeners() {
        // Navigation events
        this.eventBus.on('navigate', (view) => {
            this.navigate(view);
        });
        
        // Authentication events
        this.eventBus.on('login-success', (userData) => {
            this.handleLoginSuccess(userData);
        });
        
        this.eventBus.on('logout', () => {
            this.handleLogout();
        });
        
        // Error events
        this.eventBus.on('api-error', (error) => {
            this.handleAPIError(error);
        });
        
        // Document processing events
        this.eventBus.on('document-processed', (result) => {
            this.handleDocumentProcessed(result);
        });
    }
    
    /**
     * Initialize UI components
     */
    initializeComponents() {
        // Initialize tooltips
        const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
        tooltipTriggerList.map(function (tooltipTriggerEl) {
            return new bootstrap.Tooltip(tooltipTriggerEl);
        });
        
        // Initialize modals
        this.initializeModals();
        
        // Setup form validation
        this.setupFormValidation();
    }
    
    /**
     * Navigation handler
     */
    navigate(view) {
        console.log(`Navigating to: ${view}`);
        
        // Hide all views
        document.querySelectorAll('.view').forEach(el => {
            el.style.display = 'none';
        });
        
        // Show target view
        const targetView = document.getElementById(`${view}-view`);
        if (targetView) {
            targetView.style.display = 'block';
            this.currentView = view;
        }
        
        // Update navigation state
        this.updateNavigation(view);
    }
    
    /**
     * Handle successful login
     */
    handleLoginSuccess(userData) {
        this.currentUser = userData;
        localStorage.setItem('user_data', JSON.stringify(userData));
        
        // Set API token
        this.apiClient.setAuthToken(userData.access_token);
        localStorage.setItem('auth_token', userData.access_token);
        
        // Navigate to appropriate dashboard
        this.showDashboard();
        
        // Show success message
        this.showNotification('Login successful!', 'success');
    }
    
    /**
     * Handle logout
     */
    handleLogout() {
        this.clearSession();
        this.showLogin();
        this.showNotification('Logged out successfully', 'info');
    }
    
    /**
     * Clear user session
     */
    clearSession() {
        this.currentUser = null;
        localStorage.removeItem('auth_token');
        localStorage.removeItem('user_data');
        this.apiClient.clearAuthToken();
    }
    
    /**
     * Show appropriate dashboard based on user role
     */
    showDashboard() {
        if (this.currentUser.role === 'admin') {
            this.navigate('admin-dashboard');
        } else {
            this.navigate('user-dashboard');
        }
    }
    
    /**
     * Show login view
     */
    showLogin() {
        this.navigate('login');
    }
    
    /**
     * Show notification to user
     */
    showNotification(message, type = 'info') {
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
        alertDiv.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        
        const container = document.getElementById('notification-container') || document.body;
        container.appendChild(alertDiv);
        
        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (alertDiv.parentNode) {
                alertDiv.parentNode.removeChild(alertDiv);
            }
        }, 5000);
    }
    
    /**
     * Handle API errors globally
     */
    handleAPIError(error) {
        console.error('API Error:', error);
        
        if (error.status === 401) {
            this.showNotification('Session expired. Please login again.', 'warning');
            this.handleLogout();
        } else if (error.status === 403) {
            this.showNotification('Access denied. Insufficient permissions.', 'danger');
        } else {
            this.showNotification(`Error: ${error.message || 'An unexpected error occurred'}`, 'danger');
        }
    }
}

/**
 * Event Bus for decoupled communication
 */
class EventBus {
    constructor() {
        this.events = {};
    }
    
    on(event, callback) {
        if (!this.events[event]) {
            this.events[event] = [];
        }
        this.events[event].push(callback);
    }
    
    emit(event, data) {
        if (this.events[event]) {
            this.events[event].forEach(callback => callback(data));
        }
    }
    
    off(event, callback) {
        if (this.events[event]) {
            this.events[event] = this.events[event].filter(cb => cb !== callback);
        }
    }
}

/**
 * API Client for backend communication
 */
class APIClient {
    constructor() {
        this.baseURL = '';
        this.authToken = null;
    }
    
    setAuthToken(token) {
        this.authToken = token;
    }
    
    clearAuthToken() {
        this.authToken = null;
    }
    
    async request(endpoint, options = {}) {
        const url = `${this.baseURL}${endpoint}`;
        const headers = {
            'Content-Type': 'application/json',
            ...options.headers
        };
        
        if (this.authToken) {
            headers['Authorization'] = `Bearer ${this.authToken}`;
        }
        
        try {
            const response = await fetch(url, {
                ...options,
                headers
            });
            
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }
            
            return await response.json();
        } catch (error) {
            console.error('API Request failed:', error);
            throw error;
        }
    }
    
    // Convenience methods
    async get(endpoint) {
        return this.request(endpoint, { method: 'GET' });
    }
    
    async post(endpoint, data) {
        return this.request(endpoint, {
            method: 'POST',
            body: JSON.stringify(data)
        });
    }
    
    async delete(endpoint) {
        return this.request(endpoint, { method: 'DELETE' });
    }
}

// Initialize application when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    window.ocrApp = new OCRApp();
});
```

### **2. Authentication Module (auth.js)**

```javascript
/**
 * Authentication and session management
 */
class AuthManager {
    constructor(eventBus, apiClient) {
        this.eventBus = eventBus;
        this.apiClient = apiClient;
        this.setupEventListeners();
    }
    
    /**
     * Setup authentication event listeners
     */
    setupEventListeners() {
        // Login form submission
        const loginForm = document.getElementById('login-form');
        if (loginForm) {
            loginForm.addEventListener('submit', (e) => {
                e.preventDefault();
                this.handleLogin(e.target);
            });
        }
        
        // Logout button
        document.addEventListener('click', (e) => {
            if (e.target.matches('.logout-btn')) {
                this.handleLogout();
            }
        });
    }
    
    /**
     * Handle login form submission
     */
    async handleLogin(form) {
        const formData = new FormData(form);
        const credentials = {
            username: formData.get('username'),
            password: formData.get('password')
        };
        
        // Show loading state
        const submitBtn = form.querySelector('button[type="submit"]');
        const originalText = submitBtn.textContent;
        submitBtn.textContent = 'Logging in...';
        submitBtn.disabled = true;
        
        try {
            const response = await this.apiClient.post('/api/login', credentials);
            
            // Emit login success event
            this.eventBus.emit('login-success', response);
            
        } catch (error) {
            console.error('Login failed:', error);
            this.showLoginError('Invalid username or password');
        } finally {
            // Restore button state
            submitBtn.textContent = originalText;
            submitBtn.disabled = false;
        }
    }
    
    /**
     * Handle logout
     */
    handleLogout() {
        this.eventBus.emit('logout');
    }
    
    /**
     * Show login error message
     */
    showLoginError(message) {
        const errorDiv = document.getElementById('login-error');
        if (errorDiv) {
            errorDiv.textContent = message;
            errorDiv.style.display = 'block';
            
            // Hide after 5 seconds
            setTimeout(() => {
                errorDiv.style.display = 'none';
            }, 5000);
        }
    }
    
    /**
     * Check if user has required role
     */
    hasRole(requiredRole) {
        const userData = JSON.parse(localStorage.getItem('user_data') || '{}');
        return userData.role === requiredRole;
    }
    
    /**
     * Get current user data
     */
    getCurrentUser() {
        return JSON.parse(localStorage.getItem('user_data') || 'null');
    }
    
    /**
     * Check if user is authenticated
     */
    isAuthenticated() {
        return !!localStorage.getItem('auth_token');
    }
}

// Initialize when app is ready
document.addEventListener('DOMContentLoaded', () => {
    if (window.ocrApp) {
        window.authManager = new AuthManager(window.ocrApp.eventBus, window.ocrApp.apiClient);
    }
});
```

### **3. Document Configuration Module (document-config.js)**

```javascript
/**
 * Document configuration management
 */
class DocumentConfigManager {
    constructor(eventBus, apiClient) {
        this.eventBus = eventBus;
        this.apiClient = apiClient;
        this.currentDocuments = [];
        this.setupEventListeners();
    }
    
    /**
     * Setup event listeners for document configuration
     */
    setupEventListeners() {
        // Document configuration form
        const configForm = document.getElementById('document-config-form');
        if (configForm) {
            configForm.addEventListener('submit', (e) => {
                e.preventDefault();
                this.handleDocumentConfiguration(e.target);
            });
        }
        
        // Document list actions
        document.addEventListener('click', (e) => {
            if (e.target.matches('.delete-document-btn')) {
                this.handleDeleteDocument(e.target.dataset.documentId);
            } else if (e.target.matches('.view-document-btn')) {
                this.handleViewDocument(e.target.dataset.documentId);
            }
        });
        
        // Load documents when admin dashboard is shown
        this.eventBus.on('navigate', (view) => {
            if (view === 'admin-dashboard') {
                this.loadDocuments();
            }
        });
    }
    
    /**
     * Handle document configuration form submission
     */
    async handleDocumentConfiguration(form) {
        const formData = new FormData(form);
        
        // Show loading state
        const submitBtn = form.querySelector('button[type="submit"]');
        const originalText = submitBtn.textContent;
        submitBtn.textContent = 'Processing...';
        submitBtn.disabled = true;
        
        try {
            const response = await this.apiClient.request('/api/admin/document/enhanced/configure', {
                method: 'POST',
                body: formData,
                headers: {} // Let browser set Content-Type for FormData
            });
            
            // Show success message
            this.eventBus.emit('show-notification', {
                message: 'Document configuration created successfully!',
                type: 'success'
            });
            
            // Reset form
            form.reset();
            
            // Reload documents list
            this.loadDocuments();
            
            // Show field configuration modal
            this.showFieldConfigurationModal(response);
            
        } catch (error) {
            console.error('Document configuration failed:', error);
            this.eventBus.emit('show-notification', {
                message: `Configuration failed: ${error.message}`,
                type: 'danger'
            });
        } finally {
            // Restore button state
            submitBtn.textContent = originalText;
            submitBtn.disabled = false;
        }
    }
    
    /**
     * Load documents list
     */
    async loadDocuments() {
        try {
            const response = await this.apiClient.get('/api/admin/documents');
            this.currentDocuments = response.documents || [];
            this.renderDocumentsList();
        } catch (error) {
            console.error('Failed to load documents:', error);
            this.eventBus.emit('api-error', error);
        }
    }
    
    /**
     * Render documents list in UI
     */
    renderDocumentsList() {
        const container = document.getElementById('documents-list');
        if (!container) return;
        
        if (this.currentDocuments.length === 0) {
            container.innerHTML = `
                <div class="text-center text-muted py-4">
                    <i class="fas fa-file-alt fa-3x mb-3"></i>
                    <p>No document configurations found.</p>
                    <p>Create your first document configuration to get started.</p>
                </div>
            `;
            return;
        }
        
        const documentsHTML = this.currentDocuments.map(doc => `
            <div class="col-md-6 col-lg-4 mb-3">
                <div class="card">
                    <div class="card-body">
                        <h5 class="card-title">${this.escapeHtml(doc.documentName)}</h5>
                        <p class="card-text">
                            <small class="text-muted">
                                Created by: ${this.escapeHtml(doc.createdBy)}<br>
                                Created: ${new Date(doc.createdAt).toLocaleDateString()}
                            </small>
                        </p>
                        <div class="btn-group" role="group">
                            <button type="button" class="btn btn-sm btn-outline-primary view-document-btn" 
                                    data-document-id="${doc.documentId}">
                                <i class="fas fa-eye"></i> View
                            </button>
                            <button type="button" class="btn btn-sm btn-outline-danger delete-document-btn" 
                                    data-document-id="${doc.documentId}">
                                <i class="fas fa-trash"></i> Delete
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        `).join('');
        
        container.innerHTML = `<div class="row">${documentsHTML}</div>`;
    }
    
    /**
     * Handle document deletion
     */
    async handleDeleteDocument(documentId) {
        if (!confirm('Are you sure you want to delete this document configuration?')) {
            return;
        }
        
        try {
            await this.apiClient.delete(`/api/admin/document/${documentId}`);
            
            this.eventBus.emit('show-notification', {
                message: 'Document configuration deleted successfully',
                type: 'success'
            });
            
            // Reload documents list
            this.loadDocuments();
            
        } catch (error) {
            console.error('Failed to delete document:', error);
            this.eventBus.emit('show-notification', {
                message: `Failed to delete document: ${error.message}`,
                type: 'danger'
            });
        }
    }
    
    /**
     * Handle document viewing
     */
    async handleViewDocument(documentId) {
        try {
            const response = await this.apiClient.get(`/api/admin/document/${documentId}/preview`);
            this.showDocumentPreviewModal(response);
        } catch (error) {
            console.error('Failed to load document preview:', error);
            this.eventBus.emit('api-error', error);
        }
    }
    
    /**
     * Show field configuration modal
     */
    showFieldConfigurationModal(configData) {
        // This would integrate with enhanced-field-config.js
        if (window.enhancedFieldConfig) {
            window.enhancedFieldConfig.showConfigurationModal(configData);
        }
    }
    
    /**
     * Show document preview modal
     */
    showDocumentPreviewModal(documentData) {
        const modal = document.getElementById('document-preview-modal');
        if (!modal) return;
        
        // Populate modal with document data
        const modalBody = modal.querySelector('.modal-body');
        modalBody.innerHTML = `
            <h5>${this.escapeHtml(documentData.documentName)}</h5>
            <p><strong>Type:</strong> ${this.escapeHtml(documentData.documentType || 'Unknown')}</p>
            <p><strong>Fields:</strong> ${documentData.fields ? documentData.fields.length : 0}</p>
            
            <h6>Sample JSON Structure:</h6>
            <pre><code>${JSON.stringify(documentData.sampleJsonStructure || {}, null, 2)}</code></pre>
        `;
        
        // Show modal
        const bootstrapModal = new bootstrap.Modal(modal);
        bootstrapModal.show();
    }
    
    /**
     * Escape HTML to prevent XSS
     */
    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
}

// Initialize when app is ready
document.addEventListener('DOMContentLoaded', () => {
    if (window.ocrApp) {
        window.documentConfigManager = new DocumentConfigManager(
            window.ocrApp.eventBus, 
            window.ocrApp.apiClient
        );
    }
});
```

---

## 🎯 Real-time Features

### **Status Polling Implementation**

```javascript
/**
 * Real-time status polling for document processing
 */
class StatusPoller {
    constructor(apiClient) {
        this.apiClient = apiClient;
        this.activePolls = new Map();
        this.pollInterval = 2000; // 2 seconds
    }
    
    /**
     * Start polling for processing status
     */
    startPolling(processingId, callback) {
        if (this.activePolls.has(processingId)) {
            this.stopPolling(processingId);
        }
        
        const poll = async () => {
            try {
                const status = await this.apiClient.get(`/api/processing/${processingId}/status`);
                
                // Call callback with status
                callback(status);
                
                // Stop polling if completed or failed
                if (status.status === 'completed' || status.status === 'failed') {
                    this.stopPolling(processingId);
                }
                
            } catch (error) {
                console.error('Status polling error:', error);
                callback({ status: 'error', error: error.message });
                this.stopPolling(processingId);
            }
        };
        
        // Start immediate poll
        poll();
        
        // Set up interval polling
        const intervalId = setInterval(poll, this.pollInterval);
        this.activePolls.set(processingId, intervalId);
    }
    
    /**
     * Stop polling for specific processing ID
     */
    stopPolling(processingId) {
        const intervalId = this.activePolls.get(processingId);
        if (intervalId) {
            clearInterval(intervalId);
            this.activePolls.delete(processingId);
        }
    }
    
    /**
     * Stop all active polling
     */
    stopAllPolling() {
        this.activePolls.forEach((intervalId) => {
            clearInterval(intervalId);
        });
        this.activePolls.clear();
    }
}
```

### **Progress Indicator Component**

```javascript
/**
 * Progress indicator for document processing
 */
class ProgressIndicator {
    constructor(containerId) {
        this.container = document.getElementById(containerId);
        this.currentStep = 0;
        this.steps = [
            'Uploading document',
            'Analyzing structure',
            'Extracting fields',
            'Processing complete'
        ];
    }
    
    /**
     * Show progress indicator
     */
    show() {
        if (!this.container) return;
        
        this.container.innerHTML = `
            <div class="progress-container">
                <div class="progress mb-3">
                    <div class="progress-bar progress-bar-striped progress-bar-animated" 
                         role="progressbar" style="width: 0%"></div>
                </div>
                <div class="progress-steps">
                    ${this.steps.map((step, index) => `
                        <div class="step ${index === 0 ? 'active' : ''}" data-step="${index}">
                            <i class="fas fa-circle"></i>
                            <span>${step}</span>
                        </div>
                    `).join('')}
                </div>
            </div>
        `;
        
        this.container.style.display = 'block';
    }
    
    /**
     * Update progress to specific step
     */
    updateProgress(step) {
        if (!this.container || step < 0 || step >= this.steps.length) return;
        
        this.currentStep = step;
        const progressPercent = ((step + 1) / this.steps.length) * 100;
        
        // Update progress bar
        const progressBar = this.container.querySelector('.progress-bar');
        if (progressBar) {
            progressBar.style.width = `${progressPercent}%`;
        }
        
        // Update step indicators
        const stepElements = this.container.querySelectorAll('.step');
        stepElements.forEach((el, index) => {
            el.classList.remove('active', 'completed');
            if (index < step) {
                el.classList.add('completed');
            } else if (index === step) {
                el.classList.add('active');
            }
        });
    }
    
    /**
     * Show completion state
     */
    showComplete() {
        this.updateProgress(this.steps.length - 1);
        
        const progressBar = this.container.querySelector('.progress-bar');
        if (progressBar) {
            progressBar.classList.remove('progress-bar-animated');
            progressBar.classList.add('bg-success');
        }
    }
    
    /**
     * Show error state
     */
    showError(message) {
        const progressBar = this.container.querySelector('.progress-bar');
        if (progressBar) {
            progressBar.classList.remove('progress-bar-animated');
            progressBar.classList.add('bg-danger');
        }
        
        // Show error message
        const errorDiv = document.createElement('div');
        errorDiv.className = 'alert alert-danger mt-2';
        errorDiv.textContent = message;
        this.container.appendChild(errorDiv);
    }
    
    /**
     * Hide progress indicator
     */
    hide() {
        if (this.container) {
            this.container.style.display = 'none';
        }
    }
}
```

---

## 📱 Responsive Design Patterns

### **Mobile-First CSS Architecture**

```css
/* Mobile-first responsive design */
.document-grid {
    display: grid;
    grid-template-columns: 1fr;
    gap: 1rem;
    padding: 1rem;
}

/* Tablet and up */
@media (min-width: 768px) {
    .document-grid {
        grid-template-columns: repeat(2, 1fr);
        padding: 1.5rem;
    }
}

/* Desktop and up */
@media (min-width: 1024px) {
    .document-grid {
        grid-template-columns: repeat(3, 1fr);
        padding: 2rem;
    }
}

/* Large desktop */
@media (min-width: 1200px) {
    .document-grid {
        grid-template-columns: repeat(4, 1fr);
    }
}
```

### **Responsive Navigation**

```javascript
/**
 * Responsive navigation handler
 */
class ResponsiveNavigation {
    constructor() {
        this.setupMobileMenu();
        this.setupResponsiveHandlers();
    }
    
    setupMobileMenu() {
        const mobileToggle = document.querySelector('.mobile-menu-toggle');
        const mobileMenu = document.querySelector('.mobile-menu');
        
        if (mobileToggle && mobileMenu) {
            mobileToggle.addEventListener('click', () => {
                mobileMenu.classList.toggle('show');
            });
        }
    }
    
    setupResponsiveHandlers() {
        window.addEventListener('resize', () => {
            this.handleResize();
        });
        
        // Initial call
        this.handleResize();
    }
    
    handleResize() {
        const width = window.innerWidth;
        
        // Hide mobile menu on desktop
        if (width >= 768) {
            const mobileMenu = document.querySelector('.mobile-menu');
            if (mobileMenu) {
                mobileMenu.classList.remove('show');
            }
        }
        
        // Adjust layout based on screen size
        this.adjustLayout(width);
    }
    
    adjustLayout(width) {
        const container = document.querySelector('.main-container');
        if (!container) return;
        
        if (width < 768) {
