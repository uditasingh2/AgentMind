"""
Integrated LLM-Centric Agentic Reasoning System
Combines the best of both approaches: LLM reasoning + Agentic amplification
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import time
import json

# Import LLM reasoning components
from llm_reasoning_system import EnhancedLLMReasoningSystem, ReasoningMode

# Import existing agentic components
from agents.domain_detector import DomainDetector, DomainType
from agents.problem_decomposer import ProblemDecomposer
from agents.framework_innovator import FrameworkInnovator, InnovationRequest

# Import CSV handler
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from csv_handler import CSVHandler, ProblemInput, PredictionOutput

@dataclass
class IntegratedSolutionResult:
    """Complete solution combining LLM reasoning with agentic enhancement"""
    problem: str
    domain_detected: str
    llm_reasoning: Dict[str, Any]
    agentic_enhancements: Dict[str, Any]
    final_answer: str
    confidence: float
    reasoning_trace: str
    execution_time: float
    innovations_used: List[str]
    
    def to_dict(self) -> Dict:
        return {
            'problem': self.problem,
            'domain': self.domain_detected,
            'answer': self.final_answer,
            'confidence': self.confidence,
            'execution_time': self.execution_time,
            'reasoning_trace': self.reasoning_trace,
            'llm_reasoning_quality': self.llm_reasoning.get('confidence', 0.0),
            'agentic_enhancements': len(self.agentic_enhancements),
            'innovations_used': len(self.innovations_used)
        }

class IntegratedLLMAgenticSystem:
    """
    Integrated system that uses LLM as the core reasoning engine
    while amplifying its performance through agentic orchestration
    """
    
    def __init__(self, model_name: str = "llama-7b", verbose: bool = True):
        self.verbose = verbose
        
        # Core LLM reasoning engine
        self.llm_system = EnhancedLLMReasoningSystem(model_name, verbose=False)
        
        # Agentic enhancement components
        self.domain_detector = DomainDetector()
        self.problem_decomposer = ProblemDecomposer()
        self.framework_innovator = FrameworkInnovator()
        
        # CSV handler for dataset integration
        self.csv_handler = CSVHandler()
        
        # Performance tracking
        self.problems_solved = 0
        self.llm_successes = 0
        self.agentic_enhancements = 0
        
        if self.verbose:
            print("🚀 Integrated LLM-Agentic System Initialized")
            print("🧠 Core: LLM Reasoning Engine")
            print("⚡ Enhancement: Agentic Amplification")
            print("🎯 Target: Weak LLM → Strong Performance")
    
    def solve_problem(self, problem: str, context: Optional[Dict] = None) -> IntegratedSolutionResult:
        """
        Solve problem using integrated LLM-Agentic approach
        
        Process:
        1. Domain detection for optimal LLM prompting
        2. LLM reasoning with structured prompts
        3. Agentic enhancement if needed
        4. Result integration and verification
        """
        start_time = time.time()
        
        if self.verbose:
            print(f"\n🧠 Integrated Solving: {problem[:80]}...")
        
        # 1. INTELLIGENT DOMAIN DETECTION
        domain_analysis = self.domain_detector.detect_domain(problem, context)
        
        if self.verbose:
            print(f"🎯 Domain: {domain_analysis.primary_domain.value} ({domain_analysis.confidence:.2f})")
        
        # 2. LLM REASONING WITH OPTIMIZED PROMPTING
        # Map domain to reasoning mode
        reasoning_mode = self._map_domain_to_mode(domain_analysis.primary_domain)
        
        # Execute LLM reasoning
        llm_result = self.llm_system.llm_engine.reason(problem, context, reasoning_mode)
        
        if self.verbose:
            print(f"🧠 LLM Reasoning: {llm_result.confidence:.2f} confidence")
        
        # 3. AGENTIC ENHANCEMENT DECISION
        needs_enhancement = self._needs_agentic_enhancement(llm_result, domain_analysis)
        
        agentic_enhancements = {}
        innovations_used = []
        
        if needs_enhancement:
            if self.verbose:
                print("⚡ Applying Agentic Enhancement...")
            
            # Problem decomposition for complex cases
            if llm_result.confidence < 0.8:
                decomposition = self.problem_decomposer.decompose_problem(
                    problem, domain_analysis.primary_domain.value, context
                )
                agentic_enhancements['decomposition'] = {
                    'steps': len(decomposition.steps),
                    'complexity': decomposition.estimated_complexity
                }
            
            # Framework innovation for novel problems
            if llm_result.confidence < 0.7 or domain_analysis.primary_domain == DomainType.HYBRID:
                innovation_request = InnovationRequest(
                    problem_description=problem,
                    existing_tools=['llm_reasoning', 'domain_detection'],
                    failed_approaches=[],
                    requirements={'confidence_boost': True},
                    constraints={'time_limit': 10}
                )
                
                innovation = self.framework_innovator.innovate_solution(innovation_request)
                innovations_used.append(innovation.name)
                agentic_enhancements['innovation'] = innovation.name
                
                self.agentic_enhancements += 1
        
        # 4. RESULT INTEGRATION
        final_answer, final_confidence, integrated_trace = self._integrate_results(
            llm_result, agentic_enhancements, domain_analysis
        )
        
        execution_time = time.time() - start_time
        self.problems_solved += 1
        
        if llm_result.confidence > 0.7:
            self.llm_successes += 1
        
        # Create integrated result
        result = IntegratedSolutionResult(
            problem=problem,
            domain_detected=domain_analysis.primary_domain.value,
            llm_reasoning={
                'raw_response': llm_result.raw_response,
                'confidence': llm_result.confidence,
                'reasoning_steps': llm_result.reasoning_steps,
                'tools_used': llm_result.tools_used
            },
            agentic_enhancements=agentic_enhancements,
            final_answer=final_answer,
            confidence=final_confidence,
            reasoning_trace=integrated_trace,
            execution_time=execution_time,
            innovations_used=innovations_used
        )
        
        if self.verbose:
            print(f"✅ Solved in {execution_time:.2f}s - Final Confidence: {final_confidence:.2f}")
            if innovations_used:
                print(f"🔧 Innovations: {', '.join(innovations_used)}")
        
        return result
    
    def _map_domain_to_mode(self, domain: DomainType) -> ReasoningMode:
        """Map detected domain to LLM reasoning mode"""
        mapping = {
            DomainType.MATHEMATICAL: ReasoningMode.MATHEMATICAL,
            DomainType.PROCEDURAL: ReasoningMode.PROCEDURAL,
            DomainType.HYBRID: ReasoningMode.HYBRID,
            DomainType.UNKNOWN: ReasoningMode.CHAIN_OF_THOUGHT
        }
        return mapping.get(domain, ReasoningMode.CHAIN_OF_THOUGHT)
    
    def _needs_agentic_enhancement(self, llm_result, domain_analysis) -> bool:
        """Determine if agentic enhancement is needed"""
        
        # Enhancement triggers
        low_confidence = llm_result.confidence < 0.8
        hybrid_domain = domain_analysis.primary_domain == DomainType.HYBRID
        complex_problem = len(llm_result.reasoning_steps) > 5
        uncertain_domain = domain_analysis.confidence < 0.7
        
        return low_confidence or hybrid_domain or complex_problem or uncertain_domain
    
    def _integrate_results(self, llm_result, agentic_enhancements, domain_analysis):
        """Integrate LLM reasoning with agentic enhancements"""
        
        # Start with LLM result
        final_answer = llm_result.extracted_answer
        base_confidence = llm_result.confidence
        
        # Apply agentic confidence boosts
        confidence_boost = 0.0
        
        if 'decomposition' in agentic_enhancements:
            confidence_boost += 0.1  # Decomposition adds structure
        
        if 'innovation' in agentic_enhancements:
            confidence_boost += 0.15  # Innovation addresses novel challenges
        
        # Domain confidence factor
        domain_factor = min(1.1, 1.0 + (domain_analysis.confidence - 0.5))
        
        final_confidence = min(0.95, (base_confidence + confidence_boost) * domain_factor)
        
        # Create integrated reasoning trace
        trace_parts = []
        
        # Domain analysis
        trace_parts.append(f"DOMAIN ANALYSIS: {domain_analysis.primary_domain.value} ({domain_analysis.confidence:.2f})")
        trace_parts.append(f"REASONING: {domain_analysis.reasoning}")
        
        # LLM reasoning
        trace_parts.append(f"\nLLM REASONING (Confidence: {llm_result.confidence:.2f}):")
        trace_parts.append(llm_result.raw_response)
        
        # Agentic enhancements
        if agentic_enhancements:
            trace_parts.append(f"\nAGENTIC ENHANCEMENTS:")
            for enhancement_type, details in agentic_enhancements.items():
                trace_parts.append(f"- {enhancement_type}: {details}")
        
        # Final integration
        trace_parts.append(f"\nFINAL INTEGRATION:")
        trace_parts.append(f"Answer: {final_answer}")
        trace_parts.append(f"Confidence: {final_confidence:.2f}")
        
        integrated_trace = "\n".join(trace_parts)
        
        return final_answer, final_confidence, integrated_trace
    
    def process_dataset(self, math_path: str, procedural_path: str, 
                       test_path: str, output_path: str = "output.csv"):
        """Process complete dataset using integrated approach"""
        
        if self.verbose:
            print("\n📊 Processing Dataset with Integrated System")
        
        # Load training data for pattern learning
        training_data = self.csv_handler.load_training_data(math_path, procedural_path)
        
        # Load test data
        test_problems = self.csv_handler.load_test_data(test_path)
        
        if self.verbose:
            print(f"📝 Processing {len(test_problems)} test problems...")
        
        # Process each test problem
        predictions = []
        
        for i, problem_input in enumerate(test_problems):
            if self.verbose and i % 10 == 0:
                print(f"   Progress: {i}/{len(test_problems)}")
            
            # Solve using integrated system
            result = self.solve_problem(problem_input.question, {
                'supporting_facts': problem_input.supporting_facts,
                'context': problem_input.context
            })
            
            # Convert to prediction output
            prediction = PredictionOutput(
                id=problem_input.id,
                question=problem_input.question,
                predicted_answer=result.final_answer,
                confidence=result.confidence,
                reasoning_trace=result.reasoning_trace,
                domain=result.domain_detected
            )
            
            predictions.append(prediction)
        
        # Save predictions
        self.csv_handler.save_predictions(predictions, output_path)
        
        if self.verbose:
            print(f"✅ Dataset processing complete - Results saved to {output_path}")
        
        return predictions
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """Get system performance statistics"""
        
        llm_success_rate = self.llm_successes / self.problems_solved if self.problems_solved > 0 else 0.0
        enhancement_rate = self.agentic_enhancements / self.problems_solved if self.problems_solved > 0 else 0.0
        
        return {
            'problems_solved': self.problems_solved,
            'llm_success_rate': llm_success_rate,
            'agentic_enhancement_rate': enhancement_rate,
            'total_enhancements': self.agentic_enhancements,
            'approach': 'LLM-Centric with Agentic Amplification'
        }

# Factory function
def create_integrated_system(model_name: str = "llama-7b", verbose: bool = True) -> IntegratedLLMAgenticSystem:
    """Create integrated LLM-Agentic reasoning system"""
    return IntegratedLLMAgenticSystem(model_name, verbose)

# Example usage
if __name__ == "__main__":
    # Create integrated system
    system = create_integrated_system(verbose=True)
    
    # Test problems from dataset analysis
    test_problems = [
        {
            'problem': "Calculate the area of a rectangle with length 15 meters and width 8 meters.",
            'context': None
        },
        {
            'problem': "Which magazine was started first, Arthur's Magazine or First for Women?",
            'context': {
                'supporting_facts': {'title': ["Arthur's Magazine", 'First for Women'], 'sent_id': [0, 0]},
                'context': {
                    'title': ['Arthur\'s Magazine History', 'First for Women History'],
                    'sentences': [
                        ['Arthur\'s Magazine was founded in 1844.', 'It was a literary magazine.'],
                        ['First for Women was founded in 1989.', 'It is a women\'s magazine.']
                    ]
                }
            }
        },
        {
            'problem': "If a train travels 120 miles in 2 hours, what is its average speed in miles per hour?",
            'context': None
        }
    ]
    
    print("\n🧪 Testing Integrated LLM-Agentic System")
    print("=" * 60)
    
    for i, test_case in enumerate(test_problems, 1):
        print(f"\n🔬 Test Problem {i}")
        result = system.solve_problem(test_case['problem'], test_case['context'])
        
        print(f"\n📊 Results Summary:")
        print(f"   Domain: {result.domain_detected}")
        print(f"   Answer: {result.final_answer}")
        print(f"   Confidence: {result.confidence:.2f}")
        print(f"   LLM Confidence: {result.llm_reasoning['confidence']:.2f}")
        print(f"   Enhancements: {len(result.agentic_enhancements)}")
        print(f"   Innovations: {len(result.innovations_used)}")
        print(f"   Time: {result.execution_time:.2f}s")
    
    # System performance
    print(f"\n📈 System Performance:")
    stats = system.get_performance_stats()
    for key, value in stats.items():
        if isinstance(value, float):
            print(f"   {key}: {value:.2f}")
        else:
            print(f"   {key}: {value}")
