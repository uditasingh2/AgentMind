"""
Optimized LLM Integration - Fixes Complex Math and Domain Issues
Addresses the 2 key weaknesses: complex multi-step math and specialized domains
"""

import requests
import json
import time
import re
from typing import Dict, List, Optional, Any
from dataclasses import dataclass

class OptimizedMistralLLMEngine:
    """Optimized Mistral LLM Engine with advanced reasoning fixes"""
    
    def __init__(self, api_key: str, model: str = "mistral-small-latest", verbose: bool = True):
        self.api_key = api_key
        self.model = model
        self.verbose = verbose
        self.base_url = "https://api.mistral.ai/v1/chat/completions"
        
        if self.verbose:
            print(f"🔗 Connecting to Optimized Mistral API...")
            if self._test_connection():
                print(f"✅ Optimized Mistral API connected successfully")
            else:
                print(f"❌ Failed to connect to Mistral API")
    
    def _test_connection(self) -> bool:
        try:
            response = self._make_api_call("Test", max_tokens=5)
            return response is not None
        except:
            return False
    
    def _make_api_call(self, prompt: str, max_tokens: int = 1024, temperature: float = 0.1) -> Optional[str]:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens,
            "temperature": temperature
        }
        
        try:
            response = requests.post(self.base_url, headers=headers, json=data, timeout=30)
            if response.status_code == 200:
                return response.json()['choices'][0]['message']['content']
            return None
        except:
            return None
    
    def generate_response(self, system_prompt: str, user_prompt: str, 
                         max_tokens: int = 1024, temperature: float = 0.1) -> Optional[str]:
        full_prompt = f"{system_prompt}\n\n{user_prompt}"
        
        if self.verbose:
            print(f"🧠 Generating optimized response...")
        
        start_time = time.time()
        response = self._make_api_call(full_prompt, max_tokens, temperature)
        end_time = time.time()
        
        if self.verbose and response:
            print(f"✅ Optimized response in {end_time - start_time:.2f}s")
        
        return response

