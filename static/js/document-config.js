/**
 * Document configuration module for Document Processing System
 */

// Global variables
let currentDocumentId = null;
let currentFields = [];

// DOM Elements
const documentsTable = document.getElementById('documents-table');
const documentTypeSelect = document.getElementById('document-type');
const configLoader = document.getElementById('config-loader');
const documentsLoader = document.getElementById('documents-loader');
const userLoader = document.getElementById('user-loader');

/**
 * Initialize document configuration module
 */
function initDocumentConfig() {
    // Start configuration button
    document.getElementById('start-config-btn').addEventListener('click', handleStartConfiguration);
    
    // Process document button
    document.getElementById('process-document-btn').addEventListener('click', handleProcessDocument);
}

/**
 * Handle start configuration - Enhanced mode only
 */
async function handleStartConfiguration() {
    const documentName = document.getElementById('document-name').value;
    const webhookUrl = document.getElementById('webhook-url').value;
    const fileInput = document.getElementById('document-sample');
    const documentType = document.getElementById('document-type-select').value;
    
    if (!documentName || !webhookUrl || !fileInput.files.length) {
        showAlert('Please fill all fields and upload a sample document', 'warning');
        return;
    }
    
    try {
        configLoader.style.display = 'block';
        document.getElementById('document-config-form').style.display = 'none';
        
        const formData = new FormData();
        formData.append('documentName', documentName);
        formData.append('webhook', webhookUrl);
        formData.append('documentSample', fileInput.files[0]);
        if (documentType) {
            formData.append('documentType', documentType);
        }
        
        // Use enhanced configuration endpoint
        const response = await fetch('/api/admin/document/enhanced/configure', {
            method: 'POST',
            headers: getAuthHeadersForFormData(),
            body: formData
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || data.message || 'Configuration failed');
        }
        
        // Store current document ID
        currentDocumentId = data.documentId;
        currentFields = data.fields;
        
        // Initialize enhanced field configuration
        if (window.initializeEnhancedFieldConfig) {
            window.initializeEnhancedFieldConfig(data);
        }
        
        // Show enhanced configuration interface
        document.getElementById('enhanced-configuration').style.display = 'block';
        configLoader.style.display = 'none';
        
        showAlert('Document fields extracted successfully! Configure your enhanced structure.', 'success');
        
    } catch (error) {
        console.error('Configuration Error:', error);
        configLoader.style.display = 'none';
        document.getElementById('document-config-form').style.display = 'block';
        showAlert(`Configuration failed: ${error.message}`, 'danger');
    }
}

/**
 * Reset configuration form
 */
function resetConfigurationForm() {
    document.getElementById('enhanced-configuration').style.display = 'none';
    document.getElementById('document-config-form').style.display = 'block';
    document.getElementById('document-name').value = '';
    document.getElementById('webhook-url').value = '';
    document.getElementById('document-sample').value = '';
    document.getElementById('document-type-select').value = '';
    currentDocumentId = null;
    currentFields = [];
}

/**
 * Load documents for admin dashboard
 */
async function loadDocuments() {
    if (!isAuthenticated()) return;
    
    try {
        documentsLoader.style.display = 'block';
        documentsTable.innerHTML = '';
        
        const response = await fetch('/api/admin/documents', {
            headers: getAuthHeaders()
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || data.message || 'Failed to load documents');
        }
        
        data.documents.forEach(doc => {
            const row = document.createElement('tr');
            
            // Determine if this is an enhanced document
            const isEnhanced = doc.fields.some(f => f.field_type && f.data_type);
            const fieldStructureType = isEnhanced ? 'Enhanced' : 'Simple';
            
            // Format fields display based on type
            let fieldsDisplay = '';
            if (isEnhanced) {
                // Enhanced fields - show structure
                const simpleFields = doc.fields.filter(f => f.field_type === 'simple' || !f.field_type);
                const arrayFields = doc.fields.filter(f => f.field_type === 'array');
                
                fieldsDisplay += simpleFields.map(f => 
                    `<span class="field-tag field-simple">${f.human_name}</span>`
                ).join('');
                
                fieldsDisplay += arrayFields.map(f => 
                    `<span class="field-tag field-array"><i class="fas fa-list"></i> ${f.human_name}</span>`
                ).join('');
                
                if (fieldsDisplay === '') {
                    fieldsDisplay = '<span class="text-muted">No fields configured</span>';
                }
            } else {
                // Simple fields
                fieldsDisplay = doc.fields.map(f => 
                    `<span class="field-tag">${f.human_name}</span>`
                ).join('');
            }
            
            row.innerHTML = `
                <td>
                    ${doc.documentName}
                    <br><small class="text-muted">${fieldStructureType} Structure</small>
                </td>
                <td>
                    <small>/api/process/${doc.documentId}</small>
                </td>
                <td>
                    ${fieldsDisplay}
                </td>
                <td>${new Date(doc.createdAt).toLocaleString()}</td>
                <td>
                    <button class="btn btn-sm btn-outline-danger" onclick="deleteDocument('${doc.documentId}', '${doc.documentName}')">
                        <i class="fas fa-trash"></i> Delete
                    </button>
                </td>
            `;
            
            documentsTable.appendChild(row);
        });
        
    } catch (error) {
        showAlert(`Error loading documents: ${error.message}`, 'danger');
    } finally {
        documentsLoader.style.display = 'none';
    }
}

