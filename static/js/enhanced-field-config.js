/**
 * Enhanced Field Configuration JavaScript
 * Handles complex field structures with arrays and nested objects
 */

class EnhancedFieldManager {
    constructor() {
        this.fields = [];
        this.selectedField = null;
        this.currentDocumentId = null;
        this.isEnhancedMode = false;
        
        this.initializeEventListeners();
        this.ensureProperInitialState();
    }

    initializeEventListeners() {
        // Field addition buttons
        document.getElementById('add-simple-field')?.addEventListener('click', () => {
            this.addField('simple');
        });
        
        document.getElementById('add-array-field')?.addEventListener('click', () => {
            this.addField('array');
        });
        
        document.getElementById('add-nested-field')?.addEventListener('click', () => {
            this.addField('nested_object');
        });

        // Field details panel
        document.getElementById('save-field-details')?.addEventListener('click', () => {
            this.saveFieldDetails();
        });
        
        document.getElementById('cancel-field-edit')?.addEventListener('click', () => {
            this.cancelFieldEdit();
        });

        // Validation and finalization
        document.getElementById('validate-structure')?.addEventListener('click', () => {
            this.validateFieldStructure();
        });
        
        document.getElementById('finalize-enhanced-configuration')?.addEventListener('click', () => {
            this.finalizeEnhancedConfiguration();
        });

        // Cancel upload functionality
        document.getElementById('cancel-upload-btn')?.addEventListener('click', () => {
            this.cancelUpload();
        });
    }

    toggleConfigurationMode() {
        const simpleConfig = document.getElementById('ai-configuration');
        const enhancedConfig = document.getElementById('enhanced-configuration');
        const configLoader = document.getElementById('config-loader');
        const documentForm = document.getElementById('document-config-form');
        
        // Hide all configuration panels when switching modes
        simpleConfig.style.display = 'none';
        enhancedConfig.style.display = 'none';
        configLoader.style.display = 'none';
        
        // Always show the document form when switching modes
        documentForm.style.display = 'block';
        
        // Reset any ongoing configuration
        this.resetConfiguration();
    }

    async startEnhancedConfiguration() {
        const documentName = document.getElementById('document-name').value;
        const webhookUrl = document.getElementById('webhook-url').value;
        const documentType = document.getElementById('document-type-select').value;
        const documentSample = document.getElementById('document-sample').files[0];

        if (!documentName || !webhookUrl || !documentSample) {
            alert('Please fill in all required fields and upload a sample document.');
            return;
        }

        // Show loading
        document.getElementById('config-loader').style.display = 'block';
        document.getElementById('document-config-form').style.display = 'none';

        try {
            const formData = new FormData();
            formData.append('documentName', documentName);
            formData.append('webhook', webhookUrl);
            if (documentType) {
                formData.append('documentType', documentType);
            }
            formData.append('documentSample', documentSample);

            const response = await fetch('/api/admin/document/enhanced/configure', {
                method: 'POST',
                headers: {
                    'Authorization': `Bearer ${localStorage.getItem('authToken')}`
                },
                body: formData
            });

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const result = await response.json();
            this.currentDocumentId = result.document_id;
            this.fields = result.fields || [];
            
            // Display analysis results
            this.displayDocumentAnalysis(result);
            
            // Render field tree
            this.renderFieldTree();
            
            // Update JSON preview
            this.updateJsonPreview();

            // Hide loading and simple config, show only enhanced configuration
            document.getElementById('config-loader').style.display = 'none';
            document.getElementById('ai-configuration').style.display = 'none';  // Hide simple config
            document.getElementById('enhanced-configuration').style.display = 'block';

        } catch (error) {
            console.error('Enhanced configuration error:', error);
            alert('Failed to process document. Please try again.');
            document.getElementById('config-loader').style.display = 'none';
            document.getElementById('document-config-form').style.display = 'block';
        }
    }

    displayDocumentAnalysis(result) {
        const analysisDiv = document.getElementById('document-analysis');
        const docTypeSpan = document.getElementById('detected-doc-type');
        const complexitySpan = document.getElementById('detected-complexity');
        const confidenceSpan = document.getElementById('confidence-score');
        const suggestionsDiv = document.getElementById('ai-suggestions');
        const suggestionsList = document.getElementById('suggestions-list');

        // Update analysis information
        docTypeSpan.textContent = result.document_type || 'Unknown';
        complexitySpan.textContent = result.detected_structure || 'Simple';
        
        const confidence = Math.round((result.confidence_score || 0) * 100);
        confidenceSpan.textContent = `${confidence}%`;
        confidenceSpan.className = confidence >= 80 ? 'confidence-high' : 
                                   confidence >= 60 ? 'confidence-medium' : 'confidence-low';

        // Display suggestions if available
        if (result.suggestions && result.suggestions.length > 0) {
            suggestionsList.innerHTML = '';
            result.suggestions.forEach(suggestion => {
                const li = document.createElement('li');
                li.textContent = suggestion;
                suggestionsList.appendChild(li);
            });
            suggestionsDiv.style.display = 'block';
        } else {
            suggestionsDiv.style.display = 'none';
        }

        analysisDiv.style.display = 'block';
    }

