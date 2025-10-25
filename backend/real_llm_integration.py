"""
Real LLM Integration with Mistral API
Replaces simulation with actual Mistral API calls
"""
from config import get_api_key


import requests
import json
import time
import re
from typing import Dict, List, Optional, Any
from dataclasses import dataclass

class MistralLLMEngine:
    """Real Mistral LLM Engine for production use"""
    
    def __init__(self, api_key: str, model: str = "mistral-small-latest", verbose: bool = True):
        self.api_key = api_key
        self.model = model
        self.verbose = verbose
        self.base_url = "https://api.mistral.ai/v1/chat/completions"
        
        # Test API connection
        if self.verbose:
            print(f"🔗 Connecting to Mistral API...")
            if self._test_connection():
                print(f"✅ Mistral API connected successfully")
                print(f"🧠 Model: {model}")
            else:
                print(f"❌ Failed to connect to Mistral API")
    
    def _test_connection(self) -> bool:
        """Test API connection"""
        try:
            response = self._make_api_call("Test connection", max_tokens=10)
            return response is not None
        except Exception as e:
            if self.verbose:
                print(f"Connection test failed: {e}")
            return False
    
    def _make_api_call(self, prompt: str, max_tokens: int = 1024, temperature: float = 0.1) -> Optional[str]:
        """Make API call to Mistral"""
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": self.model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "max_tokens": max_tokens,
            "temperature": temperature
        }
        
        try:
            response = requests.post(self.base_url, headers=headers, json=data, timeout=30)
            
            if response.status_code == 200:
                result = response.json()
                return result['choices'][0]['message']['content']
            else:
                if self.verbose:
                    print(f"API Error {response.status_code}: {response.text}")
                return None
                
        except Exception as e:
            if self.verbose:
                print(f"API call failed: {e}")
            return None
    
    def generate_response(self, system_prompt: str, user_prompt: str, 
                         max_tokens: int = 1024, temperature: float = 0.1) -> Optional[str]:
        """Generate response using Mistral API"""
        
        # Combine system and user prompts
        full_prompt = f"{system_prompt}\n\n{user_prompt}"
        
        if self.verbose:
            print(f"🧠 Generating response... (tokens: {max_tokens}, temp: {temperature})")
        
        start_time = time.time()
        response = self._make_api_call(full_prompt, max_tokens, temperature)
        end_time = time.time()
        
        if self.verbose and response:
            print(f"✅ Response generated in {end_time - start_time:.2f}s")
            print(f"📝 Response length: {len(response)} characters")
        
        return response