/**
 * Delete document configuration
 */
async function deleteDocument(documentId, documentName) {
    const confirmed = confirm(`Are you sure you want to delete the document type "${documentName}"?\n\nThis will also delete all related processing history and cannot be undone.`);
    
    if (!confirmed) return;
    
    try {
        const response = await fetch(`/api/admin/document/${documentId}`, {
            method: 'DELETE',
            headers: getAuthHeaders()
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || data.message || 'Failed to delete document');
        }
        
        showAlert(`Document type "${documentName}" deleted successfully!`, 'success');
        
        // Reload documents list
        loadDocuments();
        
        // Reload document types for user dashboard if visible
        if (document.getElementById('user-dashboard').style.display !== 'none') {
            loadDocumentTypes();
        }
        
    } catch (error) {
        showAlert(`Failed to delete document: ${error.message}`, 'danger');
    }
}

/**
 * Load document types for user dashboard
 */
async function loadDocumentTypes() {
    if (!isAuthenticated()) return;
    
    try {
        const response = await fetch('/api/admin/documents', {
            headers: getAuthHeaders()
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || data.message || 'Failed to load document types');
        }
        
        // Clear existing options
        documentTypeSelect.innerHTML = '<option value="">Select document type...</option>';
        
        // Add document types
        data.documents.forEach(doc => {
            const option = document.createElement('option');
            option.value = doc.documentId;
            option.textContent = doc.documentName;
            documentTypeSelect.appendChild(option);
        });
        
    } catch (error) {
        showAlert(`Error loading document types: ${error.message}`, 'danger');
    }
}

/**
 * Handle document processing
 */
async function handleProcessDocument() {
    const documentType = document.getElementById('document-type').value;
    const fileInput = document.getElementById('document-file');
    
    if (!documentType || !fileInput.files.length) {
        showAlert('Please select document type and upload a file', 'warning');
        return;
    }
    
    try {
        userLoader.style.display = 'block';
        document.getElementById('process-result').style.display = 'none';
        
        const formData = new FormData();
        formData.append('document', fileInput.files[0]);
        
        const response = await fetch(`/api/process/${documentType}`, {
            method: 'POST',
            headers: getAuthHeadersForFormData(),
            body: formData
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || data.message || 'Processing failed');
        }
        
        // Show acknowledgment with processing ID
        showAlert(`Document processing initiated! Processing ID: ${data.processing_id}`, 'info');
        
        // Start polling for status
        pollProcessingStatus(data.processing_id);
        
    } catch (error) {
        showAlert(`Processing failed: ${error.message}`, 'danger');
        userLoader.style.display = 'none';
    }
}

/**
 * Poll processing status
 */