    renderFieldTree() {
        const fieldTree = document.getElementById('field-tree');
        
        if (this.fields.length === 0) {
            fieldTree.innerHTML = `
                <div class="empty-field-tree">
                    <i class="fas fa-sitemap"></i>
                    <p>No fields configured yet. Use the buttons above to add fields.</p>
                </div>
            `;
            return;
        }

        fieldTree.innerHTML = '';
        this.fields.forEach((field, index) => {
            const fieldElement = this.createFieldElement(field, index);
            fieldTree.appendChild(fieldElement);
        });
    }

    createFieldElement(field, index, parentPath = '') {
        const fieldDiv = document.createElement('div');
        fieldDiv.className = 'field-item';
        fieldDiv.dataset.fieldIndex = index;
        fieldDiv.dataset.parentPath = parentPath;

        const fieldPath = parentPath ? `${parentPath}.${field.json_key}` : field.json_key;

        fieldDiv.innerHTML = `
            <div class="field-item-header">
                <div class="field-type-icon field-type-${field.field_type}">
                    ${this.getFieldTypeIcon(field.field_type)}
                </div>
                <div class="field-name">${field.human_name}</div>
                <div class="field-json-key">${field.json_key}</div>
                <div class="field-actions">
                    <button class="field-action-btn field-action-edit" onclick="enhancedFieldManager.editField('${fieldPath}')">
                        <i class="fas fa-edit"></i>
                    </button>
                    <button class="field-action-btn field-action-delete" onclick="enhancedFieldManager.deleteField('${fieldPath}')">
                        <i class="fas fa-trash"></i>
                    </button>
                </div>
            </div>
        `;

        // Add children for array and nested fields
        if (field.field_type === 'array' && field.array_fields) {
            const childrenDiv = document.createElement('div');
            childrenDiv.className = 'field-children array-children';
            
            field.array_fields.forEach((childField, childIndex) => {
                const childElement = this.createFieldElement(childField, childIndex, `${fieldPath}[array]`);
                childrenDiv.appendChild(childElement);
            });
            
            fieldDiv.appendChild(childrenDiv);
        } else if (field.field_type === 'nested_object' && field.nested_fields) {
            const childrenDiv = document.createElement('div');
            childrenDiv.className = 'field-children nested-children';
            
            field.nested_fields.forEach((childField, childIndex) => {
                const childElement = this.createFieldElement(childField, childIndex, `${fieldPath}.nested`);
                childrenDiv.appendChild(childElement);
            });
            
            fieldDiv.appendChild(childrenDiv);
        }

        // Add click handler for selection
        fieldDiv.addEventListener('click', (e) => {
            e.stopPropagation();
            this.selectField(fieldPath);
        });

        return fieldDiv;
    }

    getFieldTypeIcon(fieldType) {
        switch (fieldType) {
            case 'simple': return 'S';
            case 'array': return 'A';
            case 'nested_object': return 'N';
            default: return '?';
        }
    }

    addField(fieldType, parentPath = null) {
        const newField = {
            human_name: `New ${fieldType} Field`,
            json_key: `new_${fieldType}_field_${Date.now()}`,
            field_type: fieldType,
            data_type: 'string',
            description: '',
            is_required: true
        };

        if (fieldType === 'array') {
            newField.array_fields = [];
        } else if (fieldType === 'nested_object') {
            newField.nested_fields = [];
        }

        if (parentPath) {
            // Add to parent field
            const parentField = this.findFieldByPath(parentPath);
            if (parentField) {
                if (parentField.field_type === 'array') {
                    parentField.array_fields = parentField.array_fields || [];
                    parentField.array_fields.push(newField);
                } else if (parentField.field_type === 'nested_object') {
                    parentField.nested_fields = parentField.nested_fields || [];
                    parentField.nested_fields.push(newField);
                }
            }
        } else {
            // Add to root level
            this.fields.push(newField);
        }

        this.renderFieldTree();
        this.updateJsonPreview();
    }

