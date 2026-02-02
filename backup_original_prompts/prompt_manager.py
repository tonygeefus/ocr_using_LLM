"""
Prompt management service for external prompt configuration.
"""
import json
import os
from typing import Dict, Any, Optional
from pathlib import Path


class PromptManager:
    """Service for managing external AI prompts."""
    
    def __init__(self, prompts_file: str = "config/prompts.json"):
        self.prompts_file = prompts_file
        self._prompts_cache = None
        self._load_prompts()
    
    def _load_prompts(self) -> None:
        """Load prompts from external JSON file."""
        try:
            prompts_path = Path(self.prompts_file)
            if prompts_path.exists():
                with open(prompts_path, 'r', encoding='utf-8') as f:
                    self._prompts_cache = json.load(f)
                print(f"Prompts loaded successfully from {self.prompts_file}")
            else:
                print(f"Warning: Prompts file {self.prompts_file} not found. Using fallback prompts.")
                self._prompts_cache = self._get_fallback_prompts()
        except Exception as e:
            print(f"Error loading prompts from {self.prompts_file}: {e}")
            self._prompts_cache = self._get_fallback_prompts()
    
    def _get_fallback_prompts(self) -> Dict[str, Any]:
        """Fallback prompts in case external file is not available."""
        return {
            "field_extraction": {
                "system_prompt": "You are an advanced document analysis AI. Carefully extract structured fields from the identity document image.",
                "user_prompt": "Carefully analyze this document and extract meaningful fields with recommended JSON keys."
            },
            "data_extraction": {
                "system_prompt_template": "You are an advanced document extraction AI. Your task is to extract the following specific fields from the document: {fields}",
                "user_prompt_template": "Please extract these fields: {fields}"
            }
        }
    
    def get_field_extraction_prompts(self, document_type: str = None) -> Dict[str, str]:
        """Get prompts for field extraction from sample documents."""
        # Check if enhanced field extraction prompts are available
        enhanced_extraction = self._prompts_cache.get("enhanced_field_extraction", {})
        if enhanced_extraction:
            return {
                "system_prompt": enhanced_extraction.get("system_prompt", ""),
                "user_prompt": enhanced_extraction.get("user_prompt", "")
            }
        
        # Fallback to regular field extraction
        field_extraction = self._prompts_cache.get("field_extraction", {})
        
        # Generate document type context
        document_type_context = self._generate_document_type_context(document_type)
        document_type_hint = document_type.replace('_', ' ').title() if document_type else "business"
        
        # Use templates if available, otherwise fallback to static prompts
        system_template = field_extraction.get("system_prompt_template", field_extraction.get("system_prompt", ""))
        user_template = field_extraction.get("user_prompt_template", field_extraction.get("user_prompt", ""))
        
        return {
            "system_prompt": system_template.format(
                document_type_context=document_type_context
            ) if "{document_type_context}" in system_template else system_template,
            "user_prompt": user_template.format(
                document_type_hint=document_type_hint
            ) if "{document_type_hint}" in user_template else user_template
        }
    
    def _generate_document_type_context(self, document_type: str = None) -> str:
        """Generate document type specific context for AI prompts."""
        if not document_type or document_type == "unknown":
            return "This appears to be a general business document. Focus on identifying the document type and extracting all relevant fields."
        
        context_map = {
            "purchase_requisition": """This is a PURCHASE REQUISITION document. Focus on:
- Header fields: PR Number, Requestor, Department, Date, Budget Code
- Line Items: Item descriptions, quantities, unit prices, specifications
- Approval workflow: Manager approval, Finance approval, Procurement approval
- Totals: Subtotal, taxes, total amount
- Expected structure: Header fields + line_items array + approval_workflow object""",
            
            "purchase_order": """This is a PURCHASE ORDER document. Focus on:
- Header fields: PO Number, Vendor details, Order date, Delivery date
- Line Items: Product codes, descriptions, quantities, unit prices
- Terms: Payment terms, delivery terms, warranty information
- Totals: Subtotal, taxes, shipping, total amount
- Expected structure: Header fields + line_items array + terms object""",
            
            "invoice": """This is an INVOICE document. Focus on:
- Header fields: Invoice number, Vendor/Supplier, Invoice date, Due date
- Line Items: Product/Service descriptions, quantities, rates, amounts
- Tax breakdown: Tax rates, tax amounts by category
- Payment details: Payment terms, bank details, total due
- Expected structure: Header fields + line_items array + tax_breakdown object""",
            
            "receipt": """This is a RECEIPT document. Focus on:
- Header fields: Receipt number, Store/Merchant, Date, Time
- Line Items: Item names, quantities, individual prices
- Payment details: Payment method, amount paid, change given
- Totals: Subtotal, tax amount, total amount
- Expected structure: Header fields + line_items array + payment_details object""",
            
            "student_record": """This is a STUDENT RECORD/TRANSCRIPT document. Focus on:
- Header fields: Student name, ID, Institution, Academic period
- Course records: Course codes, names, credits, grades
- Academic summary: GPA, total credits, academic standing
- Institution details: School name, address, registrar information
- Expected structure: Header fields + courses array + academic_summary object""",
            
            "salary_slip": """This is a SALARY SLIP document. Focus on:
- Header fields: Employee name, ID, Department, Pay period
- Earnings: Basic salary, allowances, overtime, bonuses
- Deductions: Tax deductions, insurance, provident fund
- Net pay calculation: Gross pay, total deductions, net pay
- Expected structure: Header fields + earnings array + deductions array + summary object"""
        }
        
        return context_map.get(document_type, f"This is a {document_type.replace('_', ' ').upper()} document. Extract all relevant fields maintaining proper structure and relationships.")
    
    def get_data_extraction_prompts(self, fields: list, field_mapping: Dict[str, str]) -> Dict[str, str]:
        """Get prompts for data extraction from user documents (legacy method)."""
        data_extraction = self._prompts_cache.get("data_extraction", {})
        
        # Format the system prompt with field information
        system_template = data_extraction.get("system_prompt_template", "")
        user_template = data_extraction.get("user_prompt_template", "")
        
        # Create field mapping string for the prompt
        field_mapping_str = '; '.join(f"{hr} → {json_key}" for hr, json_key in field_mapping.items())
        fields_str = ', '.join(fields)
        
        return {
            "system_prompt": system_template.format(
                fields=fields_str,
                field_mapping=field_mapping_str
            ),
            "user_prompt": user_template.format(fields=fields_str)
        }
    
    def get_enhanced_data_extraction_prompts(self, field_structure: str) -> Dict[str, str]:
        """Get prompts for enhanced data extraction with complex structures."""
        data_extraction = self._prompts_cache.get("data_extraction", {})
        
        system_template = data_extraction.get("system_prompt_template", "")
        user_template = data_extraction.get("user_prompt_template", "")
        
        return {
            "system_prompt": system_template.format(field_structure=field_structure),
            "user_prompt": user_template
        }
    
    def get_structure_detection_prompts(self) -> Dict[str, str]:
        """Get prompts for document structure analysis."""
        structure_detection = self._prompts_cache.get("structure_detection", {})
        return {
            "system_prompt": structure_detection.get("system_prompt", ""),
            "user_prompt": structure_detection.get("user_prompt", "")
        }
    
    def format_field_structure_for_prompt(self, fields: list) -> str:
        """Format complex field structure for AI prompt."""
        def format_field(field, indent=0):
            indent_str = "  " * indent
            field_info = f"{indent_str}- {field.get('human_name', 'Unknown')} ({field.get('json_key', 'unknown')})"
            
            # Handle both enhanced and simple field formats
            field_type = field.get('field_type')
            
            if field_type == 'simple':
                field_info += f" [Simple {field.get('data_type', 'string')}]"
            elif field_type == 'array':
                field_info += f" [Array]"
                if field.get('array_fields'):
                    field_info += "\n" + "\n".join(
                        format_field(sub_field, indent + 1) 
                        for sub_field in field.get('array_fields', [])
                    )
            elif field_type == 'nested_object':
                field_info += f" [Nested Object]"
                if field.get('nested_fields'):
                    field_info += "\n" + "\n".join(
                        format_field(sub_field, indent + 1) 
                        for sub_field in field.get('nested_fields', [])
                    )
            elif field_type is None:
                # Handle simple/legacy fields without field_type
                field_info += f" [Simple string]"
            else:
                # Unknown field type
                field_info += f" [Unknown type: {field_type}]"
            
            return field_info
        
        if not fields:
            return "No fields specified"
        
        structure_lines = []
        for field in fields:
            structure_lines.append(format_field(field))
        
        return "\n".join(structure_lines)
    
    def reload_prompts(self) -> bool:
        """Reload prompts from file (useful for runtime updates)."""
        try:
            self._load_prompts()
            return True
        except Exception as e:
            print(f"Error reloading prompts: {e}")
            return False
    
    def get_prompt_info(self) -> Dict[str, Any]:
        """Get metadata about loaded prompts."""
        return {
            "version": self._prompts_cache.get("version", "unknown"),
            "description": self._prompts_cache.get("description", ""),
            "last_updated": self._prompts_cache.get("last_updated", ""),
            "prompts_file": self.prompts_file,
            "loaded_successfully": self._prompts_cache is not None
        }


# Global prompt manager instance
prompt_manager = PromptManager()