class OptimizedLLMReasoningEngine:
    """Optimized LLM Reasoning Engine with fixes for complex math and domains"""
    
    def __init__(self, api_key: str, model: str = "mistral-small-latest", verbose: bool = True):
        self.mistral_engine = OptimizedMistralLLMEngine(api_key, model, verbose)
        self.verbose = verbose
        
        # Optimized reasoning templates
        self.reasoning_templates = {
            'mathematical': self._get_optimized_math_template(),
            'complex_mathematical': self._get_complex_math_template(),
            'procedural': self._get_optimized_procedural_template(),
            'legal_domain': self._get_legal_domain_template(),
            'business_domain': self._get_business_domain_template(),
            'hybrid': self._get_optimized_hybrid_template(),
            'chain_of_thought': self._get_optimized_cot_template()
        }
        
        if self.verbose:
            print(f"🧠 Optimized LLM Reasoning Engine Ready")
    
    def reason(self, problem: str, context: Optional[Dict] = None, 
               mode: str = 'auto') -> Dict[str, Any]:
        """Optimized reasoning with advanced mode detection"""
        
        if mode == 'auto':
            mode = self._detect_optimized_reasoning_mode(problem, context)
        
        if self.verbose:
            print(f"🎯 Optimized Mode: {mode}")
        
        template = self.reasoning_templates.get(mode, self.reasoning_templates['chain_of_thought'])
        
        system_prompt = self._construct_optimized_system_prompt(template, mode)
        user_prompt = self._construct_optimized_user_prompt(problem, context, template)
        
        response = self.mistral_engine.generate_response(system_prompt, user_prompt, max_tokens=1024, temperature=0.1)
        
        if response is None:
            response = self._generate_optimized_fallback(problem, mode)
        
        result = self._parse_optimized_response(response, problem, mode)
        
        if self.verbose:
            print(f"✅ Optimized Reasoning Complete - Confidence: {result['confidence']:.2f}")
        
        return result
    
    def _detect_optimized_reasoning_mode(self, problem: str, context: Optional[Dict] = None) -> str:
        """Advanced mode detection with specialized domain recognition"""
        
        problem_lower = problem.lower()
        
        # Complex math indicators
        complex_math_indicators = [
            'investment', 'interest', 'compound', 'percentage of', '% of', 
            'probability', 'conditional', 'multiple steps', 'first.*then',
            'after.*years', 'annual', 'monthly', 'quarterly'
        ]
        complex_math_score = sum(1 for indicator in complex_math_indicators if indicator in problem_lower)
        
        # Legal domain indicators
        legal_indicators = [
            'court', 'legal', 'criminal', 'trial', 'convicted', 'lawsuit', 'attorney',
            'judge', 'case', 'defendant', 'plaintiff', 'verdict', 'sentence'
        ]
        legal_score = sum(1 for indicator in legal_indicators if indicator in problem_lower)
        
        # Business domain indicators
        business_indicators = [
            'business magnate', 'investor', 'ceo', 'company', 'corporation',
            'entrepreneur', 'founder', 'executive', 'businessman'
        ]
        business_score = sum(1 for indicator in business_indicators if indicator in problem_lower)
        
        # Standard math indicators
        math_indicators = [
            'calculate', 'compute', 'solve', 'find', 'total', 'cost', 'price',
            'dollars', '$', 'percent', '%', 'multiply', 'divide', 'add', 'subtract'
        ]
        math_score = sum(1 for indicator in math_indicators if indicator in problem_lower)
        
        # Procedural indicators
        proc_indicators = [
            'which', 'who', 'what', 'where', 'when', 'compare', 'first',
            'nationality', 'country', 'name', 'title', 'born', 'created'
        ]
        proc_score = sum(1 for indicator in proc_indicators if indicator in problem_lower)
        
        # Advanced mode selection
        if complex_math_score >= 2:
            return 'complex_mathematical'
        elif legal_score >= 2:
            return 'legal_domain'
        elif business_score >= 1:
            return 'business_domain'
        elif math_score >= 3:
            return 'mathematical'
        elif proc_score >= 2 or context:
            return 'procedural'
        elif math_score > 0 and proc_score > 0:
            return 'hybrid'
        else:
            return 'chain_of_thought'
    
    def _construct_optimized_system_prompt(self, template: Dict, mode: str) -> str:
        return f"""You are an expert AI specialized in {mode.replace('_', ' ')} problem solving.
Your goal is to provide the most accurate answer possible.

CRITICAL INSTRUCTIONS:
{template['instructions']}

RESPONSE FORMAT (MANDATORY):
{template['format']}

ACCURACY REQUIREMENTS:
- Show ALL work step by step
- Verify each calculation before proceeding
- For complex problems: break into smaller sub-problems
- For domain-specific questions: use precise terminology
- Always end with "FINAL_ANSWER: [exact answer]"

Focus on accuracy above all else."""
    
    def _construct_optimized_user_prompt(self, problem: str, context: Optional[Dict], template: Dict) -> str:
        prompt_parts = [template['prefix']]
        prompt_parts.append(f"PROBLEM: {problem}")
        
        if context:
            if 'supporting_facts' in context and context['supporting_facts']:
                prompt_parts.append(f"SUPPORTING FACTS: {context['supporting_facts']}")
            
            if 'context' in context and context['context']:
                context_str = self._format_optimized_context(context['context'])
                prompt_parts.append(f"CONTEXT:\n{context_str}")
        
        if template.get('examples'):
            prompt_parts.append("EXAMPLES:")
            prompt_parts.extend(template['examples'])
        
        prompt_parts.append(template['suffix'])
        return "\n\n".join(prompt_parts)
    
    def _format_optimized_context(self, context: Any) -> str:
        if isinstance(context, dict) and 'sentences' in context and 'title' in context:
            formatted = []
            titles = context['title']
            sentences = context['sentences']
            
            for i, (title, doc_sentences) in enumerate(zip(titles, sentences)):
                formatted.append(f"DOCUMENT {i+1}: {title}")
                for j, sentence in enumerate(doc_sentences[:6]):  # More context
                    formatted.append(f"  {j+1}. {sentence}")
            
            return "\n".join(formatted)
        return str(context)
    
    def _parse_optimized_response(self, response: str, problem: str, mode: str) -> Dict[str, Any]:
        # Enhanced answer extraction
        answer_patterns = [
            r'FINAL_ANSWER:\s*(.+?)(?:\n|$)',
            r'ANSWER:\s*(.+?)(?:\n|$)',
            r'RESULT:\s*(.+?)(?:\n|$)',
            r'CONCLUSION:\s*(.+?)(?:\n|$)'
        ]
        
        extracted_answer = "No answer found"
        for pattern in answer_patterns:
            match = re.search(pattern, response, re.IGNORECASE | re.MULTILINE)
            if match:
                extracted_answer = match.group(1).strip()
                extracted_answer = extracted_answer.replace('**', '').replace('*', '').strip()
                break
        
        # Advanced fallback extraction
        if extracted_answer == "No answer found":
            lines = [line.strip() for line in response.split('\n') if line.strip()]
            if lines:
                # For math problems, look for numbers
                if 'mathematical' in mode:
                    for line in reversed(lines):
                        if any(c.isdigit() for c in line) and len(line) < 50:
                            extracted_answer = line
                            break
                # For procedural, look for short factual answers
                else:
                    for line in reversed(lines):
                        if 5 < len(line) < 100 and not line.startswith(('STEP', 'ANALYSIS', 'REASONING')):
                            extracted_answer = line
                            break
                
                if extracted_answer == "No answer found" and lines:
                    extracted_answer = lines[-1]
        
        # Extract reasoning steps
        reasoning_steps = []
        step_patterns = [
            r'STEP \d+:\s*(.+?)(?=STEP \d+:|FINAL|$)',
            r'(\d+\.\s*.+?)(?=\d+\.|FINAL|$)',
            r'(CALCULATION:|VERIFICATION:|ANALYSIS:)\s*(.+?)(?=[A-Z]+:|FINAL|$)'
        ]
        
        for pattern in step_patterns:
            matches = re.findall(pattern, response, re.IGNORECASE | re.DOTALL)
            if matches:
                reasoning_steps.extend([match if isinstance(match, str) else ' '.join(match) for match in matches])
                break
        
        if not reasoning_steps:
            sentences = [s.strip() for s in response.split('.') if len(s.strip()) > 15]
            reasoning_steps = sentences[:6]
        
        confidence = self._calculate_optimized_confidence(response, extracted_answer, mode, problem)
        
        return {
            'raw_response': response,
            'extracted_answer': extracted_answer,
            'reasoning_steps': reasoning_steps,
            'confidence': confidence,
            'mode': mode,
            'execution_time': 0.1
        }
    
    def _calculate_optimized_confidence(self, response: str, answer: str, mode: str, problem: str) -> float:
        confidence = 0.65  # Higher base
        
        # Structure bonus
        if any(keyword in response.upper() for keyword in ['STEP', 'CALCULATION', 'VERIFICATION']):
            confidence += 0.15
        
        # Answer quality bonus
        if answer and answer != "No answer found":
            confidence += 0.1
        
        # Mode-specific bonuses
        if 'mathematical' in mode:
            if any(c.isdigit() for c in answer):
                confidence += 0.1
            if 'VERIFICATION:' in response.upper():
                confidence += 0.05
        elif 'domain' in mode:
            if len(answer.split()) > 1 and len(answer.split()) < 15:
                confidence += 0.1
        
        return min(0.95, confidence)
    
    def _generate_optimized_fallback(self, problem: str, mode: str) -> str:
        if 'mathematical' in mode:
            return "ANALYSIS: Mathematical problem requiring calculation.\nCALCULATION: Unable to complete due to API error.\nFINAL_ANSWER: Calculation error"
        else:
            return "ANALYSIS: Factual question requiring knowledge.\nREASONING: Unable to access information.\nFINAL_ANSWER: Information unavailable"
    
    # Optimized template methods
    def _get_optimized_math_template(self) -> Dict[str, Any]:
        return {
            'instructions': """
1. Read the problem carefully and identify all given numbers
2. Determine exactly what needs to be calculated
3. Choose the correct mathematical approach
4. Perform calculations step by step, showing ALL work
5. Verify each step before proceeding to the next
6. Double-check the final answer
            """.strip(),
            'format': """
ANALYSIS: [Problem type and approach]
GIVEN: [All numbers and information]
FIND: [What to calculate]
METHOD: [Mathematical approach]
CALCULATION: [Step-by-step work with verification]
VERIFICATION: [Check the answer]
FINAL_ANSWER: [Exact numerical result with units]
            """.strip(),
            'prefix': "I will solve this mathematical problem with complete accuracy.",
            'suffix': "Show all work and verify each step.",
            'examples': ["EXAMPLE: 15 × 8 = 120", "FINAL_ANSWER: 120 square meters"]
        }
    
    def _get_complex_math_template(self) -> Dict[str, Any]:
        return {
            'instructions': """
1. Break complex problems into smaller sub-problems
2. Solve each sub-problem separately
3. Track all variables and intermediate results
4. Verify each calculation before using in next step
5. For percentages: be extremely careful with order of operations
6. For multi-step problems: clearly label each step
            """.strip(),
            'format': """
PROBLEM BREAKDOWN: [Identify all sub-problems]
SUB-PROBLEM 1: [First calculation with verification]
SUB-PROBLEM 2: [Second calculation with verification]
[Continue for all sub-problems]
INTEGRATION: [Combine results]
VERIFICATION: [Check final answer makes sense]
FINAL_ANSWER: [Exact result]
            """.strip(),
            'prefix': "This is a complex mathematical problem requiring careful step-by-step solution.",
            'suffix': "Break it down and verify each step."
        }
    
    def _get_legal_domain_template(self) -> Dict[str, Any]:
        return {
            'instructions': """
1. Identify the specific legal context and terminology
2. Look for key legal terms, case names, and connections
3. Pay attention to exact names and titles
4. Consider the legal relationships between entities
5. Provide precise legal terminology in the answer
            """.strip(),
            'format': """
LEGAL CONTEXT: [Identify legal domain and key terms]
KEY ENTITIES: [People, cases, courts involved]
LEGAL CONNECTIONS: [How entities relate legally]
ANALYSIS: [Legal reasoning]
FINAL_ANSWER: [Precise legal answer]
            """.strip(),
            'prefix': "This is a legal domain question requiring precise terminology.",
            'suffix': "Focus on exact legal terms and connections."
        }
    
    def _get_business_domain_template(self) -> Dict[str, Any]:
        return {
            'instructions': """
1. Identify business entities, people, and relationships
2. Pay attention to exact names and titles
3. Consider business context and industry
4. Look for specific business terminology
5. Provide complete names when available
            """.strip(),
            'format': """
BUSINESS CONTEXT: [Industry and business domain]
KEY ENTITIES: [Companies, people, roles]
BUSINESS RELATIONSHIPS: [How entities connect]
ANALYSIS: [Business reasoning]
FINAL_ANSWER: [Complete and precise business answer]
            """.strip(),
            'prefix': "This is a business domain question requiring precise identification.",
            'suffix': "Focus on exact names and business relationships."
        }
    
    def _get_optimized_procedural_template(self) -> Dict[str, Any]:
        return {
            'instructions': """
1. Analyze what specific information is requested
2. Extract key facts from all provided context
3. Build logical connections between facts
4. Focus on precision and exactness
5. Provide specific, factual answers
            """.strip(),
            'format': """
QUESTION ANALYSIS: [What exactly is being asked]
KEY FACTS: [Most relevant information from context]
LOGICAL CONNECTIONS: [How facts relate to answer the question]
EVIDENCE: [Supporting information]
FINAL_ANSWER: [Specific, precise factual answer]
            """.strip(),
            'prefix': "I will analyze this question and provide a precise factual answer.",
            'suffix': "Focus on accuracy and precision."
        }
    
    def _get_optimized_hybrid_template(self) -> Dict[str, Any]:
        return {
            'instructions': """
1. Identify both mathematical and factual components
2. Handle each component with appropriate precision
3. Integrate results coherently
4. Verify all calculations and facts
            """.strip(),
            'format': """
COMPONENT ANALYSIS: [Mathematical and factual parts]
MATHEMATICAL SOLUTION: [Calculations with verification]
FACTUAL ANALYSIS: [Factual reasoning]
INTEGRATION: [Combine both components]
FINAL_ANSWER: [Complete integrated answer]
            """.strip(),
            'prefix': "This problem requires both mathematical and factual analysis.",
            'suffix': "Handle both components with precision."
        }
    
    def _get_optimized_cot_template(self) -> Dict[str, Any]:
        return {
            'instructions': """
1. Think through the problem systematically
2. Make reasoning explicit and detailed
3. Consider multiple approaches if needed
4. Arrive at a precise conclusion
            """.strip(),
            'format': """
SYSTEMATIC THINKING: [Step-by-step thought process]
REASONING: [Detailed logical analysis]
FINAL_ANSWER: [Precise conclusion]
            """.strip(),
            'prefix': "I will think through this problem systematically.",
            'suffix': "Provide detailed reasoning and precise answer."
        }