class RealLLMReasoningEngine:
    """Real LLM Reasoning Engine using Mistral API"""
    
    def __init__(self, api_key: str, model: str = "mistral-small-latest", verbose: bool = True):
        self.mistral_engine = MistralLLMEngine(api_key, model, verbose)
        self.verbose = verbose
        
        # Reasoning templates (same as before but for real LLM)
        self.reasoning_templates = {
            'mathematical': self._get_math_template(),
            'procedural': self._get_procedural_template(),
            'hybrid': self._get_hybrid_template(),
            'chain_of_thought': self._get_cot_template(),
            'step_by_step': self._get_step_template()
        }
        
        if self.verbose:
            print(f"🧠 Real LLM Reasoning Engine Ready")
    
    def reason(self, problem: str, context: Optional[Dict] = None, 
               mode: str = 'auto') -> Dict[str, Any]:
        """Main reasoning function using real Mistral LLM"""
        
        # Auto-detect mode if needed
        if mode == 'auto':
            mode = self._detect_reasoning_mode(problem, context)
        
        if self.verbose:
            print(f"🎯 Reasoning Mode: {mode}")
        
        # Get appropriate template
        template = self.reasoning_templates.get(mode, self.reasoning_templates['chain_of_thought'])
        
        # Construct prompts
        system_prompt = self._construct_system_prompt(template, mode)
        user_prompt = self._construct_user_prompt(problem, context, template)
        
        # Generate response using real LLM
        response = self.mistral_engine.generate_response(
            system_prompt, user_prompt, max_tokens=1024, temperature=0.1
        )
        
        if response is None:
            # Fallback response
            response = f"Unable to generate response for: {problem[:100]}..."
        
        # Parse response
        result = self._parse_llm_response(response, problem, mode)
        
        if self.verbose:
            print(f"✅ Reasoning Complete - Confidence: {result['confidence']:.2f}")
        
        return result
    
    def _detect_reasoning_mode(self, problem: str, context: Optional[Dict] = None) -> str:
        """Detect optimal reasoning mode"""
        
        problem_lower = problem.lower()
        
        # Mathematical indicators
        math_indicators = ['calculate', 'compute', 'solve', 'area', 'volume', 'speed', 'rate', 'equation', 'percent', 'multiply', 'divide']
        math_score = sum(1 for indicator in math_indicators if indicator in problem_lower)
        
        # Procedural indicators
        proc_indicators = ['which', 'who', 'what', 'where', 'when', 'compare', 'first', 'before', 'after']
        proc_score = sum(1 for indicator in proc_indicators if indicator in problem_lower)
        
        # Context indicators
        has_context = context and any(key in context for key in ['supporting_facts', 'context', 'documents'])
        
        # Decision logic
        if math_score > proc_score and math_score > 0:
            return 'mathematical'
        elif proc_score > 0 or has_context:
            return 'procedural'
        elif math_score > 0 and proc_score > 0:
            return 'hybrid'
        else:
            return 'chain_of_thought'
    
    def _construct_system_prompt(self, template: Dict, mode: str) -> str:
        """Construct system prompt for Mistral"""
        
        return f"""You are an advanced reasoning AI specialized in {mode} problem solving.

INSTRUCTIONS:
{template['instructions']}

RESPONSE FORMAT:
{template['format']}

IMPORTANT:
- Think step by step
- Show your reasoning clearly
- Provide a definitive answer
- Be precise and accurate
- Use the specified format"""
    
    def _construct_user_prompt(self, problem: str, context: Optional[Dict], template: Dict) -> str:
        """Construct user prompt"""
        
        prompt_parts = [template['prefix']]
        
        # Add problem
        prompt_parts.append(f"PROBLEM: {problem}")
        
        # Add context if available
        if context:
            if 'supporting_facts' in context and context['supporting_facts']:
                prompt_parts.append(f"SUPPORTING FACTS: {context['supporting_facts']}")
            
            if 'context' in context and context['context']:
                context_str = self._format_context(context['context'])
                prompt_parts.append(f"CONTEXT:\n{context_str}")
        
        # Add examples if available
        if template.get('examples'):
            prompt_parts.append("EXAMPLES:")
            prompt_parts.extend(template['examples'])
        
        prompt_parts.append(template['suffix'])
        
        return "\n\n".join(prompt_parts)
    
    def _format_context(self, context: Any) -> str:
        """Format context for prompt"""
        if isinstance(context, dict):
            if 'sentences' in context and 'title' in context:
                formatted = []
                titles = context['title']
                sentences = context['sentences']
                
                for i, (title, doc_sentences) in enumerate(zip(titles, sentences)):
                    formatted.append(f"Document {i+1}: {title}")
                    for j, sentence in enumerate(doc_sentences[:3]):
                        formatted.append(f"  - {sentence}")
                    if len(doc_sentences) > 3:
                        formatted.append(f"  ... ({len(doc_sentences)-3} more sentences)")
                
                return "\n".join(formatted)
            else:
                return json.dumps(context, indent=2)
        else:
            return str(context)
    
    def _parse_llm_response(self, response: str, problem: str, mode: str) -> Dict[str, Any]:
        """Parse LLM response and extract information"""
        
        # Extract answer
        answer_patterns = [
            r'ANSWER:\s*(.+?)(?:\n|$)',
            r'FINAL ANSWER:\s*(.+?)(?:\n|$)',
            r'CONCLUSION:\s*(.+?)(?:\n|$)'
        ]
        
        extracted_answer = "No answer found"
        for pattern in answer_patterns:
            match = re.search(pattern, response, re.IGNORECASE)
            if match:
                extracted_answer = match.group(1).strip()
                break
        
        # Extract reasoning steps
        reasoning_steps = []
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
            lines = [line.strip() for line in response.split('\n') if line.strip()]
            reasoning_steps = [line for line in lines if len(line) > 10]
        
        # Calculate confidence based on response quality
        confidence = self._calculate_confidence(response, extracted_answer, mode)
        
        return {
            'raw_response': response,
            'extracted_answer': extracted_answer,
            'reasoning_steps': reasoning_steps,
            'confidence': confidence,
            'mode': mode,
            'execution_time': 0.1  # Will be measured by caller
        }
    
    def _calculate_confidence(self, response: str, answer: str, mode: str) -> float:
        """Calculate confidence based on response quality"""
        
        confidence = 0.5  # Base confidence
        
        # Boost for structured responses
        if any(keyword in response.upper() for keyword in ['ANALYSIS:', 'REASONING:', 'CALCULATION:']):
            confidence += 0.2
        
        # Boost for clear answers
        if answer and answer != "No answer found" and len(answer) > 1:
            confidence += 0.2
        
        # Boost for detailed reasoning
        if len(response) > 200:
            confidence += 0.1
        
        # Boost for verification
        if 'VERIFICATION:' in response.upper() or 'CHECK:' in response.upper():
            confidence += 0.1
        
        # Mode-specific boosts
        if mode == 'mathematical' and any(c.isdigit() for c in answer):
            confidence += 0.1
        elif mode == 'procedural' and len(answer.split()) > 1:
            confidence += 0.1
        
        return min(0.95, confidence)
    
    # Template methods (same as before)
    def _get_math_template(self) -> Dict[str, Any]:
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
            'examples': ["Example: Area of rectangle = length × width = 15m × 8m = 120 square meters"]
        }
    
    def _get_procedural_template(self) -> Dict[str, Any]:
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
            'examples': ["Example: To compare dates, I need to find when each item was established, then determine which came first."]
        }
    
    def _get_hybrid_template(self) -> Dict[str, Any]:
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

