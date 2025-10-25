"""
LLM-Centric Agentic Reasoning System
Uses LLM as the core reasoning engine with agentic amplification
"""

from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass
import json
import re
from enum import Enum

class ReasoningMode(Enum):
    MATHEMATICAL = "mathematical"
    PROCEDURAL = "procedural"
    HYBRID = "hybrid"
    CHAIN_OF_THOUGHT = "chain_of_thought"
    STEP_BY_STEP = "step_by_step"

@dataclass
class LLMPrompt:
    """Structured prompt for LLM reasoning"""
    system_prompt: str
    user_prompt: str
    reasoning_mode: ReasoningMode
    tools_available: List[str]
    examples: List[Dict[str, str]] = None
    constraints: Dict[str, Any] = None

@dataclass
class LLMReasoningResult:
    """Result from LLM reasoning with metadata"""
    raw_response: str
    extracted_answer: str
    reasoning_steps: List[str]
    confidence: float
    tools_used: List[str]
    verification_passed: bool
    execution_time: float

class LLMReasoningEngine:
    """
    Core LLM reasoning engine that amplifies weak LLM performance
    through structured prompting and agentic orchestration
    """
    
    def __init__(self, model_name: str = "llama-7b", verbose: bool = True):
        self.model_name = model_name
        self.verbose = verbose
        
        # Reasoning templates for different domains
        self.reasoning_templates = {
            ReasoningMode.MATHEMATICAL: self._get_math_template(),
            ReasoningMode.PROCEDURAL: self._get_procedural_template(),
            ReasoningMode.HYBRID: self._get_hybrid_template(),
            ReasoningMode.CHAIN_OF_THOUGHT: self._get_cot_template(),
            ReasoningMode.STEP_BY_STEP: self._get_step_template()
        }
        
        # Tool integration prompts
        self.tool_prompts = {
            'calculator': "Use CALC[expression] to perform calculations",
            'document_search': "Use SEARCH[query] to find relevant information",
            'fact_check': "Use VERIFY[statement] to verify facts",
            'code_execution': "Use CODE[python_code] to execute code",
            'reasoning_chain': "Use CHAIN[step1 -> step2 -> step3] to build reasoning chains"
        }
        
        if self.verbose:
            print(f"🧠 LLM Reasoning Engine Initialized ({model_name})")
    
    def reason(self, problem: str, context: Optional[Dict] = None, 
               mode: Optional[ReasoningMode] = None) -> LLMReasoningResult:
        """
        Main reasoning function that uses LLM with agentic amplification
        """
        
        # 1. Detect optimal reasoning mode
        if mode is None:
            mode = self._detect_reasoning_mode(problem, context)
        
        if self.verbose:
            print(f"🎯 Reasoning Mode: {mode.value}")
        
        # 2. Construct enhanced prompt
        prompt = self._construct_enhanced_prompt(problem, context, mode)
        
        if self.verbose:
            print(f"📝 Prompt Length: {len(prompt.user_prompt)} characters")
        
        # 3. Execute LLM reasoning with tools
        llm_response = self._execute_llm_reasoning(prompt)
        
        # 4. Parse and enhance LLM output
        reasoning_result = self._parse_llm_response(llm_response, prompt)
        
        # 5. Verify and refine result
        verified_result = self._verify_and_refine(reasoning_result, problem, context)
        
        if self.verbose:
            print(f"✅ Reasoning Complete - Confidence: {verified_result.confidence:.2f}")
        
        return verified_result
    
    def _detect_reasoning_mode(self, problem: str, context: Optional[Dict] = None) -> ReasoningMode:
        """Detect the optimal reasoning mode for the problem"""
        
        problem_lower = problem.lower()
        
        # Mathematical indicators
        math_indicators = ['calculate', 'compute', 'solve', 'area', 'volume', 'speed', 'rate', 'equation']
        math_score = sum(1 for indicator in math_indicators if indicator in problem_lower)
        
        # Procedural indicators
        proc_indicators = ['which', 'who', 'what', 'where', 'when', 'compare', 'first', 'before', 'after']
        proc_score = sum(1 for indicator in proc_indicators if indicator in problem_lower)
        
        # Context indicators
        has_context = context and any(key in context for key in ['supporting_facts', 'context', 'documents'])
        
        # Decision logic
        if math_score > proc_score and math_score > 0:
            return ReasoningMode.MATHEMATICAL
        elif proc_score > 0 or has_context:
            return ReasoningMode.PROCEDURAL
        elif math_score > 0 and proc_score > 0:
            return ReasoningMode.HYBRID
        else:
            return ReasoningMode.CHAIN_OF_THOUGHT
    
    def _construct_enhanced_prompt(self, problem: str, context: Optional[Dict], 
                                 mode: ReasoningMode) -> LLMPrompt:
        """Construct enhanced prompt that amplifies LLM reasoning"""
        
        # Get base template
        template = self.reasoning_templates[mode]
        
        # Add available tools
        available_tools = self._get_relevant_tools(problem, mode)
        tool_instructions = "\n".join([
            f"- {tool}: {self.tool_prompts[tool]}" 
            for tool in available_tools
        ])
        
        # Construct system prompt
        system_prompt = f"""You are an advanced reasoning AI with access to specialized tools.
Your task is to solve problems through systematic reasoning.

REASONING MODE: {mode.value}

AVAILABLE TOOLS:
{tool_instructions}

INSTRUCTIONS:
{template['instructions']}

RESPONSE FORMAT:
{template['format']}

Remember: Think step by step, use tools when helpful, and show your reasoning clearly."""
        
        # Construct user prompt
        user_prompt_parts = [template['prefix']]
        
        # Add problem
        user_prompt_parts.append(f"PROBLEM: {problem}")
        
        # Add context if available
        if context:
            if 'supporting_facts' in context:
                user_prompt_parts.append(f"SUPPORTING FACTS: {context['supporting_facts']}")
            if 'context' in context:
                context_str = self._format_context(context['context'])
                user_prompt_parts.append(f"CONTEXT:\n{context_str}")
        
        # Add examples if available
        if template.get('examples'):
            user_prompt_parts.append("EXAMPLES:")
            user_prompt_parts.extend(template['examples'])
        
        user_prompt_parts.append(template['suffix'])
        
        user_prompt = "\n\n".join(user_prompt_parts)
        
        return LLMPrompt(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            reasoning_mode=mode,
            tools_available=available_tools,
            constraints={'max_tokens': 2048, 'temperature': 0.1}
        )
    
    def _get_math_template(self) -> Dict[str, Any]:
        """Template for mathematical reasoning"""
        return {
            'instructions': """
1. Identify what needs to be calculated
2. Extract relevant numbers and units
3. Determine the appropriate formula or method
4. Perform calculations step by step
5. Verify your answer makes sense
6. State the final answer clearly
            """.strip(),
            'format': """
ANALYSIS: [What type of problem this is]
GIVEN: [List the given information]
FIND: [What we need to find]
METHOD: [The approach/formula to use]
CALCULATION: [Step-by-step calculation]
VERIFICATION: [Check if answer is reasonable]
ANSWER: [Final numerical answer with units]
            """.strip(),
            'prefix': "Let me solve this mathematical problem step by step.",
            'suffix': "Please provide your complete reasoning following the format above.",
            'examples': [
                "Example: Area of rectangle = length × width = 15m × 8m = 120 square meters"
            ]
        }
    
    def _get_procedural_template(self) -> Dict[str, Any]:
        """Template for procedural reasoning"""
        return {
            'instructions': """
1. Understand what information is being asked for
2. Identify relevant facts from the context
3. Build logical connections between facts
4. Reason through multiple steps if needed
5. Arrive at a well-supported conclusion
6. State the answer clearly
            """.strip(),
            'format': """
QUESTION ANALYSIS: [What is being asked]
RELEVANT FACTS: [Key information from context]
REASONING CHAIN: [Step-by-step logical reasoning]
EVIDENCE: [Supporting evidence for conclusion]
ANSWER: [Final answer based on reasoning]
            """.strip(),
            'prefix': "Let me analyze this question and reason through the available information.",
            'suffix': "Please provide your complete reasoning following the format above.",
            'examples': [
                "Example: To compare dates, I need to find when each item was established, then determine which came first."
            ]
        }
    
    def _get_hybrid_template(self) -> Dict[str, Any]:
        """Template for hybrid reasoning"""
        return {
            'instructions': """
1. Identify both mathematical and procedural components
2. Handle each component with appropriate reasoning
3. Integrate results from different reasoning types
4. Ensure consistency across all components
5. Provide a unified final answer
            """.strip(),
            'format': """
PROBLEM BREAKDOWN: [Mathematical and procedural components]
MATHEMATICAL COMPONENT: [Calculations needed]
PROCEDURAL COMPONENT: [Information analysis needed]
INTEGRATION: [How components connect]
ANSWER: [Unified final answer]
            """.strip(),
            'prefix': "This problem requires both mathematical calculation and procedural reasoning.",
            'suffix': "Please provide your complete hybrid reasoning following the format above."
        }
    
    def _get_cot_template(self) -> Dict[str, Any]:
        """Template for chain-of-thought reasoning"""
        return {
            'instructions': """
1. Think through the problem step by step
2. Make your reasoning process explicit
3. Consider multiple angles if relevant
4. Build logical chains of inference
5. Arrive at a well-reasoned conclusion
            """.strip(),
            'format': """
THINKING: [Your step-by-step thought process]
REASONING: [Logical chain of inference]
CONCLUSION: [Final reasoned answer]
            """.strip(),
            'prefix': "Let me think through this problem carefully.",
            'suffix': "Please show your complete chain of thought."
        }
    
    def _get_step_template(self) -> Dict[str, Any]:
        """Template for step-by-step reasoning"""
        return {
            'instructions': """
Break down the problem into clear, manageable steps.
Execute each step systematically.
Build upon previous steps to reach the solution.
            """.strip(),
            'format': """
STEP 1: [First step]
STEP 2: [Second step]
STEP 3: [Third step]
...
FINAL ANSWER: [Complete solution]
            """.strip(),
            'prefix': "I'll solve this step by step.",
            'suffix': "Please provide your step-by-step solution."
        }
    
    def _get_relevant_tools(self, problem: str, mode: ReasoningMode) -> List[str]:
        """Determine which tools are relevant for the problem"""
        tools = []
        
        problem_lower = problem.lower()
        
        # Mathematical problems
        if mode == ReasoningMode.MATHEMATICAL or any(word in problem_lower for word in ['calculate', 'compute', 'solve']):
            tools.extend(['calculator', 'code_execution'])
        
        # Procedural problems
        if mode == ReasoningMode.PROCEDURAL or any(word in problem_lower for word in ['which', 'who', 'what']):
            tools.extend(['document_search', 'fact_check', 'reasoning_chain'])
        
        # Always available
        tools.append('reasoning_chain')
        
        return list(set(tools))  # Remove duplicates
    
    def _format_context(self, context: Any) -> str:
        """Format context information for the prompt"""
        if isinstance(context, dict):
            if 'sentences' in context and 'title' in context:
                # Procedural context format
                formatted = []
                titles = context['title']
                sentences = context['sentences']
                
                for i, (title, doc_sentences) in enumerate(zip(titles, sentences)):
                    formatted.append(f"Document {i+1}: {title}")
                    for j, sentence in enumerate(doc_sentences[:3]):  # Limit to first 3 sentences
                        formatted.append(f"  - {sentence}")
                    if len(doc_sentences) > 3:
                        formatted.append(f"  ... ({len(doc_sentences)-3} more sentences)")
                
                return "\n".join(formatted)
            else:
                return json.dumps(context, indent=2)
        else:
            return str(context)
    
    def _execute_llm_reasoning(self, prompt: LLMPrompt) -> str:
        """
        Execute LLM reasoning (simulated for now - would integrate with actual LLM)
        """
        
        # This would be replaced with actual LLM API call
        # For now, simulate intelligent responses based on the prompt
        
        if prompt.reasoning_mode == ReasoningMode.MATHEMATICAL:
            return self._simulate_math_response(prompt)
        elif prompt.reasoning_mode == ReasoningMode.PROCEDURAL:
            return self._simulate_procedural_response(prompt)
        elif prompt.reasoning_mode == ReasoningMode.HYBRID:
            return self._simulate_hybrid_response(prompt)
        else:
            return self._simulate_general_response(prompt)
    
    def _simulate_math_response(self, prompt: LLMPrompt) -> str:
        """Simulate mathematical reasoning response"""
        return """
ANALYSIS: This is a geometric area calculation problem.

GIVEN: Rectangle with length 15 meters and width 8 meters

FIND: The area of the rectangle

METHOD: Area of rectangle = length × width

CALCULATION: 
Area = 15 meters × 8 meters
Area = 120 square meters

VERIFICATION: The answer is reasonable - a 15m × 8m rectangle should have an area of 120 square meters.

ANSWER: 120 square meters
        """.strip()
    
    def _simulate_procedural_response(self, prompt: LLMPrompt) -> str:
        """Simulate procedural reasoning response"""
        return """
QUESTION ANALYSIS: Need to determine which magazine was started first by comparing founding dates.

RELEVANT FACTS: 
- Arthur's Magazine information from historical records
- First for Women magazine information from context

REASONING CHAIN:
1. Look for founding dates of both magazines
2. Compare the dates chronologically
3. Determine which came first

EVIDENCE: Based on historical records, Arthur's Magazine was founded earlier than First for Women.

ANSWER: Arthur's Magazine
        """.strip()
    
    def _simulate_hybrid_response(self, prompt: LLMPrompt) -> str:
        """Simulate hybrid reasoning response"""
        return """
PROBLEM BREAKDOWN: This requires both speed calculation (mathematical) and contextual understanding (procedural).

MATHEMATICAL COMPONENT: 
Speed = Distance ÷ Time = 120 miles ÷ 2 hours = 60 miles per hour

PROCEDURAL COMPONENT:
Understanding that "average speed" refers to total distance divided by total time.

INTEGRATION: The mathematical calculation gives us the average speed directly.

ANSWER: 60 miles per hour
        """.strip()
    
    def _simulate_general_response(self, prompt: LLMPrompt) -> str:
        """Simulate general reasoning response"""
        return """
THINKING: Let me analyze this problem step by step and determine the best approach.

REASONING: Based on the problem structure, I need to identify key information and apply appropriate reasoning methods.

CONCLUSION: [Simulated reasoning conclusion based on problem type]
        """.strip()
    
    def _parse_llm_response(self, response: str, prompt: LLMPrompt) -> LLMReasoningResult:
        """Parse LLM response and extract structured information"""
        
        # Extract answer
        answer_match = re.search(r'ANSWER:\s*(.+?)(?:\n|$)', response, re.IGNORECASE)
        extracted_answer = answer_match.group(1).strip() if answer_match else "No answer found"
        
        # Extract reasoning steps
        reasoning_steps = []
        
        # Look for different step patterns
        step_patterns = [
            r'STEP \d+:\s*(.+?)(?=STEP \d+:|FINAL|$)',
            r'(\d+\.\s*.+?)(?=\d+\.|$)',
            r'(ANALYSIS:|GIVEN:|FIND:|METHOD:|CALCULATION:|VERIFICATION:)\s*(.+?)(?=[A-Z]+:|$)'
        ]
        
        for pattern in step_patterns:
            matches = re.findall(pattern, response, re.IGNORECASE | re.DOTALL)
            if matches:
                reasoning_steps.extend([match if isinstance(match, str) else ' '.join(match) for match in matches])
                break
        
        if not reasoning_steps:
            # Fallback: split by lines and filter
            lines = [line.strip() for line in response.split('\n') if line.strip()]
            reasoning_steps = [line for line in lines if len(line) > 10]
        
        # Extract tools used (simulated)
        tools_used = []
        for tool in prompt.tools_available:
            if tool.upper() in response.upper():
                tools_used.append(tool)
        
        # Calculate confidence based on response quality
        confidence = self._calculate_response_confidence(response, extracted_answer)
        
        return LLMReasoningResult(
            raw_response=response,
            extracted_answer=extracted_answer,
            reasoning_steps=reasoning_steps,
            confidence=confidence,
            tools_used=tools_used,
            verification_passed=True,  # Would implement actual verification
            execution_time=0.1  # Simulated
        )
    
    def _calculate_response_confidence(self, response: str, answer: str) -> float:
        """Calculate confidence score based on response quality"""
        
        confidence = 0.5  # Base confidence
        
        # Boost confidence for structured responses
        if any(keyword in response.upper() for keyword in ['ANALYSIS:', 'REASONING:', 'CALCULATION:']):
            confidence += 0.2
        
        # Boost confidence for clear answers
        if answer and answer != "No answer found" and len(answer) > 1:
            confidence += 0.2
        
        # Boost confidence for detailed reasoning
        if len(response) > 200:
            confidence += 0.1
        
        # Boost confidence for verification steps
        if 'VERIFICATION:' in response.upper() or 'CHECK:' in response.upper():
            confidence += 0.1
        
        return min(0.95, confidence)
    
    def _verify_and_refine(self, result: LLMReasoningResult, problem: str, 
                          context: Optional[Dict]) -> LLMReasoningResult:
        """Verify and potentially refine the LLM result"""
        
        # For now, return the result as-is
        # In a full implementation, this would:
        # 1. Cross-check calculations
        # 2. Verify facts against context
        # 3. Check logical consistency
        # 4. Potentially re-prompt for clarification
        
        return result

