# 🎨 Prompt Engineering Guide

> **Advanced Prompt Design for Optimal AI Performance**

## 📋 Overview

This document details the prompt engineering strategies, techniques, and best practices used in the OCR Document Processing System to achieve optimal AI performance for document field extraction.

---

## 🎯 Prompt Engineering Strategy

### **Context-Aware Prompt Architecture**

The system uses a sophisticated prompt engineering approach with multiple layers:

```
┌─────────────────────────────────────────────────────────────────┐
│                    Prompt Architecture                          │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐ │
│  │  System Prompt  │  │  User Prompt    │  │  Function       │ │
│  │                 │  │                 │  │  Schema         │ │
│  │ • Role Definition│  │ • Task Context  │  │ • Output Format │ │
│  │ • Guidelines    │  │ • Document Type │  │ • Validation    │ │
│  │ • Examples      │  │ • Instructions  │  │ • Structure     │ │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                    GPT-4 Vision API                            │
│                                                                 │
│  • Image Analysis                                              │
│  • Text Recognition                                            │
│  • Structure Detection                                         │
│  • Field Extraction                                            │
│  • Function Calling                                            │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📝 Prompt Templates

### **System Prompt Templates**

#### **Enhanced Field Extraction System Prompt**

```json
{
  "enhanced_field_extraction": {
    "system_prompt": "You are an expert document analysis AI specialized in identifying complex document structures. CRITICAL: You MUST use the extract_enhanced_document_fields function.\n\nFor Purchase Requisitions, you MUST identify:\n1. Header fields as 'simple' type: PR ID, Date, Department, Requestor, Vendor, Justification\n2. Line items table as 'array' type with sub-fields: item_number, description, quantity, unit, price, value\n3. Summary fields as 'simple' type: Subtotal, Tax, Total\n4. Approval sections as 'array' type: approver_name, approval_date\n\nFIELD TYPE RULES:\n- 'simple': Single values (text, numbers, dates)\n- 'array': Tables, lists, repeating sections with multiple rows\n- 'nested_object': Complex grouped data within other structures\n\nDATA TYPE RULES:\n- 'string': Text values\n- 'number': Numeric values without currency\n- 'currency': Money amounts\n- 'date': Date values\n- 'boolean': True/false values\n\nIMPORTANT: Tables with multiple rows MUST be identified as 'array' type with array_fields defining the columns.",
    "user_prompt": "Analyze this document and extract ALL fields with proper structure classification. Identify tables as arrays with their column fields. Use extract_enhanced_document_fields function ONLY."
  }
}
```

#### **Data Extraction System Prompt**

```json
{
  "data_extraction": {
    "system_prompt_template": "You are an advanced document extraction AI specializing in structured business documents. Your task is to extract data according to the specified field configuration.\n\nFIELD CONFIGURATION:\n{field_structure}\n\n**EXTRACTION GUIDELINES:**\n1. Extract data exactly as it appears on the document\n2. For simple fields: Extract single values\n3. For array fields: Extract all items in tables/lists as array elements\n4. For nested fields: Extract hierarchical data maintaining relationships\n5. Preserve data types (numbers as numbers, dates as dates)\n6. If a field is not found, return 'N/A' for simple fields, empty array [] for array fields\n7. Maintain consistent structure across all array items\n\n**DATA VALIDATION:**\n- Ensure array items have consistent field structure\n- Validate nested object completeness\n- Preserve numerical values and formatting\n- Handle missing or partial data gracefully\n\n**Important:** Always use the function provided to return the extracted data in the exact structure specified.",
    "user_prompt_template": "Extract data from this document according to the specified field configuration. Maintain the exact structure and data types as defined."
  }
}
```

### **Document Type-Specific Prompts**

#### **Purchase Requisition Prompts**

```python
def get_purchase_requisition_prompts():
    """Get specialized prompts for purchase requisitions."""
    return {
        "system_prompt": """
You are an expert at analyzing Purchase Requisition documents. 

CRITICAL REQUIREMENTS:
1. ALWAYS identify the line items table as an 'array' field type
2. Each line item must include: item_number, description, quantity, unit, price, value
3. Header information (PR ID, Date, Department, etc.) are 'simple' fields
4. Approval section should be 'array' type with approver details

FIELD IDENTIFICATION RULES:
- PR/Requisition Number → 'pr_id' (simple, string)
- Date → 'date' (simple, date)
- Department → 'department' (simple, string)
- Requestor → 'requestor' (simple, string)
- Vendor → 'vendor' (simple, string)
- Line Items Table → 'line_items' (array with sub-fields)
- Subtotal/Tax/Total → simple currency fields
- Approvers → 'approvers' (array with approver_name, approval_date)

EXAMPLE STRUCTURE:
{
  "pr_id": "simple field",
  "line_items": "array field with columns as sub-fields",
  "total": "simple currency field"
}
        """,
        "user_prompt": "Analyze this Purchase Requisition document. Focus on identifying the line items table structure and all header/summary fields."
    }
