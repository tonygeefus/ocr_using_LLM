"""
Universal bias-free prompt management service with semantic field recognition.
"""
import json
import os
from typing import Dict, Any, Optional, List
from pathlib import Path
from dataclasses import dataclass
from enum import Enum


class BiasLevel(Enum):
    """Bias detection levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass
class BiasAnalysis:
    """Bias analysis result."""
    level: BiasLevel
    indicators: List[str]
    recommendations: List[str]
    confidence: float


class UniversalPromptManager:
    """Universal bias-free prompt management service."""
    
    def __init__(self, prompts_file: str = "config/prompts_v3_universal.json"):
        self.prompts_file = prompts_file
        self.fallback_file = "config/prompts.json"
        self._prompts_cache = None
        self._semantic_mappings = self._initialize_semantic_mappings()
        self._load_prompts()
    
    def _initialize_semantic_mappings(self) -> Dict[str, List[str]]:
        """Initialize semantic field mappings for universal recognition."""
        return {
            "document_identifier": [
                "id", "number", "reference", "code", "ref", "no", "num", 
                "identifier", "doc_id", "document_number", "pr_number", 
                "invoice_number", "po_number", "receipt_number", "ticket_number"
            ],
            "requester_information": [
                "requester", "requested_by", "user", "employee", "person", 
                "name", "requestor", "applicant", "submitter", "creator",
                "prepared_by", "issued_by", "contact", "responsible_person"
            ],
            "organization_info": [
                "company", "organization", "department", "division", "unit",
                "team", "group", "office", "branch", "location", "site",
                "vendor", "supplier", "client", "customer"
            ],
            "temporal_data": [
                "date", "time", "created", "issued", "due", "expiry", "valid",
                "timestamp", "datetime", "created_date", "issue_date",
                "due_date", "effective_date", "start_date", "end_date"
            ],
            "monetary_amounts": [
                "amount", "price", "cost", "value", "total", "subtotal",
                "tax", "fee", "charge", "rate", "sum", "balance",
                "payment", "invoice_amount", "net_amount", "gross_amount"
            ],
            "line_items": [
                "items", "products", "services", "details", "entries",
                "records", "list", "table", "rows", "data", "contents",
                "specifications", "requirements", "materials", "resources"
            ],
            "approval_workflow": [
                "approval", "approver", "authorized", "signed", "reviewed",
                "status", "workflow", "process", "stage", "step",
                "manager_approval", "finance_approval", "supervisor"
            ],
            "contact_information": [
                "contact", "phone", "email", "address", "location",
                "telephone", "mobile", "fax", "website", "url",
                "street", "city", "state", "country", "postal_code"
            ],
            "quantities_measures": [
                "quantity", "qty", "amount", "count", "number", "units",
                "volume", "weight", "size", "dimension", "measure",
                "length", "width", "height", "capacity", "duration"
            ]
        }
    
    def _load_prompts(self) -> None:
        """Load universal prompts with fallback to legacy prompts."""
        try:
            prompts_path = Path(self.prompts_file)
            if prompts_path.exists():
                with open(prompts_path, 'r', encoding='utf-8') as f:
                    self._prompts_cache = json.load(f)
                print(f"Universal prompts loaded successfully from {self.prompts_file}")
            else:
                print(f"Universal prompts file not found. Attempting fallback to {self.fallback_file}")
                self._load_fallback_prompts()
        except Exception as e:
            print(f"Error loading universal prompts: {e}")
            self._load_fallback_prompts()
    
    def _load_fallback_prompts(self) -> None:
        """Load fallback prompts from legacy file."""
        try:
            fallback_path = Path(self.fallback_file)
            if fallback_path.exists():
                with open(fallback_path, 'r', encoding='utf-8') as f:
                    legacy_prompts = json.load(f)
                # Convert legacy prompts to universal format
                self._prompts_cache = self._convert_legacy_prompts(legacy_prompts)
                print(f"Fallback prompts loaded and converted from {self.fallback_file}")
            else:
                self._prompts_cache = self._get_emergency_prompts()
                print("Using emergency fallback prompts")
        except Exception as e:
            print(f"Error loading fallback prompts: {e}")
            self._prompts_cache = self._get_emergency_prompts()
    
    def _convert_legacy_prompts(self, legacy_prompts: Dict[str, Any]) -> Dict[str, Any]:
        """Convert legacy prompts to universal format."""
        return {
            "universal_field_extraction": {
                "system_prompt_template": legacy_prompts.get("field_extraction", {}).get(
                    "system_prompt_template", 
                    "You are an advanced document analysis AI. Analyze documents using semantic understanding."
                ),
                "user_prompt_template": "Analyze this document using universal pattern recognition."
            },
            "universal_data_extraction": {
                "system_prompt_template": legacy_prompts.get("data_extraction", {}).get(
                    "system_prompt_template", 
                    "Extract data using semantic field matching. Field structure: {field_structure}"
                ),
                "user_prompt_template": "Extract data using semantic understanding."
            },
            "version": "3.0-converted",
            "description": "Converted from legacy prompts with universal enhancements"
        }
    
    def _get_emergency_prompts(self) -> Dict[str, Any]:
        """Emergency fallback prompts."""
        return {
            "universal_field_extraction": {
                "system_prompt_template": "You are an advanced document analysis AI. Analyze documents using semantic understanding without bias toward specific formats.",
                "user_prompt_template": "Analyze this document and identify all fields based on their business meaning."
            },
            "universal_data_extraction": {
                "system_prompt_template": "Extract data from documents using semantic field matching. Adapt to various formats and naming conventions.",
                "user_prompt_template": "Extract data using semantic understanding of field meanings."
            },
            "version": "3.0-emergency"
        }
    
    def get_universal_field_extraction_prompts(self, document_context: Optional[Dict[str, Any]] = None) -> Dict[str, str]:
        """Get universal field extraction prompts with dynamic context."""
        extraction_config = self._prompts_cache.get("universal_field_extraction", {})
        
        # Generate dynamic context instead of hardcoded document type context
        dynamic_context = self._generate_dynamic_context(document_context)
        
        system_template = extraction_config.get("system_prompt_template", "")
        user_template = extraction_config.get("user_prompt_template", "")
        
        # Enhanced system prompt with dynamic context
        enhanced_system_prompt = f"{system_template}\n\nDYNAMIC CONTEXT:\n{dynamic_context}"
        
        return {
            "system_prompt": enhanced_system_prompt,
            "user_prompt": user_template
        }
    
    def get_enhanced_universal_extraction_prompts(self) -> Dict[str, str]:
        """Get enhanced universal extraction prompts."""
        enhanced_config = self._prompts_cache.get("enhanced_universal_extraction", {})
        
        return {
            "system_prompt": enhanced_config.get("system_prompt", ""),
            "user_prompt": enhanced_config.get("user_prompt", "")
        }
    
    def get_universal_data_extraction_prompts(self, field_structure: str) -> Dict[str, str]:
        """Get universal data extraction prompts with semantic field structure."""
        extraction_config = self._prompts_cache.get("universal_data_extraction", {})
        
        system_template = extraction_config.get("system_prompt_template", "")
        user_template = extraction_config.get("user_prompt_template", "")
        
        # Enhance field structure with semantic mappings
        enhanced_field_structure = self._enhance_field_structure_with_semantics(field_structure)
        
        return {
            "system_prompt": system_template.format(field_structure=enhanced_field_structure),
            "user_prompt": user_template
        }
    
    def get_universal_structure_detection_prompts(self) -> Dict[str, str]:
        """Get universal structure detection prompts."""
        structure_config = self._prompts_cache.get("universal_structure_detection", {})
        
        return {
            "system_prompt": structure_config.get("system_prompt", ""),
            "user_prompt": structure_config.get("user_prompt", "")
        }
    
    def _generate_dynamic_context(self, document_context: Optional[Dict[str, Any]] = None) -> str:
        """Generate dynamic context based on document analysis rather than hardcoded types."""
        if not document_context:
            return """UNIVERSAL ANALYSIS MODE: Analyze this document without assumptions about specific formats or terminologies. 
