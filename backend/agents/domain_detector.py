"""
Domain Detection Agent - Intelligent classification of problem types
Detects whether a question is procedural, mathematical, or hybrid
"""

import re
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

class DomainType(Enum):
    MATHEMATICAL = "mathematical"
    PROCEDURAL = "procedural"
    HYBRID = "hybrid"
    UNKNOWN = "unknown"

@dataclass
class DomainAnalysis:
    """Result of domain analysis"""
    primary_domain: DomainType
    confidence: float
    secondary_domains: List[DomainType]
    reasoning: str
    features_detected: Dict[str, float]

class DomainDetector:
    """Intelligent domain detection using multiple analysis methods"""
    
    def __init__(self):
        self.math_indicators = {
            # Numerical patterns
            'numbers': r'\b\d+(?:\.\d+)?\b',
            'percentages': r'\d+(?:\.\d+)?%',
            'fractions': r'\d+/\d+',
            'currency': r'\$\d+(?:\.\d+)?',
            
            # Mathematical operations
            'basic_ops': r'[+\-*/=]',
            'advanced_ops': r'(?:squared?|cubed?|root|power|exponent)',
            
            # Mathematical keywords
            'math_words': r'\b(?:calculate|compute|solve|equation|formula|sum|product|difference|quotient|average|mean|median|mode|ratio|proportion|probability)\b',
            'geometry_words': r'\b(?:area|perimeter|volume|radius|diameter|circumference|angle|triangle|rectangle|circle|square)\b',
            'algebra_words': r'\b(?:variable|unknown|solve for|equation|inequality|linear|quadratic)\b',
            
            # Unit measurements
            'units': r'\b(?:meters?|feet|inches|pounds|kilograms|hours?|minutes?|seconds?|miles?|kilometers?)\b',
            
            # Problem structure
            'word_problem': r'\b(?:how many|how much|what is|find the|if.*then)\b'
        }
        
        self.procedural_indicators = {
            # Question types
            'comparison': r'\b(?:which|who|what|where|when|compare|versus|vs|better|more|less|first|last|before|after)\b',
            'bridge_reasoning': r'\b(?:because|since|therefore|thus|consequently|as a result|due to)\b',
            'factual_queries': r'\b(?:what is|who was|where did|when was|how did|why did)\b',
            
            # Context indicators
            'named_entities': r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b',
            'proper_nouns': r'\b(?:Mr\.|Mrs\.|Dr\.|President|Company|University|Magazine|Hotel|City)\b',
            'dates': r'\b(?:19|20)\d{2}\b|\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\b',
            
            # Reasoning patterns
            'multi_step': r'\b(?:first|second|third|then|next|finally|step|stage|phase)\b',
            'evidence_based': r'\b(?:according to|based on|evidence|source|document|article|study)\b',
            
            # Complexity indicators
            'complex_sentences': r'[,;:].*[,;:]',  # Multiple clauses
            'conditional': r'\b(?:if|unless|provided that|given that|assuming)\b'
        }
    
    def detect_domain(self, question: str, context: Optional[Dict] = None) -> DomainAnalysis:
        """
        Detect the primary domain of a question using multiple analysis methods
        
        Args:
            question: The question text to analyze
            context: Optional context (for procedural problems)
            
        Returns:
            DomainAnalysis with classification results
        """
        # Analyze mathematical features
        math_features = self._analyze_mathematical_features(question)
        math_score = sum(math_features.values())
        
        # Analyze procedural features
        procedural_features = self._analyze_procedural_features(question, context)
        procedural_score = sum(procedural_features.values())
        
        # Structural analysis
        structural_analysis = self._analyze_structure(question, context)
        
        # Combine scores
        total_math = math_score + structural_analysis.get('math_structure', 0)
        total_procedural = procedural_score + structural_analysis.get('procedural_structure', 0)
        
        # Determine primary domain
        if total_math > total_procedural * 1.2:  # Math bias threshold
            primary_domain = DomainType.MATHEMATICAL
            confidence = min(0.95, total_math / (total_math + total_procedural + 0.1))
        elif total_procedural > total_math * 1.2:  # Procedural bias threshold
            primary_domain = DomainType.PROCEDURAL
            confidence = min(0.95, total_procedural / (total_math + total_procedural + 0.1))
        elif abs(total_math - total_procedural) < 0.3:  # Close scores = hybrid
            primary_domain = DomainType.HYBRID
            confidence = 0.7
        else:
            primary_domain = DomainType.UNKNOWN
            confidence = 0.5
        
        # Determine secondary domains
        secondary_domains = []
        if primary_domain == DomainType.MATHEMATICAL and total_procedural > 0.3:
            secondary_domains.append(DomainType.PROCEDURAL)
        elif primary_domain == DomainType.PROCEDURAL and total_math > 0.3:
            secondary_domains.append(DomainType.MATHEMATICAL)
        
        # Generate reasoning explanation
        reasoning = self._generate_reasoning(
            question, math_features, procedural_features, 
            structural_analysis, primary_domain, confidence
        )
        
        # Combine all features for transparency
        all_features = {
            **{f"math_{k}": v for k, v in math_features.items()},
            **{f"proc_{k}": v for k, v in procedural_features.items()},
            **{f"struct_{k}": v for k, v in structural_analysis.items()}
        }
        
        return DomainAnalysis(
            primary_domain=primary_domain,
            confidence=confidence,
            secondary_domains=secondary_domains,
            reasoning=reasoning,
            features_detected=all_features
        )
    
    def _analyze_mathematical_features(self, question: str) -> Dict[str, float]:
        """Analyze mathematical indicators in the question"""
        features = {}
        question_lower = question.lower()
        
        for feature_name, pattern in self.math_indicators.items():
            matches = len(re.findall(pattern, question_lower, re.IGNORECASE))
            # Normalize by question length and apply weights
            if feature_name in ['numbers', 'basic_ops']:
                weight = 0.3  # High weight for core math indicators
            elif feature_name in ['math_words', 'word_problem']:
                weight = 0.4  # Very high weight for explicit math language
            else:
                weight = 0.2  # Standard weight
            
            features[feature_name] = min(1.0, matches * weight)
        
        return features
    
    def _analyze_procedural_features(self, question: str, context: Optional[Dict] = None) -> Dict[str, float]:
        """Analyze procedural reasoning indicators"""
        features = {}
        question_lower = question.lower()
        
        for feature_name, pattern in self.procedural_indicators.items():
            matches = len(re.findall(pattern, question_lower, re.IGNORECASE))
            
            # Weight based on importance
            if feature_name in ['comparison', 'factual_queries']:
                weight = 0.4  # High weight for core procedural patterns
            elif feature_name in ['bridge_reasoning', 'multi_step']:
                weight = 0.3  # Medium-high weight for reasoning patterns
            else:
                weight = 0.2  # Standard weight
            
            features[feature_name] = min(1.0, matches * weight)
        
        # Context-based features
        if context:
            features['has_context'] = 1.0
            if 'supporting_facts' in context:
                features['has_supporting_facts'] = 1.0
            if 'sentences' in context:
                features['multi_document'] = min(1.0, len(context.get('sentences', [])) * 0.1)
        
        return features
    
    def _analyze_structure(self, question: str, context: Optional[Dict] = None) -> Dict[str, float]:
        """Analyze structural patterns"""
        analysis = {}
        
        # Question length analysis
        word_count = len(question.split())
        if word_count < 20:
            analysis['math_structure'] = 0.2  # Short questions often math
        elif word_count > 40:
            analysis['procedural_structure'] = 0.3  # Long questions often procedural
        
        # Sentence complexity
        sentence_count = len(re.split(r'[.!?]+', question))
        if sentence_count > 2:
            analysis['procedural_structure'] = analysis.get('procedural_structure', 0) + 0.2
        
        # Context presence strongly indicates procedural
        if context and any(key in context for key in ['supporting_facts', 'sentences', 'title']):
            analysis['procedural_structure'] = analysis.get('procedural_structure', 0) + 0.5
        
        return analysis
    
    def _generate_reasoning(self, question: str, math_features: Dict, 
                          procedural_features: Dict, structural: Dict,
                          domain: DomainType, confidence: float) -> str:
        """Generate human-readable reasoning for the classification"""
        
        reasoning_parts = []
        
        # Domain classification
        reasoning_parts.append(f"Classified as {domain.value} domain (confidence: {confidence:.2f})")
        
        # Key indicators
        top_math = sorted(math_features.items(), key=lambda x: x[1], reverse=True)[:3]
        top_proc = sorted(procedural_features.items(), key=lambda x: x[1], reverse=True)[:3]
        
        if any(score > 0.3 for _, score in top_math):
            math_indicators = [name for name, score in top_math if score > 0.3]
            reasoning_parts.append(f"Mathematical indicators: {', '.join(math_indicators)}")
        
        if any(score > 0.3 for _, score in top_proc):
            proc_indicators = [name for name, score in top_proc if score > 0.3]
            reasoning_parts.append(f"Procedural indicators: {', '.join(proc_indicators)}")
        
        # Structural insights
        if structural:
            struct_insights = [f"{k}: {v:.2f}" for k, v in structural.items() if v > 0.2]
            if struct_insights:
                reasoning_parts.append(f"Structural analysis: {', '.join(struct_insights)}")
        
        return " | ".join(reasoning_parts)

# Example usage and testing
if __name__ == "__main__":
    detector = DomainDetector()
    
    # Test cases
    test_cases = [
        "Calculate the area of a rectangle with length 15 meters and width 8 meters.",
        "Which magazine was started first, Arthur's Magazine or First for Women?",
        "If John has 25 apples and gives away 8, how many apples does he have left?",
        "The Oberoi family is part of a hotel company that has a head office in what city?",
        "A train travels 120 miles in 2 hours. What is its average speed?"
    ]
    
    for i, question in enumerate(test_cases, 1):
        analysis = detector.detect_domain(question)
        print(f"\nTest {i}: {question}")
        print(f"Domain: {analysis.primary_domain.value}")
        print(f"Confidence: {analysis.confidence:.2f}")
        print(f"Reasoning: {analysis.reasoning}")
        if analysis.secondary_domains:
            print(f"Secondary: {[d.value for d in analysis.secondary_domains]}")
