"""
CSV Input/Output Handler for Multi-Domain Reasoning System
Handles training data processing and output generation in required format
"""

import pandas as pd
import json
import ast
from typing import Dict, List, Any, Optional
from dataclasses import dataclass

@dataclass
class ProblemInput:
    """Standardized input format for both domains"""
    id: Optional[str] = None
    question: str = ""
    answer: Optional[str] = None  # For training data
    type: Optional[str] = None  # For procedural: bridge/comparison
    level: Optional[str] = None  # For procedural: easy/medium/hard
    supporting_facts: Optional[Dict] = None  # For procedural
    context: Optional[Dict] = None  # For procedural

@dataclass
class PredictionOutput:
    """Standardized output format"""
    id: Optional[str] = None
    question: str = ""
    predicted_answer: str = ""
    confidence: float = 0.0
    reasoning_trace: str = ""
    domain: str = ""  # "math" or "procedural"

class CSVHandler:
    """Handles CSV input/output for the reasoning system"""
    
    def __init__(self):
        self.math_data = None
        self.procedural_data = None
        
    def load_training_data(self, math_path: str, procedural_path: str) -> Dict[str, pd.DataFrame]:
        """Load both training datasets"""
        print("Loading training data...")
        
        # Load math dataset
        self.math_data = pd.read_csv(math_path)
        print(f"Math dataset: {len(self.math_data)} examples")
        
        # Load procedural dataset  
        self.procedural_data = pd.read_csv(procedural_path)
        print(f"Procedural dataset: {len(self.procedural_data)} examples")
        
        return {
            'math': self.math_data,
            'procedural': self.procedural_data
        }
    
    def load_test_data(self, test_path: str) -> List[ProblemInput]:
        """Load test data and convert to standardized format"""
        test_df = pd.read_csv(test_path)
        problems = []
        
        for _, row in test_df.iterrows():
            # Detect domain based on columns
            if self._is_math_problem(row):
                problem = ProblemInput(
                    id=row.get('id', None),
                    question=row['question']
                )
            else:
                # Procedural problem
                problem = ProblemInput(
                    id=row.get('id', None),
                    question=row['question'],
                    type=row.get('type', None),
                    level=row.get('level', None),
                    supporting_facts=self._parse_json_field(row.get('supporting_facts', None)),
                    context=self._parse_json_field(row.get('context', None))
                )
            
            problems.append(problem)
        
        return problems
    
    def _is_math_problem(self, row: pd.Series) -> bool:
        """Detect if a problem is from math domain"""
        # Math problems typically don't have type, level, supporting_facts, context
        math_indicators = [
            'supporting_facts' not in row or pd.isna(row.get('supporting_facts')),
            'context' not in row or pd.isna(row.get('context')),
            'type' not in row or pd.isna(row.get('type')),
            'level' not in row or pd.isna(row.get('level'))
        ]
        return sum(math_indicators) >= 3
    
    def _parse_json_field(self, field: Any) -> Optional[Dict]:
        """Parse JSON string fields safely"""
        if pd.isna(field) or field is None:
            return None
        
        if isinstance(field, str):
            try:
                return ast.literal_eval(field)
            except:
                try:
                    return json.loads(field)
                except:
                    return None
        
        return field
    
    def save_predictions(self, predictions: List[PredictionOutput], output_path: str = "output.csv"):
        """Save predictions in required CSV format"""
        
        # Convert predictions to DataFrame
        output_data = []
        for pred in predictions:
            output_data.append({
                'id': pred.id,
                'question': pred.question,
                'predicted_answer': pred.predicted_answer,
                'confidence': pred.confidence,
                'reasoning_trace': pred.reasoning_trace,
                'domain': pred.domain
            })
        
        output_df = pd.DataFrame(output_data)
        
        # Save to CSV
        output_df.to_csv(output_path, index=False)
        print(f"Predictions saved to {output_path}")
        print(f"Total predictions: {len(predictions)}")
        
        return output_df
    
    def get_training_examples(self, domain: str = "both", limit: Optional[int] = None) -> List[ProblemInput]:
        """Get training examples in standardized format"""
        examples = []
        
        if domain in ["math", "both"] and self.math_data is not None:
            math_examples = self._convert_math_to_standard(self.math_data, limit)
            examples.extend(math_examples)
        
        if domain in ["procedural", "both"] and self.procedural_data is not None:
            proc_examples = self._convert_procedural_to_standard(self.procedural_data, limit)
            examples.extend(proc_examples)
        
        return examples
    
    def _convert_math_to_standard(self, df: pd.DataFrame, limit: Optional[int] = None) -> List[ProblemInput]:
        """Convert math dataset to standard format"""
        examples = []
        data = df.head(limit) if limit else df
        
        for i, row in data.iterrows():
            example = ProblemInput(
                id=f"math_{i}",
                question=row['question'],
                answer=row['answer']
            )
            examples.append(example)
        
        return examples
    
    def _convert_procedural_to_standard(self, df: pd.DataFrame, limit: Optional[int] = None) -> List[ProblemInput]:
        """Convert procedural dataset to standard format"""
        examples = []
        data = df.head(limit) if limit else df
        
        for _, row in data.iterrows():
            example = ProblemInput(
                id=row['id'],
                question=row['question'],
                answer=row['answer'],
                type=row['type'],
                level=row['level'],
                supporting_facts=self._parse_json_field(row['supporting_facts']),
                context=self._parse_json_field(row['context'])
            )
            examples.append(example)
        
        return examples
    
    def analyze_output_format(self, sample_output_path: str):
        """Analyze the required output format from sample file"""
        try:
            sample_df = pd.read_csv(sample_output_path)
            print("Required output format:")
            print(f"Columns: {sample_df.columns.tolist()}")
            print(f"Sample shape: {sample_df.shape}")
            print("\nSample rows:")
            print(sample_df.head())
            return sample_df.columns.tolist()
        except Exception as e:
            print(f"Could not analyze output format: {e}")
            return None

# Example usage
if __name__ == "__main__":
    handler = CSVHandler()
    
    # Load training data
    training_data = handler.load_training_data(
        "dataset 2/train_math.csv",
        "dataset 2/train_procedural.csv"
    )
    
    # Get sample training examples
    examples = handler.get_training_examples(limit=5)
    
    print(f"\nSample training examples: {len(examples)}")
    for i, example in enumerate(examples[:2]):
        print(f"\nExample {i+1}:")
        print(f"Domain: {'Math' if example.type is None else 'Procedural'}")
        print(f"Question: {example.question[:100]}...")
        if example.answer:
            print(f"Answer: {example.answer[:50]}...")
    
    # Example prediction output
    sample_predictions = [
        PredictionOutput(
            id="test_1",
            question="Sample math question",
            predicted_answer="42",
            confidence=0.95,
            reasoning_trace="Step 1: ... Step 2: ...",
            domain="math"
        )
    ]
    
    # Save sample output
    handler.save_predictions(sample_predictions, "sample_output.csv")