Focus on identifying semantic patterns and business functions rather than exact field names or visual layouts."""
        
        context_parts = []
        
        # Add confidence-based guidance
        confidence = document_context.get("confidence", 0.5)
        if confidence < 0.7:
            context_parts.append("LOW CONFIDENCE MODE: Use broad semantic analysis and multiple extraction approaches.")
        elif confidence > 0.9:
            context_parts.append("HIGH CONFIDENCE MODE: Apply focused semantic extraction with validation.")
        
        # Add complexity guidance
        complexity = document_context.get("complexity", "unknown")
        if complexity == "simple":
            context_parts.append("SIMPLE STRUCTURE: Focus on key-value pairs and single-level data extraction.")
        elif complexity == "complex":
            context_parts.append("COMPLEX STRUCTURE: Identify hierarchical relationships and nested data patterns.")
        
        # Add pattern hints without bias
        patterns = document_context.get("detected_patterns", [])
        if patterns:
            pattern_guidance = f"DETECTED PATTERNS: Document contains {', '.join(patterns)} patterns. Adapt extraction accordingly."
            context_parts.append(pattern_guidance)
        
        return "\n".join(context_parts) if context_parts else self._generate_dynamic_context(None)
    
    def _enhance_field_structure_with_semantics(self, field_structure: str) -> str:
        """Enhance field structure with semantic mapping information."""
        enhanced_lines = []
        
        for line in field_structure.split('\n'):
            enhanced_line = line
            
            # Add semantic alternatives for each field
            for semantic_category, alternatives in self._semantic_mappings.items():
                if any(alt.lower() in line.lower() for alt in alternatives):
                    semantic_hint = f" [Semantic alternatives: {', '.join(alternatives[:5])}...]"
                    enhanced_line += semantic_hint
                    break
            
            enhanced_lines.append(enhanced_line)
        
        # Add general semantic guidance
        semantic_guidance = """
