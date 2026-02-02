"""
JSON structure generator for complex field configurations.
"""
from typing import Dict, Any, List, Union
from src.models.schemas import EnhancedDocumentField, FieldType, DataType


class JSONStructureGenerator:
    """Generate sample JSON structures from field configurations."""
    
    @staticmethod
    def generate_sample_structure(fields: List[EnhancedDocumentField]) -> Dict[str, Any]:
        """Generate a sample JSON structure from field configuration."""
        result = {}
        
        for field in fields:
            sample_value = JSONStructureGenerator._generate_field_sample(field)
            result[field.json_key] = sample_value
        
        return result
    
    @staticmethod
    def _generate_field_sample(field: EnhancedDocumentField) -> Any:
        """Generate sample value for a single field."""
        if field.field_type == FieldType.SIMPLE:
            return JSONStructureGenerator._get_sample_value(field.data_type, field.human_name)
        
        elif field.field_type == FieldType.ARRAY:
            if not field.array_fields:
                return []
            
            # Generate sample array with 2 items
            array_item = {}
            for array_field in field.array_fields:
                array_item[array_field.json_key] = JSONStructureGenerator._generate_field_sample(array_field)
            
            return [array_item, {**array_item}]  # Two similar items
        
        elif field.field_type == FieldType.NESTED_OBJECT:
            if not field.nested_fields:
                return {}
            
            nested_obj = {}
            for nested_field in field.nested_fields:
                nested_obj[nested_field.json_key] = JSONStructureGenerator._generate_field_sample(nested_field)
            
            return nested_obj
        
        return "sample_value"
    
    @staticmethod
    def _get_sample_value(data_type: DataType, field_name: str) -> Union[str, int, float, bool]:
        """Get sample value based on data type and field name."""
        field_name_lower = field_name.lower()
        
        if data_type == DataType.STRING:
            # Context-aware sample values
            if 'name' in field_name_lower:
                return "John Doe"
            elif 'description' in field_name_lower:
                return "Sample description"
            elif 'address' in field_name_lower:
                return "123 Main St, City, State"
            elif 'email' in field_name_lower:
                return "user@example.com"
            elif 'phone' in field_name_lower:
                return "+1-555-0123"
            elif any(word in field_name_lower for word in ['id', 'number', 'code']):
                return "ABC123"
            else:
                return "Sample text"
        
        elif data_type == DataType.NUMBER:
            if 'quantity' in field_name_lower:
                return 2
            elif 'price' in field_name_lower or 'amount' in field_name_lower:
                return 1250.00
            elif 'percentage' in field_name_lower or 'rate' in field_name_lower:
                return 15.5
            else:
                return 100
        
        elif data_type == DataType.CURRENCY:
            if 'total' in field_name_lower:
                return "$2,500.00"
            elif 'unit' in field_name_lower:
                return "$1,250.00"
            else:
                return "$100.00"
        
        elif data_type == DataType.DATE:
            return "2025-01-10"
        
        elif data_type == DataType.BOOLEAN:
            return True
        
        return "sample_value"
    
    @staticmethod
    def generate_field_structure_description(fields: List[EnhancedDocumentField]) -> str:
        """Generate a human-readable description of the field structure."""
        descriptions = []
        
        for field in fields:
            desc = JSONStructureGenerator._describe_field(field, 0)
            descriptions.append(desc)
        
        return "\n".join(descriptions)
    
    @staticmethod
    def _describe_field(field: EnhancedDocumentField, indent: int = 0) -> str:
        """Generate description for a single field."""
        indent_str = "  " * indent
        
        if field.field_type == FieldType.SIMPLE:
            return f"{indent_str}• {field.human_name} ({field.data_type.value})"
        
        elif field.field_type == FieldType.ARRAY:
            desc = f"{indent_str}• {field.human_name} (array)"
            if field.array_fields:
                desc += "\n" + "\n".join(
                    JSONStructureGenerator._describe_field(sub_field, indent + 1)
                    for sub_field in field.array_fields
                )
            return desc
        
        elif field.field_type == FieldType.NESTED_OBJECT:
            desc = f"{indent_str}• {field.human_name} (object)"
            if field.nested_fields:
                desc += "\n" + "\n".join(
                    JSONStructureGenerator._describe_field(sub_field, indent + 1)
                    for sub_field in field.nested_fields
                )
            return desc
        
        return f"{indent_str}• {field.human_name}"
    
    @staticmethod
    def validate_field_structure(fields: List[EnhancedDocumentField]) -> List[str]:
        """Validate field structure and return list of issues."""
        issues = []
        json_keys = set()
        
        for field in fields:
            # Check for duplicate keys at root level
            if field.json_key in json_keys:
                issues.append(f"Duplicate json_key at root level: {field.json_key}")
            json_keys.add(field.json_key)
            
            # Validate field-specific issues
            field_issues = JSONStructureGenerator._validate_single_field(field)
            issues.extend(field_issues)
        
        return issues
    
    @staticmethod
    def _validate_single_field(field: EnhancedDocumentField, path: str = "") -> List[str]:
        """Validate a single field and its children."""
        issues = []
        current_path = f"{path}.{field.json_key}" if path else field.json_key
        
        if field.field_type == FieldType.ARRAY:
            if not field.array_fields:
                issues.append(f"Array field '{current_path}' has no array_fields defined")
            else:
                # Check for duplicate keys within array
                array_keys = set()
                for array_field in field.array_fields:
                    if array_field.json_key in array_keys:
                        issues.append(f"Duplicate json_key in array '{current_path}': {array_field.json_key}")
                    array_keys.add(array_field.json_key)
                    
                    # Recursively validate array fields
                    sub_issues = JSONStructureGenerator._validate_single_field(
                        array_field, f"{current_path}[]"
                    )
                    issues.extend(sub_issues)
        
        elif field.field_type == FieldType.NESTED_OBJECT:
            if not field.nested_fields:
                issues.append(f"Nested object field '{current_path}' has no nested_fields defined")
            else:
                # Check for duplicate keys within nested object
                nested_keys = set()
                for nested_field in field.nested_fields:
                    if nested_field.json_key in nested_keys:
                        issues.append(f"Duplicate json_key in nested object '{current_path}': {nested_field.json_key}")
                    nested_keys.add(nested_field.json_key)
                    
                    # Recursively validate nested fields
                    sub_issues = JSONStructureGenerator._validate_single_field(
                        nested_field, current_path
                    )
                    issues.extend(sub_issues)
        
        return issues


# Global instance
json_structure_generator = JSONStructureGenerator()