```

#### **Invoice Prompts**

```python
def get_invoice_prompts():
    """Get specialized prompts for invoices."""
    return {
        "system_prompt": """
You are an expert at analyzing Invoice documents.

CRITICAL REQUIREMENTS:
1. Invoice header information (Invoice #, Date, Vendor, etc.)
2. Bill-to and Ship-to addresses as nested objects
3. Line items as array with product details
4. Tax breakdown and totals

FIELD IDENTIFICATION RULES:
- Invoice Number → 'invoice_number' (simple, string)
- Invoice Date → 'invoice_date' (simple, date)
- Due Date → 'due_date' (simple, date)
- Vendor Information → 'vendor' (nested_object)
- Bill To → 'bill_to' (nested_object with address fields)
- Line Items → 'line_items' (array)
- Tax Details → 'tax_details' (array or nested_object)
- Total Amount → 'total_amount' (simple, currency)
        """,
        "user_prompt": "Analyze this Invoice document. Identify all billing information, line items, and payment details."
    }
```

---

## 🔧 Prompt Optimization Techniques

### **1. Specificity and Clarity**

```python
# ❌ Vague prompt
"Extract fields from this document"

# ✅ Specific prompt
"Extract ALL fields from this Purchase Requisition document, identifying:
1. Header fields (PR ID, Date, Department) as 'simple' type
2. Line items table as 'array' type with columns: item_number, description, quantity, price
3. Summary fields (Subtotal, Tax, Total) as 'simple' currency type"
```

### **2. Function Calling Enforcement**

```python
# ✅ Explicit function requirement
enhanced_system_prompt = f"""
{base_prompt}

CRITICAL: You MUST use the extract_enhanced_document_fields function to analyze this document.
DO NOT use extract_document_fields - that is for simple documents only.

IMPORTANT: Use extract_enhanced_document_fields function ONLY!
"""
```

### **3. Example-Driven Learning**

```python
def add_examples_to_prompt(base_prompt: str, document_type: str) -> str:
    """Add relevant examples to improve AI understanding."""
    
    examples = {
        "purchase_requisition": """
EXAMPLE for line items:
- Field name: "Line Items"
- Field type: "array" 
- Array fields: [
    {"human_name": "Item Number", "json_key": "item_number", "field_type": "simple", "data_type": "number"},
    {"human_name": "Description", "json_key": "description", "field_type": "simple", "data_type": "string"},
    {"human_name": "Quantity", "json_key": "quantity", "field_type": "simple", "data_type": "number"},
    {"human_name": "Unit Price", "json_key": "price", "field_type": "simple", "data_type": "currency"}
]
        """,
        "invoice": """
EXAMPLE for vendor information:
- Field name: "Vendor Information"
- Field type: "nested_object"
- Nested fields: [
    {"human_name": "Vendor Name", "json_key": "vendor_name", "field_type": "simple", "data_type": "string"},
    {"human_name": "Vendor Address", "json_key": "vendor_address", "field_type": "simple", "data_type": "string"},
    {"human_name": "Vendor Phone", "json_key": "vendor_phone", "field_type": "simple", "data_type": "string"}
]
        """
    }
    
    if document_type in examples:
        return f"{base_prompt}\n\n{examples[document_type]}"
    
    return base_prompt