async function pollProcessingStatus(processingId, maxAttempts = 60) {
    let attempts = 0;
    
    const poll = async () => {
        try {
            attempts++;
            
            const response = await fetch(`/api/processing/${processingId}/status`, {
                headers: getAuthHeaders()
            });
            
            if (!response.ok) {
                throw new Error('Failed to get processing status');
            }
            
            const statusData = await response.json();
            
            // Update UI based on status
            updateProcessingStatus(statusData);
            
            if (statusData.status === 'completed') {
                // Show final results
                document.getElementById('extracted-data-json').textContent = 
                    JSON.stringify(statusData.result_data, null, 2);
                document.getElementById('process-result').style.display = 'block';
                userLoader.style.display = 'none';
                
                showAlert('Document processed successfully! Results have been sent to the configured webhook.', 'success');
                return;
                
            } else if (statusData.status === 'failed') {
                userLoader.style.display = 'none';
                showAlert(`Processing failed: ${statusData.error || 'Unknown error'}`, 'danger');
                return;
                
            } else if (attempts >= maxAttempts) {
                userLoader.style.display = 'none';
                showAlert('Processing timeout. Please check the webhook for results.', 'warning');
                return;
            }
            
            // Continue polling if still processing
            setTimeout(poll, 2000); // Poll every 2 seconds
            
        } catch (error) {
            console.error('Error polling status:', error);
            attempts++;
            
            if (attempts >= maxAttempts) {
                userLoader.style.display = 'none';
                showAlert('Unable to get processing status. Please check the webhook for results.', 'warning');
                return;
            }
            
            // Retry after delay
            setTimeout(poll, 2000);
        }
    };
    
    // Start polling after a short delay
    setTimeout(poll, 1000);
}

/**
 * Update processing status in UI
 */
function updateProcessingStatus(statusData) {
    const statusMessages = {
        'pending': 'Processing queued...',
        'processing': 'Processing document with AI...',
        'completed': 'Processing completed!',
        'failed': 'Processing failed'
    };
    
    const message = statusMessages[statusData.status] || 'Unknown status';
    
    // Update loader text if visible
    const loaderText = userLoader.querySelector('p');
    if (loaderText && userLoader.style.display !== 'none') {
        loaderText.textContent = message;
    }
    
    console.log(`Processing ${statusData.processing_id}: ${message}`);
}

/**
 * Load user processing history
 */
async function loadProcessingHistory() {
    if (!isAuthenticated()) return;
    
    const historyTable = document.getElementById('history-table');
    const historyLoader = document.getElementById('history-loader');
    const noHistory = document.getElementById('no-history');
    
    try {
        historyLoader.style.display = 'block';
        historyTable.innerHTML = '';
        noHistory.style.display = 'none';
        
        const response = await fetch('/api/user/processing-history', {
            headers: getAuthHeaders()
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || data.message || 'Failed to load processing history');
        }
        
        if (data.history.length === 0) {
            noHistory.style.display = 'block';
        } else {
            data.history.forEach(record => {
                const row = document.createElement('tr');
                
                const statusBadge = getStatusBadge(record.status);
                const processedAt = new Date(record.created_at).toLocaleString();
                
                row.innerHTML = `
                    <td>${record.document_name}</td>
                    <td>${statusBadge}</td>
                    <td>${processedAt}</td>
                    <td>
                        ${record.status === 'completed' && record.result_data ? 
                            `<button class="btn btn-sm btn-outline-primary" onclick="viewProcessingResult('${record.processing_id}')">
                                <i class="fas fa-eye"></i> View
                            </button>` : 
                            record.status === 'failed' && record.error ?
                            `<button class="btn btn-sm btn-outline-warning" onclick="viewProcessingError('${record.processing_id}')">
                                <i class="fas fa-exclamation-triangle"></i> Error
                            </button>` :
                            '<span class="text-muted">-</span>'
                        }
                    </td>
                `;
                
                historyTable.appendChild(row);
            });
        }
        
    } catch (error) {
        showAlert(`Error loading processing history: ${error.message}`, 'danger');
    } finally {
        historyLoader.style.display = 'none';
    }
}

/**
 * Get status badge HTML
 */
function getStatusBadge(status) {
    const badges = {
        'completed': '<span class="badge bg-success">Completed</span>',
        'failed': '<span class="badge bg-danger">Failed</span>',
        'processing': '<span class="badge bg-warning">Processing</span>',
        'pending': '<span class="badge bg-secondary">Pending</span>'
    };
    
    return badges[status] || `<span class="badge bg-light text-dark">${status}</span>`;
}

/**
 * View processing result
 */