SEMANTIC FIELD MATCHING GUIDE:
- Match fields by business function, not exact names
- Adapt to various terminologies and formats
- Use context clues for ambiguous fields
- Maintain consistent semantic interpretation across similar documents
"""
        
        return "\n".join(enhanced_lines) + semantic_guidance
    
    def detect_prompt_bias(self, prompt_text: str) -> BiasAnalysis:
        """Detect potential bias in prompt text."""
        bias_indicators = []
        recommendations = []
        
        # Check for hardcoded field names
        hardcoded_patterns = [
            "PR Number", "Invoice ID", "PO Number", "Receipt Number",
            "must identify:", "focus on:", "expected structure:"
        ]
        
        for pattern in hardcoded_patterns:
            if pattern.lower() in prompt_text.lower():
                bias_indicators.append(f"Hardcoded reference: '{pattern}'")
                recommendations.append(f"Replace '{pattern}' with semantic equivalent")
        
        # Check for format assumptions
        format_assumptions = [
            "header fields", "line items table", "approval section",
            "top of document", "bottom section", "left column"
        ]
        
        for assumption in format_assumptions:
            if assumption.lower() in prompt_text.lower():
                bias_indicators.append(f"Format assumption: '{assumption}'")
                recommendations.append(f"Use pattern-based detection instead of '{assumption}'")
        
        # Check for company-specific terms
        company_terms = [
            "SAP", "Oracle", "Microsoft", "company name", "logo"
        ]
        
        for term in company_terms:
            if term.lower() in prompt_text.lower():
                bias_indicators.append(f"Company-specific reference: '{term}'")
                recommendations.append(f"Remove company-specific reference to '{term}'")
        
        # Determine bias level
        bias_count = len(bias_indicators)
        if bias_count == 0:
            level = BiasLevel.LOW
            confidence = 0.9
        elif bias_count <= 3:
            level = BiasLevel.MEDIUM
            confidence = 0.7
        else:
            level = BiasLevel.HIGH
            confidence = 0.8
        
        if not bias_indicators:
            recommendations.append("Prompt appears bias-free. Continue monitoring for edge cases.")
        
        return BiasAnalysis(
            level=level,
            indicators=bias_indicators,
            recommendations=recommendations,
            confidence=confidence
        )
    
    def generate_semantic_field_mapping(self, extracted_fields: List[Dict[str, Any]]) -> Dict[str, str]:
        """Generate semantic field mapping for extracted fields."""
        semantic_mapping = {}
        
        for field in extracted_fields:
            field_name = field.get('human_name', '').lower()
            json_key = field.get('json_key', '')
            
            # Find best semantic category
            best_category = "general_field"
            max_matches = 0
            
            for category, alternatives in self._semantic_mappings.items():
                matches = sum(1 for alt in alternatives if alt in field_name)
                if matches > max_matches:
                    max_matches = matches
                    best_category = category
            
            semantic_mapping[json_key] = best_category
        
        return semantic_mapping
    
    def validate_extraction_universality(self, extraction_result: Dict[str, Any]) -> Dict[str, Any]:
        """Validate extraction result for universal applicability."""
        validation_result = {
            "universality_score": 0.0,
            "issues": [],
            "recommendations": [],
            "semantic_coverage": {}
        }
        
        fields = extraction_result.get('fields', [])
        if not fields:
            validation_result["issues"].append("No fields extracted")
            return validation_result
        
        # Check semantic coverage
        covered_categories = set()
        for field in fields:
            json_key = field.get('json_key', '')
            for category, alternatives in self._semantic_mappings.items():
                if any(alt in json_key.lower() for alt in alternatives):
                    covered_categories.add(category)
                    break
        
        validation_result["semantic_coverage"] = {
            "covered_categories": list(covered_categories),
            "coverage_percentage": len(covered_categories) / len(self._semantic_mappings) * 100
        }
        
        # Calculate universality score
        base_score = min(len(covered_categories) / 5, 1.0)  # Up to 5 categories for full score
        field_diversity = min(len(fields) / 10, 1.0)  # Up to 10 fields for full score
        
        validation_result["universality_score"] = (base_score + field_diversity) / 2
        
        # Generate recommendations
        if validation_result["universality_score"] < 0.6:
            validation_result["recommendations"].append("Consider broader semantic field detection")
        if len(covered_categories) < 3:
            validation_result["recommendations"].append("Increase semantic category coverage")
        
        return validation_result
    
    def get_bias_mitigation_info(self) -> Dict[str, Any]:
        """Get bias mitigation information and metrics."""
        return self._prompts_cache.get("bias_mitigation", {
            "principles": ["Semantic over syntactic matching"],
            "validation_metrics": ["Cross-document accuracy"]
        })
    
    def reload_prompts(self) -> bool:
        """Reload prompts from file."""
        try:
            self._load_prompts()
            return True
        except Exception as e:
            print(f"Error reloading universal prompts: {e}")
            return False
    
    def get_prompt_info(self) -> Dict[str, Any]:
        """Get metadata about loaded prompts."""
        return {
            "version": self._prompts_cache.get("version", "unknown"),
            "description": self._prompts_cache.get("description", ""),
            "last_updated": self._prompts_cache.get("last_updated", ""),
            "prompts_file": self.prompts_file,
            "loaded_successfully": self._prompts_cache is not None,
            "bias_mitigation_enabled": "bias_mitigation" in self._prompts_cache,
            "semantic_categories": len(self._semantic_mappings)
        }


# Global universal prompt manager instance
universal_prompt_manager = UniversalPromptManager()