# Integration with existing system
class RealIntegratedLLMSystem:
    """Real integrated system using Mistral API"""
    
    def __init__(self, api_key: str, model: str = "mistral-small-latest", verbose: bool = True):
        self.verbose = verbose
        
        # Real LLM reasoning engine
        self.llm_engine = RealLLMReasoningEngine(api_key, model, verbose)
        
        # Import agentic components
        import sys
        import os
        sys.path.append(os.path.dirname(os.path.abspath(__file__)))
        
        try:
            from agents.domain_detector import DomainDetector
            from agents.problem_decomposer import ProblemDecomposer
            from agents.framework_innovator import FrameworkInnovator
            
            self.domain_detector = DomainDetector()
            self.problem_decomposer = ProblemDecomposer()
            self.framework_innovator = FrameworkInnovator()
            
        except ImportError as e:
            if verbose:
                print(f"⚠️ Agentic components not available: {e}")
            self.domain_detector = None
            self.problem_decomposer = None
            self.framework_innovator = None
        
        # Performance tracking
        self.problems_solved = 0
        self.llm_successes = 0
        
        if self.verbose:
            print("🚀 Real Integrated LLM System Ready")
            print("🧠 Core: Mistral API")
            print("⚡ Enhancement: Agentic Amplification")
    
    def solve_problem(self, problem: str, context: Optional[Dict] = None) -> Dict[str, Any]:
        """Solve problem using real Mistral LLM"""
        
        if self.verbose:
            print(f"\n🧠 Solving: {problem[:80]}...")
        
        start_time = time.time()
        
        # Domain detection (if available)
        domain = "unknown"
        if self.domain_detector:
            try:
                domain_analysis = self.domain_detector.detect_domain(problem, context)
                domain = domain_analysis.primary_domain.value
                if self.verbose:
                    print(f"🎯 Domain: {domain} ({domain_analysis.confidence:.2f})")
            except:
                domain = "unknown"
        
        # Use real LLM reasoning
        result = self.llm_engine.reason(problem, context, 'auto')
        
        execution_time = time.time() - start_time
        self.problems_solved += 1
        
        if result['confidence'] > 0.7:
            self.llm_successes += 1
        
        # Format result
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
            print(f"✅ Solved in {execution_time:.2f}s - Confidence: {result['confidence']:.2f}")
        
        return final_result
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """Get system performance statistics"""
        
        success_rate = self.llm_successes / self.problems_solved if self.problems_solved > 0 else 0.0
        
        return {
            'problems_solved': self.problems_solved,
            'llm_success_rate': success_rate,
            'approach': 'Real LLM-Centric with Mistral API'
        }

# Factory function
def create_real_llm_system(api_key: str, model: str = "mistral-small-latest", verbose: bool = True) -> RealIntegratedLLMSystem:
    """Create real LLM system with Mistral API"""
    return RealIntegratedLLMSystem(api_key, model, verbose)

# Test function
if __name__ == "__main__":
    # Test with provided API key
    API_KEY = get_api_key()
    
    print("🧪 Testing Real Mistral LLM Integration")
    print("=" * 60)
    
    # Create system
    system = create_real_llm_system(API_KEY, verbose=True)
    
    # Test problems
    test_problems = [
        "Calculate the area of a rectangle with length 15 meters and width 8 meters.",
        "Which magazine was started first, Arthur's Magazine or First for Women?",
        "If a train travels 120 miles in 2 hours, what is its average speed?"
    ]
    
    for i, problem in enumerate(test_problems, 1):
        print(f"\n🔬 Test {i}")
        result = system.solve_problem(problem)
        
        print(f"📊 Results:")
        print(f"   Answer: {result['answer']}")
        print(f"   Domain: {result['domain']}")
        print(f"   Confidence: {result['confidence']:.2f}")
        print(f"   Time: {result['execution_time']:.2f}s")
        print(f"   Mode: {result['mode']}")
    
    # Performance stats
    stats = system.get_performance_stats()
    print(f"\n📈 Performance:")
    for key, value in stats.items():
        if isinstance(value, float):
            print(f"   {key}: {value:.3f}")
        else:
            print(f"   {key}: {value}")