async function viewProcessingResult(processingId) {
    try {
        const response = await fetch(`/api/processing/${processingId}/status`, {
            headers: getAuthHeaders()
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || data.message || 'Failed to load processing result');
        }
        
        // Create modal to show result
        const modal = document.createElement('div');
        modal.className = 'modal fade';
        modal.innerHTML = `
            <div class="modal-dialog modal-lg">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title">Processing Result</h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body">
                        <div class="mb-3">
                            <strong>Processing ID:</strong> ${data.processing_id}<br>
                            <strong>Document:</strong> ${data.document_id}<br>
                            <strong>Status:</strong> ${getStatusBadge(data.status)}<br>
                            <strong>Processed At:</strong> ${new Date(data.created_at).toLocaleString()}
                        </div>
                        <div class="card">
                            <div class="card-header d-flex justify-content-between align-items-center">
                                <span>Extracted Data</span>
                                <button class="btn btn-sm btn-outline-secondary" onclick="copyToClipboard('${JSON.stringify(data.result_data).replace(/'/g, "\\'")}')">
                                    <i class="fas fa-copy"></i> Copy
                                </button>
                            </div>
                            <div class="card-body">
                                <pre class="json-preview">${JSON.stringify(data.result_data, null, 2)}</pre>
                            </div>
                        </div>
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
                        <button type="button" class="btn btn-primary" onclick="downloadJSON(${JSON.stringify(data.result_data)}, 'processing-result-${processingId}.json')">
                            <i class="fas fa-download"></i> Download JSON
                        </button>
                    </div>
                </div>
            </div>
        `;
        
        document.body.appendChild(modal);
        const bootstrapModal = new bootstrap.Modal(modal);
        bootstrapModal.show();
        
        // Remove modal from DOM when hidden
        modal.addEventListener('hidden.bs.modal', () => {
            document.body.removeChild(modal);
        });
        
    } catch (error) {
        showAlert(`Error loading processing result: ${error.message}`, 'danger');
    }
}

/**
 * View processing error
 */
async function viewProcessingError(processingId) {
    try {
        const response = await fetch(`/api/processing/${processingId}/status`, {
            headers: getAuthHeaders()
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || data.message || 'Failed to load processing error');
        }
        
        // Create modal to show error
        const modal = document.createElement('div');
        modal.className = 'modal fade';
        modal.innerHTML = `
            <div class="modal-dialog">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title">Processing Error</h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body">
                        <div class="mb-3">
                            <strong>Processing ID:</strong> ${data.processing_id}<br>
                            <strong>Document:</strong> ${data.document_id}<br>
                            <strong>Status:</strong> ${getStatusBadge(data.status)}<br>
                            <strong>Failed At:</strong> ${new Date(data.updated_at || data.created_at).toLocaleString()}
                        </div>
                        <div class="alert alert-danger">
                            <strong>Error:</strong><br>
                            ${data.error || 'Unknown error occurred'}
                        </div>
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
                    </div>
                </div>
            </div>
        `;
        
        document.body.appendChild(modal);
        const bootstrapModal = new bootstrap.Modal(modal);
        bootstrapModal.show();
        
        // Remove modal from DOM when hidden
        modal.addEventListener('hidden.bs.modal', () => {
            document.body.removeChild(modal);
        });
        
    } catch (error) {
        showAlert(`Error loading processing error: ${error.message}`, 'danger');
    }
}

/**
 * Clear user processing history
 */
async function clearProcessingHistory() {
    const confirmed = confirm('Are you sure you want to clear all your processing history?\n\nThis action cannot be undone.');
    
    if (!confirmed) return;
    
    try {
        const response = await fetch('/api/user/processing-history/clear', {
            method: 'DELETE',
            headers: getAuthHeaders()
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.detail || data.message || 'Failed to clear processing history');
        }
        
        showAlert(`Successfully cleared ${data.deleted_count} processing records!`, 'success');
        
        // Reload history
        loadProcessingHistory();
        
    } catch (error) {
        showAlert(`Failed to clear processing history: ${error.message}`, 'danger');
    }
}

// Initialize document configuration when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    initDocumentConfig();
    
    // Add event listener for clear history button
    const clearHistoryBtn = document.getElementById('clear-history-btn');
    if (clearHistoryBtn) {
        clearHistoryBtn.addEventListener('click', clearProcessingHistory);
    }
    
    // Add event listener for history tab
    const historyTab = document.getElementById('history-tab');
    if (historyTab) {
        historyTab.addEventListener('click', () => {
            // Load history when tab is clicked
            setTimeout(loadProcessingHistory, 100);
        });
    }
});

// Make functions globally available
window.deleteDocument = deleteDocument;
window.viewProcessingResult = viewProcessingResult;
window.viewProcessingError = viewProcessingError;
window.loadProcessingHistory = loadProcessingHistory;
