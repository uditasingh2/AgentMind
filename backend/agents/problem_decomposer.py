"""
Problem Decomposition Agent - Breaks complex tasks into executable reasoning steps
Handles both mathematical and procedural problem decomposition
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum
import re

class StepType(Enum):
    ANALYSIS = "analysis"
    CALCULATION = "calculation"
    INFORMATION_EXTRACTION = "information_extraction"
    REASONING = "reasoning"
    VERIFICATION = "verification"
    SYNTHESIS = "synthesis"

@dataclass
class ReasoningStep:
    """Individual reasoning step in problem decomposition"""
    step_id: str
    step_type: StepType
    description: str
    inputs: List[str]
    expected_output: str
    tools_required: List[str]
    dependencies: List[str]  # Other step IDs this depends on
    confidence_threshold: float = 0.8

@dataclass
class DecompositionPlan:
    """Complete problem decomposition plan"""
    problem: str
    domain: str
    steps: List[ReasoningStep]
    execution_order: List[str]  # Step IDs in execution order
    estimated_complexity: float
    reasoning: str

class ProblemDecomposer:
    """Intelligent problem decomposition for multi-domain reasoning"""
    
    def __init__(self):
        self.math_patterns = {
            'word_problem': r'(?:how many|how much|what is|find the|calculate)',
            'multi_step_calc': r'(?:first.*then|after.*calculate|total.*is)',
            'rate_problem': r'(?:per hour|per minute|speed|rate|miles per)',
            'percentage': r'(?:percent|%|percentage of)',
            'geometry': r'(?:area|perimeter|volume|radius|diameter)',
            'comparison': r'(?:more than|less than|difference|compare)'
        }
        
        self.procedural_patterns = {
            'multi_hop': r'(?:who.*what|which.*when|where.*why)',
            'comparison_query': r'(?:which.*first|who.*more|what.*better)',
            'bridge_reasoning': r'(?:because.*therefore|since.*thus|if.*then)',
            'fact_synthesis': r'(?:according to.*and|based on.*also)',
            'temporal_reasoning': r'(?:before|after|during|when|while)'
        }
    
    def decompose_problem(self, problem: str, domain: str, 
                         context: Optional[Dict] = None) -> DecompositionPlan:
        """
        Decompose a complex problem into executable reasoning steps
        
        Args:
            problem: The problem statement
            domain: Primary domain (mathematical/procedural/hybrid)
            context: Additional context for procedural problems
            
        Returns:
            DecompositionPlan with ordered reasoning steps
        """
        if domain == "mathematical":
            return self._decompose_math_problem(problem)
        elif domain == "procedural":
            return self._decompose_procedural_problem(problem, context)
        elif domain == "hybrid":
            return self._decompose_hybrid_problem(problem, context)
        else:
            return self._decompose_unknown_problem(problem, context)
    
    def _decompose_math_problem(self, problem: str) -> DecompositionPlan:
        """Decompose mathematical problems into calculation steps"""
        steps = []
        step_counter = 1
        
        # Step 1: Problem Analysis
        analysis_step = ReasoningStep(
            step_id=f"step_{step_counter}",
            step_type=StepType.ANALYSIS,
            description="Analyze the mathematical problem structure",
            inputs=[problem],
            expected_output="Problem type, variables, and required operations",
            tools_required=["problem_parser", "math_analyzer"],
            dependencies=[]
        )
        steps.append(analysis_step)
        step_counter += 1
        
        # Identify problem patterns and add specific steps
        problem_lower = problem.lower()
        
        # Multi-step calculation detection
        if re.search(self.math_patterns['multi_step_calc'], problem_lower):
            # Step 2: Extract numerical values
            extraction_step = ReasoningStep(
                step_id=f"step_{step_counter}",
                step_type=StepType.INFORMATION_EXTRACTION,
                description="Extract all numerical values and units",
                inputs=[problem],
                expected_output="List of numbers, units, and their relationships",
                tools_required=["number_extractor", "unit_parser"],
                dependencies=[analysis_step.step_id]
            )
            steps.append(extraction_step)
            step_counter += 1
            
            # Step 3: Identify operations sequence
            sequence_step = ReasoningStep(
                step_id=f"step_{step_counter}",
                step_type=StepType.REASONING,
                description="Determine the sequence of mathematical operations",
                inputs=["extracted_values", "problem_structure"],
                expected_output="Ordered list of calculations to perform",
                tools_required=["operation_sequencer"],
                dependencies=[extraction_step.step_id]
            )
            steps.append(sequence_step)
            step_counter += 1
            
            # Step 4: Perform calculations
            calc_step = ReasoningStep(
                step_id=f"step_{step_counter}",
                step_type=StepType.CALCULATION,
                description="Execute the mathematical calculations",
                inputs=["operation_sequence", "numerical_values"],
                expected_output="Step-by-step calculation results",
                tools_required=["calculator", "step_tracker"],
                dependencies=[sequence_step.step_id]
            )
            steps.append(calc_step)
            step_counter += 1
        
        # Geometry problem handling
        elif re.search(self.math_patterns['geometry'], problem_lower):
            # Step 2: Identify geometric shape and properties
            geometry_step = ReasoningStep(
                step_id=f"step_{step_counter}",
                step_type=StepType.ANALYSIS,
                description="Identify geometric shapes and required formulas",
                inputs=[problem],
                expected_output="Shape type, given measurements, formula needed",
                tools_required=["geometry_analyzer", "formula_selector"],
                dependencies=[analysis_step.step_id]
            )
            steps.append(geometry_step)
            step_counter += 1
            
            # Step 3: Apply geometric formula
            formula_step = ReasoningStep(
                step_id=f"step_{step_counter}",
                step_type=StepType.CALCULATION,
                description="Apply the appropriate geometric formula",
                inputs=["shape_properties", "measurements"],
                expected_output="Calculated geometric result",
                tools_required=["geometry_calculator"],
                dependencies=[geometry_step.step_id]
            )
            steps.append(formula_step)
            step_counter += 1
        
        # Simple calculation
        else:
            # Step 2: Direct calculation
            calc_step = ReasoningStep(
                step_id=f"step_{step_counter}",
                step_type=StepType.CALCULATION,
                description="Perform the required calculation",
                inputs=[problem],
                expected_output="Numerical result with units",
                tools_required=["calculator"],
                dependencies=[analysis_step.step_id]
            )
            steps.append(calc_step)
            step_counter += 1
        
        # Final verification step
        verification_step = ReasoningStep(
            step_id=f"step_{step_counter}",
            step_type=StepType.VERIFICATION,
            description="Verify the mathematical result and format answer",
            inputs=["calculation_result"],
            expected_output="Verified final answer with reasoning",
            tools_required=["result_verifier", "answer_formatter"],
            dependencies=[steps[-1].step_id]
        )
        steps.append(verification_step)
        
        # Create execution order
        execution_order = [step.step_id for step in steps]
        
        return DecompositionPlan(
            problem=problem,
            domain="mathematical",
            steps=steps,
            execution_order=execution_order,
            estimated_complexity=len(steps) * 0.2,
            reasoning=f"Mathematical problem decomposed into {len(steps)} steps: analysis, calculation, and verification"
        )
    
    def _decompose_procedural_problem(self, problem: str, context: Optional[Dict] = None) -> DecompositionPlan:
        """Decompose procedural reasoning problems"""
        steps = []
        step_counter = 1
        
        # Step 1: Question Analysis
        analysis_step = ReasoningStep(
            step_id=f"step_{step_counter}",
            step_type=StepType.ANALYSIS,
            description="Analyze the procedural question structure and requirements",
            inputs=[problem],
            expected_output="Question type, required information, reasoning pattern",
            tools_required=["question_analyzer", "pattern_detector"],
            dependencies=[]
        )
        steps.append(analysis_step)
        step_counter += 1
        
        # Step 2: Context Processing
        if context:
            context_step = ReasoningStep(
                step_id=f"step_{step_counter}",
                step_type=StepType.INFORMATION_EXTRACTION,
                description="Process and index the provided context documents",
                inputs=["context_documents"],
                expected_output="Indexed facts, entities, and relationships",
                tools_required=["document_processor", "fact_extractor", "entity_recognizer"],
                dependencies=[analysis_step.step_id]
            )
            steps.append(context_step)
            step_counter += 1
        
        # Step 3: Relevant Information Identification
        info_step = ReasoningStep(
            step_id=f"step_{step_counter}",
            step_type=StepType.INFORMATION_EXTRACTION,
            description="Identify information relevant to answering the question",
            inputs=["question_requirements", "indexed_context"],
            expected_output="Relevant facts and supporting evidence",
            tools_required=["relevance_scorer", "fact_retriever"],
            dependencies=[steps[-1].step_id]
        )
        steps.append(info_step)
        step_counter += 1
        
        # Determine reasoning pattern and add specific steps
        problem_lower = problem.lower()
        
        # Multi-hop reasoning
        if re.search(self.procedural_patterns['multi_hop'], problem_lower):
            # Step 4: Multi-hop reasoning chain
            reasoning_step = ReasoningStep(
                step_id=f"step_{step_counter}",
                step_type=StepType.REASONING,
                description="Build multi-hop reasoning chain connecting facts",
                inputs=["relevant_facts"],
                expected_output="Logical reasoning chain with intermediate conclusions",
                tools_required=["multi_hop_reasoner", "chain_builder"],
                dependencies=[info_step.step_id]
            )
            steps.append(reasoning_step)
            step_counter += 1
        
        # Comparison reasoning
        elif re.search(self.procedural_patterns['comparison_query'], problem_lower):
            # Step 4: Comparison analysis
            comparison_step = ReasoningStep(
                step_id=f"step_{step_counter}",
                step_type=StepType.REASONING,
                description="Compare entities based on relevant criteria",
                inputs=["relevant_facts", "comparison_criteria"],
                expected_output="Comparative analysis with conclusion",
                tools_required=["comparison_analyzer", "criteria_evaluator"],
                dependencies=[info_step.step_id]
            )
            steps.append(comparison_step)
            step_counter += 1
        
        # Bridge reasoning
        elif re.search(self.procedural_patterns['bridge_reasoning'], problem_lower):
            # Step 4: Bridge connection
            bridge_step = ReasoningStep(
                step_id=f"step_{step_counter}",
                step_type=StepType.REASONING,
                description="Connect concepts through intermediate reasoning steps",
                inputs=["relevant_facts", "concept_relationships"],
                expected_output="Bridge reasoning connecting question to answer",
                tools_required=["bridge_reasoner", "concept_connector"],
                dependencies=[info_step.step_id]
            )
            steps.append(bridge_step)
            step_counter += 1
        
        # Step 5: Answer Synthesis
        synthesis_step = ReasoningStep(
            step_id=f"step_{step_counter}",
            step_type=StepType.SYNTHESIS,
            description="Synthesize final answer from reasoning results",
            inputs=["reasoning_results"],
            expected_output="Final answer with supporting evidence",
            tools_required=["answer_synthesizer", "evidence_compiler"],
            dependencies=[steps[-1].step_id]
        )
        steps.append(synthesis_step)
        step_counter += 1
        
        # Step 6: Verification
        verification_step = ReasoningStep(
            step_id=f"step_{step_counter}",
            step_type=StepType.VERIFICATION,
            description="Verify answer consistency and evidence quality",
            inputs=["synthesized_answer", "supporting_evidence"],
            expected_output="Verified answer with confidence score",
            tools_required=["consistency_checker", "evidence_validator"],
            dependencies=[synthesis_step.step_id]
        )
        steps.append(verification_step)
        
        # Create execution order
        execution_order = [step.step_id for step in steps]
        
        return DecompositionPlan(
            problem=problem,
            domain="procedural",
            steps=steps,
            execution_order=execution_order,
            estimated_complexity=len(steps) * 0.3,
            reasoning=f"Procedural problem decomposed into {len(steps)} steps: analysis, information extraction, reasoning, synthesis, and verification"
        )
    
    def _decompose_hybrid_problem(self, problem: str, context: Optional[Dict] = None) -> DecompositionPlan:
        """Decompose hybrid problems requiring both mathematical and procedural reasoning"""
        # Combine both approaches with coordination steps
        math_plan = self._decompose_math_problem(problem)
        proc_plan = self._decompose_procedural_problem(problem, context)
        
        # Create hybrid coordination steps
        coordination_steps = []
        step_counter = 1
        
        # Step 1: Hybrid Analysis
        hybrid_analysis = ReasoningStep(
            step_id=f"hybrid_{step_counter}",
            step_type=StepType.ANALYSIS,
            description="Analyze hybrid problem requiring both mathematical and procedural reasoning",
            inputs=[problem],
            expected_output="Identification of mathematical and procedural components",
            tools_required=["hybrid_analyzer", "component_separator"],
            dependencies=[]
        )
        coordination_steps.append(hybrid_analysis)
        step_counter += 1
        
        # Step 2: Coordinate execution
        coordination_step = ReasoningStep(
            step_id=f"hybrid_{step_counter}",
            step_type=StepType.REASONING,
            description="Coordinate mathematical and procedural reasoning components",
            inputs=["math_results", "procedural_results"],
            expected_output="Integrated solution combining both reasoning types",
            tools_required=["result_integrator", "hybrid_synthesizer"],
            dependencies=[math_plan.steps[-1].step_id, proc_plan.steps[-1].step_id]
        )
        coordination_steps.append(coordination_step)
        
        # Combine all steps
        all_steps = coordination_steps + math_plan.steps + proc_plan.steps
        
        # Create hybrid execution order
        execution_order = [
            hybrid_analysis.step_id,
            *math_plan.execution_order,
            *proc_plan.execution_order,
            coordination_step.step_id
        ]
        
        return DecompositionPlan(
            problem=problem,
            domain="hybrid",
            steps=all_steps,
            execution_order=execution_order,
            estimated_complexity=(math_plan.estimated_complexity + proc_plan.estimated_complexity) * 1.2,
            reasoning=f"Hybrid problem decomposed into {len(all_steps)} steps combining mathematical and procedural reasoning"
        )
    
    def _decompose_unknown_problem(self, problem: str, context: Optional[Dict] = None) -> DecompositionPlan:
        """Handle problems with unknown domain classification"""
        # Default to procedural approach with additional analysis
        steps = []
        
        # Enhanced analysis for unknown problems
        analysis_step = ReasoningStep(
            step_id="unknown_1",
            step_type=StepType.ANALYSIS,
            description="Deep analysis of unknown problem type",
            inputs=[problem],
            expected_output="Problem classification and approach recommendation",
            tools_required=["deep_analyzer", "pattern_matcher", "domain_classifier"],
            dependencies=[]
        )
        steps.append(analysis_step)
        
        # Adaptive reasoning step
        adaptive_step = ReasoningStep(
            step_id="unknown_2",
            step_type=StepType.REASONING,
            description="Apply adaptive reasoning based on problem analysis",
            inputs=["problem_analysis"],
            expected_output="Reasoning approach and preliminary answer",
            tools_required=["adaptive_reasoner", "fallback_solver"],
            dependencies=[analysis_step.step_id]
        )
        steps.append(adaptive_step)
        
        # Verification with multiple approaches
        verification_step = ReasoningStep(
            step_id="unknown_3",
            step_type=StepType.VERIFICATION,
            description="Verify result using multiple reasoning approaches",
            inputs=["preliminary_answer"],
            expected_output="Verified answer with confidence assessment",
            tools_required=["multi_verifier", "confidence_assessor"],
            dependencies=[adaptive_step.step_id]
        )
        steps.append(verification_step)
        
        execution_order = [step.step_id for step in steps]
        
        return DecompositionPlan(
            problem=problem,
            domain="unknown",
            steps=steps,
            execution_order=execution_order,
            estimated_complexity=0.8,  # High complexity due to uncertainty
            reasoning="Unknown problem type - using adaptive reasoning with multiple verification approaches"
        )

# Example usage
if __name__ == "__main__":
    decomposer = ProblemDecomposer()
    
    # Test mathematical problem
    math_problem = "A rectangle has length 15 meters and width 8 meters. Calculate its area and perimeter."
    math_plan = decomposer.decompose_problem(math_problem, "mathematical")
    
    print("Mathematical Problem Decomposition:")
    print(f"Problem: {math_plan.problem}")
    print(f"Steps: {len(math_plan.steps)}")
    for step in math_plan.steps:
        print(f"  {step.step_id}: {step.description} ({step.step_type.value})")
    
    # Test procedural problem
    proc_problem = "Which magazine was started first, Arthur's Magazine or First for Women?"
    proc_plan = decomposer.decompose_problem(proc_problem, "procedural")
    
    print(f"\nProcedural Problem Decomposition:")
    print(f"Problem: {proc_plan.problem}")
    print(f"Steps: {len(proc_plan.steps)}")
    for step in proc_plan.steps:
        print(f"  {step.step_id}: {step.description} ({step.step_type.value})")
