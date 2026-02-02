"""
Comprehensive bias detection and validation system for document processing.
"""
import json
import time
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
from pathlib import Path
import statistics


class ValidationLevel(Enum):
    """Validation severity levels."""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


@dataclass
class BiasMetric:
    """Individual bias metric result."""
    name: str
    score: float  # 0.0 (high bias) to 1.0 (no bias)
    level: ValidationLevel
    description: str
    recommendations: List[str]
    evidence: List[str]


@dataclass
class ValidationResult:
    """Comprehensive validation result."""
    overall_score: float
    bias_level: str
    metrics: List[BiasMetric]
    universality_score: float
    adaptability_score: float
    robustness_score: float
    recommendations: List[str]
    timestamp: str


class BiasValidator:
    """Comprehensive bias detection and validation system."""
    
    def __init__(self):
        self.validation_history = []
        self.baseline_metrics = self._load_baseline_metrics()
        self.test_documents = self._load_test_documents()
    
    def _load_baseline_metrics(self) -> Dict[str, float]:
        """Load baseline metrics for comparison."""
        return {
            "terminology_independence": 0.85,
            "format_adaptability": 0.80,
            "cross_document_consistency": 0.90,
            "semantic_accuracy": 0.88,
            "universality_threshold": 0.75
        }
    
    def _load_test_documents(self) -> List[Dict[str, Any]]:
        """Load test document configurations for validation."""
        return [
            {
                "name": "Generic Purchase Request",
                "type": "purchase_requisition",
                "variations": ["PR", "Purchase Order", "Procurement Request", "Buy Request"],
                "expected_fields": ["document_identifier", "requester_information", "line_items", "monetary_amounts"]
            },
            {
                "name": "Generic Invoice",
                "type": "invoice",
                "variations": ["Bill", "Receipt", "Payment Request", "Billing Statement"],
                "expected_fields": ["document_identifier", "organization_info", "line_items", "monetary_amounts", "temporal_data"]
            },
            {
                "name": "Generic Employee Record",
                "type": "employee_record",
                "variations": ["Staff Record", "Personnel File", "Employee Data", "HR Record"],
                "expected_fields": ["document_identifier", "requester_information", "organization_info", "temporal_data"]
            }
        ]
    
    def validate_prompt_bias(self, prompt_text: str, context: Optional[Dict[str, Any]] = None) -> ValidationResult:
        """Comprehensive prompt bias validation."""
        metrics = []
        
        # 1. Terminology Independence Test
        terminology_metric = self._test_terminology_independence(prompt_text)
        metrics.append(terminology_metric)
        
        # 2. Format Assumption Test
        format_metric = self._test_format_assumptions(prompt_text)
        metrics.append(format_metric)
        
        # 3. Company/Industry Bias Test
        industry_metric = self._test_industry_bias(prompt_text)
        metrics.append(industry_metric)
        
        # 4. Hardcoded Reference Test
        hardcoded_metric = self._test_hardcoded_references(prompt_text)
        metrics.append(hardcoded_metric)
        
        # 5. Semantic Flexibility Test
        semantic_metric = self._test_semantic_flexibility(prompt_text)
        metrics.append(semantic_metric)
        
        # Calculate overall scores
        overall_score = statistics.mean([m.score for m in metrics])
        universality_score = self._calculate_universality_score(metrics)
        adaptability_score = self._calculate_adaptability_score(metrics)
        robustness_score = self._calculate_robustness_score(metrics)
        
        # Determine bias level
        if overall_score >= 0.9:
            bias_level = "minimal"
        elif overall_score >= 0.7:
            bias_level = "low"
        elif overall_score >= 0.5:
            bias_level = "moderate"
        else:
            bias_level = "high"
        
        # Generate recommendations
        recommendations = self._generate_comprehensive_recommendations(metrics, overall_score)
        
        result = ValidationResult(
            overall_score=overall_score,
            bias_level=bias_level,
            metrics=metrics,
            universality_score=universality_score,
            adaptability_score=adaptability_score,
            robustness_score=robustness_score,
            recommendations=recommendations,
            timestamp=time.strftime("%Y-%m-%d %H:%M:%S")
        )
        
        self.validation_history.append(result)
        return result
    
    def _test_terminology_independence(self, prompt_text: str) -> BiasMetric:
        """Test for terminology independence."""
        biased_terms = [
            "PR Number", "Invoice ID", "PO Number", "Receipt Number",
            "Purchase Requisition", "Purchase Order", "Sales Order",
            "must identify", "focus on", "expected structure",
            "header fields", "line items table", "approval section"
        ]
        
        evidence = []
        bias_count = 0
        
        for term in biased_terms:
            if term.lower() in prompt_text.lower():
                evidence.append(f"Found biased term: '{term}'")
                bias_count += 1
        
        # Score calculation (inverse of bias)
        max_possible_bias = len(biased_terms)
        score = max(0.0, 1.0 - (bias_count / max_possible_bias))
        
        level = ValidationLevel.INFO if score >= 0.8 else ValidationLevel.WARNING if score >= 0.6 else ValidationLevel.ERROR
        
        recommendations = []
        if score < 0.8:
            recommendations.append("Replace specific terminology with semantic equivalents")
            recommendations.append("Use pattern-based descriptions instead of exact field names")
        
        return BiasMetric(
            name="Terminology Independence",
            score=score,
            level=level,
            description="Measures independence from specific terminology and field names",
            recommendations=recommendations,
            evidence=evidence
        )
    
    def _test_format_assumptions(self, prompt_text: str) -> BiasMetric:
        """Test for format and layout assumptions."""
        format_assumptions = [
            "top of document", "bottom section", "left column", "right side",
            "header area", "footer section", "first page", "last page",
            "above the table", "below the line", "next to", "adjacent to",
            "visual positioning", "layout", "formatting", "appearance"
        ]
        
        evidence = []
        assumption_count = 0
        
        for assumption in format_assumptions:
            if assumption.lower() in prompt_text.lower():
                evidence.append(f"Found format assumption: '{assumption}'")
                assumption_count += 1
        
        score = max(0.0, 1.0 - (assumption_count / len(format_assumptions)))
        level = ValidationLevel.INFO if score >= 0.9 else ValidationLevel.WARNING if score >= 0.7 else ValidationLevel.ERROR
        
        recommendations = []
        if score < 0.9:
            recommendations.append("Use content-based detection instead of positional assumptions")
            recommendations.append("Focus on semantic patterns rather than visual layout")
        
        return BiasMetric(
            name="Format Independence",
            score=score,
            level=level,
            description="Measures independence from visual layout and formatting assumptions",
            recommendations=recommendations,
            evidence=evidence
        )
    
    def _test_industry_bias(self, prompt_text: str) -> BiasMetric:
        """Test for industry or company-specific bias."""
        industry_terms = [
            "SAP", "Oracle", "Microsoft", "Salesforce", "Workday",
            "company logo", "letterhead", "brand", "corporate",
            "enterprise", "organization name", "company name"
        ]
        
        evidence = []
        bias_count = 0
        
        for term in industry_terms:
            if term.lower() in prompt_text.lower():
                evidence.append(f"Found industry-specific term: '{term}'")
                bias_count += 1
        
        score = max(0.0, 1.0 - (bias_count / len(industry_terms)))
        level = ValidationLevel.INFO if score >= 0.95 else ValidationLevel.WARNING if score >= 0.8 else ValidationLevel.ERROR
        
        recommendations = []
        if score < 0.95:
            recommendations.append("Remove company or industry-specific references")
            recommendations.append("Use universal business terminology")
        
        return BiasMetric(
            name="Industry Independence",
            score=score,
            level=level,
            description="Measures independence from industry or company-specific terminology",
            recommendations=recommendations,
            evidence=evidence
        )
    
    def _test_hardcoded_references(self, prompt_text: str) -> BiasMetric:
        """Test for hardcoded references and exact matches."""
        hardcoded_patterns = [
            "exactly", "must be", "should be", "always", "never",
            "only", "specifically", "precisely", "exact match",
            "identical to", "same as", "equal to"
        ]
        
        evidence = []
        hardcoded_count = 0
        
        for pattern in hardcoded_patterns:
            if pattern.lower() in prompt_text.lower():
                evidence.append(f"Found hardcoded reference: '{pattern}'")
                hardcoded_count += 1
        
        score = max(0.0, 1.0 - (hardcoded_count / len(hardcoded_patterns)))
        level = ValidationLevel.INFO if score >= 0.8 else ValidationLevel.WARNING if score >= 0.6 else ValidationLevel.ERROR
        
        recommendations = []
        if score < 0.8:
            recommendations.append("Use flexible matching criteria instead of exact requirements")
            recommendations.append("Allow for variations and adaptations")
        
        return BiasMetric(
            name="Flexibility",
            score=score,
            level=level,
            description="Measures flexibility and adaptability of extraction criteria",
            recommendations=recommendations,
            evidence=evidence
        )
    
    def _test_semantic_flexibility(self, prompt_text: str) -> BiasMetric:
        """Test for semantic flexibility and universal applicability."""
        semantic_indicators = [
            "semantic", "meaning", "business function", "purpose",
            "adapt", "flexible", "universal", "pattern", "relationship",
            "context", "understanding", "interpret", "recognize"
        ]
        
        evidence = []
        semantic_count = 0
        
        for indicator in semantic_indicators:
            if indicator.lower() in prompt_text.lower():
                evidence.append(f"Found semantic indicator: '{indicator}'")
                semantic_count += 1
        
        # Higher count is better for semantic flexibility
        score = min(1.0, semantic_count / (len(semantic_indicators) * 0.3))  # 30% coverage is good
        level = ValidationLevel.INFO if score >= 0.7 else ValidationLevel.WARNING if score >= 0.4 else ValidationLevel.ERROR
        
        recommendations = []
        if score < 0.7:
            recommendations.append("Add more semantic understanding instructions")
            recommendations.append("Emphasize pattern recognition over exact matching")
        
        return BiasMetric(
            name="Semantic Flexibility",
            score=score,
            level=level,
            description="Measures emphasis on semantic understanding and flexibility",
            recommendations=recommendations,
            evidence=evidence
        )
    
    def _calculate_universality_score(self, metrics: List[BiasMetric]) -> float:
        """Calculate universality score based on metrics."""
        terminology_score = next((m.score for m in metrics if m.name == "Terminology Independence"), 0.5)
        format_score = next((m.score for m in metrics if m.name == "Format Independence"), 0.5)
        industry_score = next((m.score for m in metrics if m.name == "Industry Independence"), 0.5)
        
        return (terminology_score * 0.4 + format_score * 0.3 + industry_score * 0.3)
    
    def _calculate_adaptability_score(self, metrics: List[BiasMetric]) -> float:
        """Calculate adaptability score based on metrics."""
        flexibility_score = next((m.score for m in metrics if m.name == "Flexibility"), 0.5)
        semantic_score = next((m.score for m in metrics if m.name == "Semantic Flexibility"), 0.5)
        
        return (flexibility_score * 0.5 + semantic_score * 0.5)
    
    def _calculate_robustness_score(self, metrics: List[BiasMetric]) -> float:
        """Calculate robustness score based on all metrics."""
        return statistics.mean([m.score for m in metrics])
    
    def _generate_comprehensive_recommendations(self, metrics: List[BiasMetric], overall_score: float) -> List[str]:
        """Generate comprehensive recommendations based on validation results."""
        recommendations = []
        
        # Collect all metric-specific recommendations
        for metric in metrics:
            recommendations.extend(metric.recommendations)
        
        # Add overall recommendations based on score
        if overall_score < 0.6:
            recommendations.append("CRITICAL: Complete prompt redesign recommended for bias elimination")
            recommendations.append("Implement universal semantic analysis approach")
        elif overall_score < 0.8:
            recommendations.append("Significant improvements needed for universal applicability")
            recommendations.append("Focus on semantic understanding over syntactic matching")
        
        # Remove duplicates while preserving order
        seen = set()
        unique_recommendations = []
        for rec in recommendations:
            if rec not in seen:
                seen.add(rec)
                unique_recommendations.append(rec)
        
        return unique_recommendations
    
    def validate_extraction_result(self, extraction_result: Dict[str, Any], test_variations: List[str] = None) -> Dict[str, Any]:
        """Validate extraction result for bias and universality."""
        validation_result = {
            "universality_score": 0.0,
            "bias_indicators": [],
            "semantic_coverage": {},
            "field_consistency": {},
            "recommendations": []
        }
        
        fields = extraction_result.get('fields', [])
        if not fields:
            validation_result["bias_indicators"].append("No fields extracted - potential extraction failure")
            return validation_result
        
        # Check for biased field names
        biased_field_count = 0
        total_fields = len(fields)
        
        for field in fields:
            field_name = field.get('human_name', '').lower()
            json_key = field.get('json_key', '').lower()
            
            # Check for specific terminology bias
            biased_terms = ['pr_number', 'invoice_id', 'po_number', 'receipt_number']
            if any(term in json_key for term in biased_terms):
                biased_field_count += 1
                validation_result["bias_indicators"].append(f"Biased field name: {json_key}")
        
        # Calculate field consistency score
        field_consistency_score = max(0.0, 1.0 - (biased_field_count / total_fields)) if total_fields > 0 else 0.0
        validation_result["field_consistency"]["score"] = field_consistency_score
        validation_result["field_consistency"]["biased_fields"] = biased_field_count
        validation_result["field_consistency"]["total_fields"] = total_fields
        
        # Check semantic coverage
        semantic_categories = set()
        for field in fields:
            semantic_category = field.get('semantic_category', 'unknown')
            if semantic_category != 'unknown':
                semantic_categories.add(semantic_category)
        
        validation_result["semantic_coverage"] = {
            "categories_found": list(semantic_categories),
            "coverage_count": len(semantic_categories),
            "coverage_score": min(1.0, len(semantic_categories) / 5)  # 5 categories for full score
        }
        
        # Calculate overall universality score
        universality_components = [
            field_consistency_score,
            validation_result["semantic_coverage"]["coverage_score"],
            extraction_result.get('universality_score', 0.5)
        ]
        validation_result["universality_score"] = statistics.mean(universality_components)
        
        # Generate recommendations
        if validation_result["universality_score"] < 0.7:
            validation_result["recommendations"].append("Improve semantic field recognition")
        if biased_field_count > 0:
            validation_result["recommendations"].append("Replace biased field names with semantic equivalents")
        if len(semantic_categories) < 3:
            validation_result["recommendations"].append("Increase semantic category coverage")
        
        return validation_result
    
    def run_cross_document_test(self, processor_function, test_documents: List[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Run cross-document validation test."""
        if test_documents is None:
            test_documents = self.test_documents
        
        test_results = {
            "total_tests": len(test_documents),
            "passed_tests": 0,
            "failed_tests": 0,
            "test_details": [],
            "overall_score": 0.0,
            "consistency_score": 0.0,
            "adaptability_score": 0.0
        }
        
        all_scores = []
        
        for test_doc in test_documents:
            test_result = {
                "document_name": test_doc["name"],
                "document_type": test_doc["type"],
                "variations_tested": len(test_doc.get("variations", [])),
                "expected_fields": test_doc["expected_fields"],
                "results": []
            }
            
            # Test each variation
            variation_scores = []
            for variation in test_doc.get("variations", [test_doc["name"]]):
                try:
                    # This would be called with actual test data
                    # For now, we simulate the test
                    simulated_result = self._simulate_extraction_test(variation, test_doc["expected_fields"])
                    
                    variation_result = {
                        "variation": variation,
                        "success": simulated_result["success"],
                        "score": simulated_result["score"],
                        "found_fields": simulated_result["found_fields"],
                        "missing_fields": simulated_result["missing_fields"]
                    }
                    
                    test_result["results"].append(variation_result)
                    variation_scores.append(simulated_result["score"])
                    
                except Exception as e:
                    variation_result = {
                        "variation": variation,
                        "success": False,
                        "score": 0.0,
                        "error": str(e)
                    }
                    test_result["results"].append(variation_result)
                    variation_scores.append(0.0)
            
            # Calculate test scores
            test_score = statistics.mean(variation_scores) if variation_scores else 0.0
            test_result["average_score"] = test_score
            all_scores.append(test_score)
            
            if test_score >= 0.7:
                test_results["passed_tests"] += 1
            else:
                test_results["failed_tests"] += 1
            
            test_results["test_details"].append(test_result)
        
        # Calculate overall metrics
        test_results["overall_score"] = statistics.mean(all_scores) if all_scores else 0.0
        test_results["consistency_score"] = 1.0 - statistics.stdev(all_scores) if len(all_scores) > 1 else 1.0
        test_results["adaptability_score"] = test_results["overall_score"]
        
        return test_results
    
    def _simulate_extraction_test(self, variation: str, expected_fields: List[str]) -> Dict[str, Any]:
        """Simulate extraction test for validation purposes."""
        # This is a simulation - in real implementation, this would call the actual processor
        import random
        
        # Simulate field detection with some randomness
        found_fields = []
        for field in expected_fields:
            if random.random() > 0.2:  # 80% chance of finding each field
                found_fields.append(field)
        
        missing_fields = [field for field in expected_fields if field not in found_fields]
        
        success = len(missing_fields) == 0
        score = len(found_fields) / len(expected_fields) if expected_fields else 0.0
        
        return {
            "success": success,
            "score": score,
            "found_fields": found_fields,
            "missing_fields": missing_fields
        }
    
    def generate_bias_report(self, validation_results: List[ValidationResult] = None) -> Dict[str, Any]:
        """Generate comprehensive bias analysis report."""
        if validation_results is None:
            validation_results = self.validation_history
        
        if not validation_results:
            return {"error": "No validation results available"}
        
        # Calculate aggregate metrics
        overall_scores = [r.overall_score for r in validation_results]
        universality_scores = [r.universality_score for r in validation_results]
        adaptability_scores = [r.adaptability_score for r in validation_results]
        robustness_scores = [r.robustness_score for r in validation_results]
        
        report = {
            "summary": {
                "total_validations": len(validation_results),
                "average_overall_score": statistics.mean(overall_scores),
                "average_universality_score": statistics.mean(universality_scores),
                "average_adaptability_score": statistics.mean(adaptability_scores),
                "average_robustness_score": statistics.mean(robustness_scores),
                "score_consistency": 1.0 - statistics.stdev(overall_scores) if len(overall_scores) > 1 else 1.0
            },
            "trends": {
                "improving": self._calculate_improvement_trend(overall_scores),
                "score_range": {
                    "min": min(overall_scores),
                    "max": max(overall_scores),
                    "range": max(overall_scores) - min(overall_scores)
                }
            },
            "recommendations": self._generate_aggregate_recommendations(validation_results),
            "baseline_comparison": self._compare_to_baseline(validation_results[-1] if validation_results else None),
            "detailed_results": [asdict(r) for r in validation_results[-5:]]  # Last 5 results
        }
        
        return report
    
    def _calculate_improvement_trend(self, scores: List[float]) -> bool:
        """Calculate if scores are improving over time."""
        if len(scores) < 2:
            return False
        
        # Simple trend: compare first half to second half
        mid_point = len(scores) // 2
        first_half_avg = statistics.mean(scores[:mid_point])
        second_half_avg = statistics.mean(scores[mid_point:])
        
        return second_half_avg > first_half_avg
    
    def _generate_aggregate_recommendations(self, validation_results: List[ValidationResult]) -> List[str]:
        """Generate aggregate recommendations from multiple validation results."""
        all_recommendations = []
        for result in validation_results:
            all_recommendations.extend(result.recommendations)
        
        # Count recommendation frequency
        recommendation_counts = {}
        for rec in all_recommendations:
            recommendation_counts[rec] = recommendation_counts.get(rec, 0) + 1
        
        # Return most frequent recommendations
        sorted_recommendations = sorted(recommendation_counts.items(), key=lambda x: x[1], reverse=True)
        return [rec for rec, count in sorted_recommendations[:10]]  # Top 10
    
    def _compare_to_baseline(self, latest_result: Optional[ValidationResult]) -> Dict[str, Any]:
        """Compare latest result to baseline metrics."""
        if not latest_result:
            return {"error": "No validation result to compare"}
        
        comparison = {}
        
        # Compare to baseline thresholds
        comparison["overall_vs_baseline"] = {
            "score": latest_result.overall_score,
            "baseline": self.baseline_metrics.get("universality_threshold", 0.75),
            "meets_baseline": latest_result.overall_score >= self.baseline_metrics.get("universality_threshold", 0.75)
        }
        
        comparison["universality_vs_baseline"] = {
            "score": latest_result.universality_score,
            "baseline": self.baseline_metrics.get("terminology_independence", 0.85),
            "meets_baseline": latest_result.universality_score >= self.baseline_metrics.get("terminology_independence", 0.85)
        }
        
        return comparison
    
    def export_validation_history(self, filepath: str) -> bool:
        """Export validation history to JSON file."""
        try:
            export_data = {
                "export_timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                "total_validations": len(self.validation_history),
                "baseline_metrics": self.baseline_metrics,
                "validation_results": [asdict(r) for r in self.validation_history]
            }
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
            
            return True
        except Exception as e:
            print(f"Error exporting validation history: {e}")
            return False


# Global bias validator instance
bias_validator = BiasValidator()