# Optimized integration
class OptimizedIntegratedLLMSystem:
    """Optimized integrated system with fixes for complex math and domains"""
    
    def __init__(self, api_key: str, model: str = "mistral-small-latest", verbose: bool = True):
        self.verbose = verbose
        self.llm_engine = OptimizedLLMReasoningEngine(api_key, model, verbose)
        
        # Import agentic components
        import sys
        import os
        sys.path.append(os.path.dirname(os.path.abspath(__file__)))
        
        try:
            from agents.domain_detector import DomainDetector
            self.domain_detector = DomainDetector()
        except ImportError:
            self.domain_detector = None
        
        self.problems_solved = 0
        self.llm_successes = 0
        
        if self.verbose:
            print("🚀 Optimized Integrated LLM System Ready")
            print("🧠 Core: Optimized Mistral API with Advanced Fixes")
            print("⚡ Fixes: Complex Math + Specialized Domains")
    
    def solve_problem(self, problem: str, context: Optional[Dict] = None) -> Dict[str, Any]:
        """Optimized problem solving with advanced fixes"""
        
        if self.verbose:
            print(f"\n🧠 Optimized Solving: {problem[:80]}...")
        
        start_time = time.time()
        
        # Domain detection
        domain = "unknown"
        if self.domain_detector:
            try:
                domain_analysis = self.domain_detector.detect_domain(problem, context)
                domain = domain_analysis.primary_domain.value
                if self.verbose:
                    print(f"🎯 Optimized Domain: {domain} ({domain_analysis.confidence:.2f})")
            except:
                domain = "unknown"
        
        # Use optimized reasoning
        result = self.llm_engine.reason(problem, context, 'auto')
        
        execution_time = time.time() - start_time
        self.problems_solved += 1
        
        if result['confidence'] > 0.7:
            self.llm_successes += 1
        
        final_result = {
            'problem': problem,
            'answer': result['extracted_answer'],
            'reasoning_trace': result['raw_response'],
            'confidence': result['confidence'],
            'domain': domain,
            'execution_time': execution_time,
            'reasoning_steps': result['reasoning_steps'],
            'mode': result['mode']
        }
        
        if self.verbose:
            print(f"✅ Optimized Solution in {execution_time:.2f}s - Confidence: {result['confidence']:.2f}")
        
        return final_result
    
    def get_performance_stats(self) -> Dict[str, Any]:
        success_rate = self.llm_successes / self.problems_solved if self.problems_solved > 0 else 0.0
        return {
            'problems_solved': self.problems_solved,
            'llm_success_rate': success_rate,
            'approach': 'Optimized LLM-Centric with Advanced Fixes'
        }