```

### **4. Progressive Refinement**

```python
class PromptRefiner:
    """Refine prompts based on AI response quality."""
    
    def __init__(self):
        self.refinement_history = {}
    
    def refine_prompt_based_on_errors(self, original_prompt: str, error_patterns: List[str]) -> str:
        """Refine prompt to address common errors."""
        
        refinements = {
            "missing_array_fields": "\nREMINDER: Array fields MUST have array_fields defined with column structures.",
            "incorrect_field_types": "\nIMPORTANT: Tables with multiple rows are 'array' type, single values are 'simple' type.",
            "missing_required_function": "\nCRITICAL: You MUST use the specified function. Do not provide responses without function calling."
        }
        
        refined_prompt = original_prompt
        
        for error_pattern in error_patterns:
            if error_pattern in refinements:
                refined_prompt += refinements[error_pattern]
        
        return refined_prompt
```

---

## 📊 Prompt Performance Metrics

### **Quality Measurement**

```python
class PromptQualityAnalyzer:
    """Analyze prompt effectiveness and AI response quality."""
    
    def analyze_response_quality(self, ai_response: Dict[str, Any], expected_structure: Dict[str, Any]) -> Dict[str, float]:
        """Analyze the quality of AI response against expected structure."""
        
        metrics = {
            "field_completeness": 0.0,
            "structure_accuracy": 0.0,
            "data_type_accuracy": 0.0,
            "function_usage": 0.0
        }
        
        # Check if AI used function calling
        if ai_response.get("function_call") or ai_response.get("tool_calls"):
            metrics["function_usage"] = 1.0
        
        # Analyze extracted fields
        extracted_fields = ai_response.get("extracted_fields", [])
        expected_fields = expected_structure.get("expected_fields", [])
        
        if extracted_fields and expected_fields:
            # Field completeness
            found_fields = {field.get("json_key") for field in extracted_fields}
            expected_keys = {field.get("json_key") for field in expected_fields}
            metrics["field_completeness"] = len(found_fields & expected_keys) / len(expected_keys)
            
            # Structure accuracy
            correct_structures = 0
            for expected_field in expected_fields:
                for extracted_field in extracted_fields:
                    if (extracted_field.get("json_key") == expected_field.get("json_key") and
                        extracted_field.get("field_type") == expected_field.get("field_type")):
                        correct_structures += 1
                        break
            
            metrics["structure_accuracy"] = correct_structures / len(expected_fields)
        
        return metrics
    
    def suggest_prompt_improvements(self, metrics: Dict[str, float]) -> List[str]:
        """Suggest improvements based on quality metrics."""
        suggestions = []
        
        if metrics["function_usage"] < 1.0:
            suggestions.append("Add stronger function calling enforcement")
        
        if metrics["field_completeness"] < 0.8:
            suggestions.append("Add more specific field identification examples")
        
        if metrics["structure_accuracy"] < 0.8:
            suggestions.append("Clarify field type definitions and provide more examples")
        
        return suggestions