    editField(fieldPath) {
        const field = this.findFieldByPath(fieldPath);
        if (!field) return;

        this.selectedField = { field, path: fieldPath };
        
        // Populate field details panel
        document.getElementById('field-human-name').value = field.human_name;
        document.getElementById('field-json-key').value = field.json_key;
        document.getElementById('field-type').value = field.field_type;
        document.getElementById('field-data-type').value = field.data_type;
        document.getElementById('field-description').value = field.description || '';
        document.getElementById('field-required').checked = field.is_required;

        // Show field details panel
        document.getElementById('field-details-panel').style.display = 'block';
        
        // Highlight selected field
        this.selectField(fieldPath);
    }

    selectField(fieldPath) {
        // Remove previous selection
        document.querySelectorAll('.field-item.selected').forEach(item => {
            item.classList.remove('selected');
        });

        // Add selection to current field
        const fieldElement = document.querySelector(`[data-field-path="${fieldPath}"]`);
        if (fieldElement) {
            fieldElement.classList.add('selected');
        }
    }

    saveFieldDetails() {
        if (!this.selectedField) return;

        const field = this.selectedField.field;
        
        // Update field properties
        field.human_name = document.getElementById('field-human-name').value;
        field.json_key = document.getElementById('field-json-key').value;
        field.field_type = document.getElementById('field-type').value;
        field.data_type = document.getElementById('field-data-type').value;
        field.description = document.getElementById('field-description').value;
        field.is_required = document.getElementById('field-required').checked;

        // Handle field type changes
        if (field.field_type === 'array' && !field.array_fields) {
            field.array_fields = [];
        } else if (field.field_type === 'nested_object' && !field.nested_fields) {
            field.nested_fields = [];
        } else if (field.field_type === 'simple') {
            delete field.array_fields;
            delete field.nested_fields;
        }

        this.selectedField = null;
        document.getElementById('field-details-panel').style.display = 'none';
        
        this.renderFieldTree();
        this.updateJsonPreview();
    }

    cancelFieldEdit() {
        this.selectedField = null;
        document.getElementById('field-details-panel').style.display = 'none';
        
        // Remove selection highlight
        document.querySelectorAll('.field-item.selected').forEach(item => {
            item.classList.remove('selected');
        });
    }

    deleteField(fieldPath) {
        if (!confirm('Are you sure you want to delete this field?')) return;

        const pathParts = fieldPath.split('.');
        
        if (pathParts.length === 1) {
            // Root level field
            const index = this.fields.findIndex(f => f.json_key === pathParts[0]);
            if (index !== -1) {
                this.fields.splice(index, 1);
            }
        } else {
            // Nested field - implement recursive deletion
            this.deleteNestedField(this.fields, pathParts, 0);
        }

        this.renderFieldTree();
        this.updateJsonPreview();
    }

    deleteNestedField(fields, pathParts, currentIndex) {
        // Implementation for nested field deletion
        // This would require more complex path parsing
        console.log('Nested field deletion not fully implemented yet');
    }

    findFieldByPath(fieldPath) {
        const pathParts = fieldPath.split('.');
        let currentFields = this.fields;
        let currentField = null;

        for (let i = 0; i < pathParts.length; i++) {
            const part = pathParts[i];
            
            if (part.includes('[array]')) {
                const fieldKey = part.replace('[array]', '');
                currentField = currentFields.find(f => f.json_key === fieldKey);
                if (currentField && currentField.array_fields) {
                    currentFields = currentField.array_fields;
                }
            } else if (part === 'nested') {
                if (currentField && currentField.nested_fields) {
                    currentFields = currentField.nested_fields;
                }
            } else {
                currentField = currentFields.find(f => f.json_key === part);
                if (!currentField) break;
            }
        }

        return currentField;
    }

    updateJsonPreview() {
        const jsonPreview = document.getElementById('json-preview');
        if (!jsonPreview) return;

        try {
            const sampleStructure = this.generateSampleStructure(this.fields);
            jsonPreview.textContent = JSON.stringify(sampleStructure, null, 2);
        } catch (error) {
            jsonPreview.textContent = '{}';
        }
    }

    generateSampleStructure(fields) {
        const structure = {};
        
        fields.forEach(field => {
            if (field.field_type === 'simple') {
                structure[field.json_key] = this.getSampleValue(field.data_type, field.human_name);
            } else if (field.field_type === 'array') {
                if (field.array_fields && field.array_fields.length > 0) {
                    const arrayItem = this.generateSampleStructure(field.array_fields);
                    structure[field.json_key] = [arrayItem, arrayItem];
                } else {
                    structure[field.json_key] = [];
                }
            } else if (field.field_type === 'nested_object') {
                if (field.nested_fields && field.nested_fields.length > 0) {
                    structure[field.json_key] = this.generateSampleStructure(field.nested_fields);
                } else {
                    structure[field.json_key] = {};
                }
            }
        });

        return structure;
    }