def create_optimized_llm_system(api_key: str, model: str = "mistral-small-latest", verbose: bool = True) -> OptimizedIntegratedLLMSystem:
    """Create optimized LLM system with advanced fixes"""
    return OptimizedIntegratedLLMSystem(api_key, model, verbose)

if __name__ == "__main__":
    # Import configuration
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from config import get_api_key
    
    API_KEY = get_api_key()
    
    print("🧪 Testing Optimized LLM Integration")
    print("=" * 60)
    
    system = create_optimized_llm_system(API_KEY, verbose=True)
    
    # Test the problematic cases
    test_problems = [
        "Calculate 30% of 40% of $1000 investment after 2 years with 5% annual interest.",
        "What is the full legal name of the American business magnate who founded Las Vegas Sands?",
        "If James has 500 Legos and uses half, then puts away all but 5 missing pieces, how many are in the box?"
    ]
    
    for i, problem in enumerate(test_problems, 1):
        print(f"\n🔬 Optimized Test {i}")
        result = system.solve_problem(problem)
        
        print(f"📊 Results:")
        print(f"   Answer: {result['answer']}")
        print(f"   Mode: {result['mode']}")
        print(f"   Confidence: {result['confidence']:.2f}")
        print(f"   Time: {result['execution_time']:.2f}s")
    
    stats = system.get_performance_stats()
    print(f"\n📈 Optimized Performance:")
    for key, value in stats.items():
        if isinstance(value, float):
            print(f"   {key}: {value:.3f}")
        else:
            print(f"   {key}: {value}")