```

---

## 🎯 Advanced Prompt Techniques

### **1. Chain-of-Thought Prompting**

```python
def create_chain_of_thought_prompt(document_type: str) -> str:
    """Create prompt that encourages step-by-step reasoning."""
    
    return f"""
Analyze this {document_type} document step by step:

STEP 1: Document Overview
- What type of document is this?
- What is the overall structure?
- Are there tables or lists present?

STEP 2: Header Analysis
- Identify all header/top-level fields
- Determine their data types
- Mark as 'simple' field type

STEP 3: Table/List Analysis
- Locate any tables or repeating sections
- Identify column headers
- Mark as 'array' field type with array_fields

STEP 4: Summary/Footer Analysis
- Find totals, signatures, or summary information
- Determine data types
- Mark as 'simple' field type

STEP 5: Structure Classification
- Classify overall document complexity
- Ensure all fields have proper types
- Validate array fields have sub-fields defined

Now extract all fields using the extract_enhanced_document_fields function.
    """
```

### **2. Few-Shot Learning**

```python
def create_few_shot_prompt(document_type: str) -> str:
    """Create prompt with multiple examples for better learning."""
    
    examples = {
        "purchase_requisition": [
            {
                "description": "Simple header field example",
                "field": {
                    "human_name": "PR Number",
                    "json_key": "pr_number",
                    "field_type": "simple",
                    "data_type": "string"
                }
            },
            {
                "description": "Array field with line items",
                "field": {
                    "human_name": "Line Items",
                    "json_key": "line_items",
                    "field_type": "array",
                    "data_type": "string",
                    "array_fields": [
                        {"human_name": "Item Description", "json_key": "description", "field_type": "simple", "data_type": "string"},
                        {"human_name": "Quantity", "json_key": "quantity", "field_type": "simple", "data_type": "number"},
                        {"human_name": "Unit Price", "json_key": "unit_price", "field_type": "simple", "data_type": "currency"}
                    ]
                }
            }
        ]
    }
    
    prompt = f"Here are examples of how to structure fields for {document_type} documents:\n\n"
    
    for example in examples.get(document_type, []):
        prompt += f"Example: {example['description']}\n"
        prompt += f"Structure: {json.dumps(example['field'], indent=2)}\n\n"
    
    prompt += "Now analyze the provided document using these patterns."
    
    return prompt
```

### **3. Error-Corrective Prompting**

```python
def create_error_corrective_prompt(common_errors: List[str]) -> str:
    """Create prompt that addresses common AI errors."""
    
    error_corrections = {
        "missing_array_fields": """
COMMON ERROR TO AVOID: Marking a field as 'array' type without defining array_fields.
CORRECT APPROACH: Always include array_fields with the column structure when field_type is 'array'.
        """,
        "wrong_data_types": """
COMMON ERROR TO AVOID: Using field_type values (like 'array', 'simple') as data_type.
CORRECT APPROACH: data_type should be 'string', 'number', 'currency', 'date', or 'boolean' only.
        """,
        "inconsistent_json_keys": """
COMMON ERROR TO AVOID: Using spaces or special characters in json_key.
CORRECT APPROACH: json_key should be lowercase with underscores (e.g., 'line_items', 'pr_number').
        """
    }
    
    prompt = "IMPORTANT ERROR PREVENTION:\n\n"
    
    for error in common_errors:
        if error in error_corrections:
            prompt += error_corrections[error] + "\n"
    
    return prompt
```

---

## 🔍 Prompt Testing & Validation

### **A/B Testing Framework**

```python
class PromptTester:
    """Test different prompt variations for effectiveness."""
    
    def __init__(self):
        self.test_results = {}
    
    def run_ab_test(self, prompt_a: str, prompt_b: str, test_documents: List[str], iterations: int = 5) -> Dict[str, Any]:
        """Run A/B test between two prompt variations."""
        
        results_a = []
        results_b = []
        
        for document in test_documents:
            for _ in range(iterations):
                # Test prompt A
                result_a = self.test_prompt(prompt_a, document)
                results_a.append(result_a)
                
                # Test prompt B
                result_b = self.test_prompt(prompt_b, document)
                results_b.append(result_b)
        
        return {
            "prompt_a": {
                "avg_quality": sum(r["quality_score"] for r in results_a) / len(results_a),
                "consistency": self.calculate_consistency(results_a),
                "error_rate": sum(1 for r in results_a if r["has_errors"]) / len(results_a)
            },
            "prompt_b": {
                "avg_quality": sum(r["quality_score"] for r in results_b) / len(results_b),
                "consistency": self.calculate_consistency(results_b),
                "error_rate": sum(1 for r in results_b if r["has_errors"]) / len(results_b)
            }
        }
    
    def test_prompt(self, prompt: str, document: str) -> Dict[str, Any]:
        """Test a single prompt against a document."""
        # Implementation would call AI API and analyze results
        pass
    
    def calculate_consistency(self, results: List[Dict[str, Any]]) -> float:
        """Calculate consistency score across multiple runs."""
        # Implementation would measure variance in results
        pass