    getSampleValue(dataType, fieldName) {
        const name = fieldName.toLowerCase();
        
        switch (dataType) {
            case 'string':
                if (name.includes('name')) return 'John Doe';
                if (name.includes('description')) return 'Sample description';
                if (name.includes('address')) return '123 Main St, City, State';
                if (name.includes('email')) return 'user@example.com';
                return 'Sample text';
            case 'number':
                if (name.includes('quantity')) return 2;
                if (name.includes('price') || name.includes('amount')) return 1250.00;
                return 100;
            case 'currency':
                return '$1,250.00';
            case 'date':
                return '2025-01-10';
            case 'boolean':
                return true;
            default:
                return 'sample_value';
        }
    }

    async validateFieldStructure() {
        if (!this.currentDocumentId) {
            alert('No document configuration to validate.');
            return;
        }

        try {
            const response = await fetch(`/api/admin/document/${this.currentDocumentId}/validate-structure`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${localStorage.getItem('authToken')}`
                },
                body: JSON.stringify(this.fields)
            });

            const result = await response.json();
            
            if (result.valid) {
                alert('✅ Field structure is valid!');
                this.updateJsonPreview();
            } else {
                alert(`❌ Validation failed:\n${result.issues.join('\n')}`);
            }
        } catch (error) {
            console.error('Validation error:', error);
            alert('Failed to validate field structure.');
        }
    }

    async finalizeEnhancedConfiguration() {
        if (!this.currentDocumentId) {
            alert('No document configuration to finalize.');
            return;
        }

        if (this.fields.length === 0) {
            alert('Please configure at least one field before finalizing.');
            return;
        }

        try {
            const response = await fetch(`/api/admin/document/enhanced/configuration/${this.currentDocumentId}/finalize`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${localStorage.getItem('authToken')}`
                },
                body: JSON.stringify({ fields: this.fields })
            });

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const result = await response.json();
            alert('✅ Enhanced document configuration finalized successfully!');
            
            // Reset form
            this.resetConfiguration();
            
            // Refresh documents list
            if (typeof loadDocuments === 'function') {
                loadDocuments();
            }

        } catch (error) {
            console.error('Finalization error:', error);
            alert('Failed to finalize configuration. Please try again.');
        }
    }

    cancelUpload() {
        // Hide loading screen
        document.getElementById('config-loader').style.display = 'none';
        
        // Show document form again
        document.getElementById('document-config-form').style.display = 'block';
        
        // Reset any partial configuration
        this.resetConfiguration();
    }

    resetConfiguration() {
        this.fields = [];
        this.selectedField = null;
        this.currentDocumentId = null;
        
        // Reset form
        document.getElementById('document-name').value = '';
        document.getElementById('webhook-url').value = '';
        document.getElementById('document-type-select').value = '';
        document.getElementById('document-sample').value = '';
        
        // Hide configuration panels
        document.getElementById('enhanced-configuration').style.display = 'none';
        document.getElementById('document-analysis').style.display = 'none';
        document.getElementById('field-details-panel').style.display = 'none';
        
        // Show initial form
        document.getElementById('document-config-form').style.display = 'block';
        
        // Clear field tree and JSON preview
        document.getElementById('field-tree').innerHTML = '';
        document.getElementById('json-preview').textContent = '{}';
    }

    ensureProperInitialState() {
        // Ensure enhanced configuration is hidden on initial load
        setTimeout(() => {
            const enhancedConfig = document.getElementById('enhanced-configuration');
            const documentAnalysis = document.getElementById('document-analysis');
            const fieldDetailsPanel = document.getElementById('field-details-panel');
            const configLoader = document.getElementById('config-loader');
            const documentForm = document.getElementById('document-config-form');
            
            if (enhancedConfig) enhancedConfig.style.display = 'none';
            if (documentAnalysis) documentAnalysis.style.display = 'none';
            if (fieldDetailsPanel) fieldDetailsPanel.style.display = 'none';
            if (configLoader) configLoader.style.display = 'none';
            if (documentForm) documentForm.style.display = 'block';
        }, 100);
    }
}

// Initialize enhanced field manager
const enhancedFieldManager = new EnhancedFieldManager();

// Global function to initialize enhanced field configuration from document-config.js
window.initializeEnhancedFieldConfig = function(data) {
    enhancedFieldManager.currentDocumentId = data.document_id;
    enhancedFieldManager.fields = data.fields || [];
    
    // Display analysis results
    enhancedFieldManager.displayDocumentAnalysis(data);
    
    // Render field tree
    enhancedFieldManager.renderFieldTree();
    
    // Update JSON preview
    enhancedFieldManager.updateJsonPreview();
};