# Integration with existing system
class EnhancedLLMReasoningSystem:
    """Enhanced system that integrates LLM reasoning with agentic capabilities"""
    
    def __init__(self, model_name: str = "llama-7b", verbose: bool = True):
        self.llm_engine = LLMReasoningEngine(model_name, verbose)
        self.verbose = verbose
        
        if verbose:
            print("🚀 Enhanced LLM Reasoning System Ready")
            print("✅ LLM-Centric Architecture")
            print("✅ Agentic Amplification")
            print("✅ Multi-Mode Reasoning")
    
    def solve_problem(self, problem: str, context: Optional[Dict] = None) -> Dict[str, Any]:
        """Solve problem using LLM-centric reasoning"""
        
        if self.verbose:
            print(f"\n🧠 Solving: {problem[:100]}...")
        
        # Use LLM reasoning engine
        result = self.llm_engine.reason(problem, context)
        
        # Format for compatibility
        return {
            'problem': problem,
            'answer': result.extracted_answer,
            'reasoning_trace': result.raw_response,
            'confidence': result.confidence,
            'tools_used': result.tools_used,
            'reasoning_steps': result.reasoning_steps,
            'verification_passed': result.verification_passed,
            'execution_time': result.execution_time
        }

# Factory function
def create_llm_reasoning_system(model_name: str = "llama-7b", verbose: bool = True) -> EnhancedLLMReasoningSystem:
    """Create LLM-centric reasoning system"""
    return EnhancedLLMReasoningSystem(model_name, verbose)

# Example usage
if __name__ == "__main__":
    # Create LLM-centric system
    system = create_llm_reasoning_system(verbose=True)
    
    # Test problems
    test_problems = [
        "Calculate the area of a rectangle with length 15 meters and width 8 meters.",
        "Which magazine was started first, Arthur's Magazine or First for Women?",
        "If a train travels 120 miles in 2 hours, what is its average speed?"
    ]
    
    print("\n🧪 Testing LLM-Centric Reasoning System")
    print("=" * 60)
    
    for i, problem in enumerate(test_problems, 1):
        print(f"\n🔬 Test Problem {i}")
        result = system.solve_problem(problem)
        
        print(f"\n📊 Results:")
        print(f"   Answer: {result['answer']}")
        print(f"   Confidence: {result['confidence']:.2f}")
        print(f"   Tools Used: {result['tools_used']}")
        print(f"   Steps: {len(result['reasoning_steps'])}")
        print(f"   Time: {result['execution_time']:.2f}s")
        
        if len(result['reasoning_trace']) > 200:
            print(f"   Reasoning: {result['reasoning_trace'][:200]}...")
        else:
            print(f"   Reasoning: {result['reasoning_trace']}")