```

---

## 📈 Continuous Improvement

### **Prompt Evolution Strategy**

```python
class PromptEvolutionManager:
    """Manage continuous improvement of prompts based on performance data."""
    
    def __init__(self):
        self.performance_history = {}
        self.prompt_versions = {}
    
    def evolve_prompt(self, current_prompt: str, performance_data: Dict[str, Any]) -> str:
        """Evolve prompt based on performance feedback."""
        
        improvements = []
        
        # Analyze performance issues
        if performance_data.get("field_completeness", 0) < 0.8:
            improvements.append("Add more specific field identification guidance")
        
        if performance_data.get("structure_accuracy", 0) < 0.8:
            improvements.append("Clarify field type definitions")
        
        if performance_data.get("function_usage", 0) < 1.0:
            improvements.append("Strengthen function calling requirements")
        
        # Apply improvements
        evolved_prompt = self.apply_improvements(current_prompt, improvements)
        
        return evolved_prompt
    
    def apply_improvements(self, prompt: str, improvements: List[str]) -> str:
        """Apply specific improvements to a prompt."""
        
        improvement_templates = {
            "Add more specific field identification guidance": """
FIELD IDENTIFICATION GUIDE:
- Look for document headers (titles, numbers, dates)
- Identify tables with rows and columns
- Find summary sections (totals, signatures)
- Classify each as simple, array, or nested_object
            """,
            "Clarify field type definitions": """
FIELD TYPE DEFINITIONS:
- simple: Single values (text, numbers, dates, amounts)
- array: Tables, lists, repeating sections with multiple rows
- nested_object: Grouped related fields within a section
            """,
            "Strengthen function calling requirements": """
MANDATORY: You MUST use the extract_enhanced_document_fields function.
Do not provide any response without using this function.
            """
        }
        
        enhanced_prompt = prompt
        
        for improvement in improvements:
            if improvement in improvement_templates:
                enhanced_prompt += f"\n\n{improvement_templates[improvement]}"
        
        return enhanced_prompt
```

---

## 📚 Best Practices Summary

### **✅ Do's**

1. **Be Specific**: Use precise, detailed instructions
2. **Provide Examples**: Include relevant examples for complex structures
3. **Enforce Function Calling**: Explicitly require function usage
4. **Use Progressive Refinement**: Improve prompts based on results
5. **Test Variations**: A/B test different prompt approaches
6. **Document Type Specialization**: Customize prompts for specific document types

### **❌ Don'ts**

1. **Avoid Ambiguity**: Don't use vague or unclear instructions
2. **Don't Overwhelm**: Keep prompts focused and manageable
3. **Avoid Assumptions**: Don't assume AI understands implicit requirements
4. **Don't Ignore Errors**: Address common error patterns proactively
5. **Avoid Static Prompts**: Continuously improve based on performance

---

## 🔗 Related Documentation

- [AI Processing Pipeline](field-extraction.md)
- [SAP BTP Integration](../integrations/sap-btp-integration.md)
- [Function Calling Patterns](function-calling.md)
- [Technical Design](../technical-design.md)

---

**Document Maintained By**: OCR Document Processing Team  
**Last Updated**: December 2025  
**Next Review**: March 2026
