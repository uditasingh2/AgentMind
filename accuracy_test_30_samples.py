"""
Accuracy Test - Random 30 Samples from 100k Dataset
Tests system accuracy on random samples and calculates accuracy score
"""
from config import get_api_key


import pandas as pd
import sys
import os
import time
import ast
import random
import re
from typing import Dict, List, Any

# Add paths
sys.path.append('backend')

from backend.real_llm_integration import create_real_llm_system
from csv_handler import CSVHandler, PredictionOutput

def calculate_accuracy(predicted: str, expected: str, problem_type: str = "unknown") -> bool:
    """Calculate if prediction matches expected answer"""
    
    # Clean both answers
    pred_clean = predicted.strip().lower()
    exp_clean = expected.strip().lower()
    
    # Direct match
    if pred_clean == exp_clean:
        return True
    
    # For math problems, extract numbers
    if any(c.isdigit() for c in expected):
        # Extract all numbers from both
        pred_numbers = re.findall(r'\d+\.?\d*', predicted)
        exp_numbers = re.findall(r'\d+\.?\d*', expected)
        
        # Check if key numbers match
        if pred_numbers and exp_numbers:
            # Check if the final answer number is in prediction
            try:
                exp_final = float(exp_numbers[-1])  # Last number is usually the answer
                for pred_num in pred_numbers:
                    if abs(float(pred_num) - exp_final) < 0.01:  # Allow small floating point errors
                        return True
            except:
                pass
    
    # For procedural problems, check key terms
    if problem_type == "procedural":
        # Split expected answer into key terms
        exp_terms = set(exp_clean.split())
        pred_terms = set(pred_clean.split())
        
        # Check if most key terms are present
        if len(exp_terms) > 0:
            overlap = len(exp_terms.intersection(pred_terms))
            if overlap / len(exp_terms) >= 0.5:  # 50% term overlap
                return True
    
    # Check if expected answer is contained in prediction
    if exp_clean in pred_clean or pred_clean in exp_clean:
        return True
    
    return False

def accuracy_test_30_samples():
    """Test accuracy on random 30 samples from 100k dataset"""
    
    print("🎯 ACCURACY TEST - RANDOM 30 SAMPLES FROM 100K DATASET")
    print("=" * 70)
    
    # API Configuration
    API_KEY = get_api_key()
    MODEL = "mistral-small-latest"
    
    # Initialize system
    print("\n🧠 Initializing System...")
    system = create_real_llm_system(API_KEY, MODEL, verbose=False)
    csv_handler = CSVHandler()
    
    # Load datasets
    print("\n📊 Loading 100K Dataset...")
    try:
        math_df = pd.read_csv('dataset 2/train_math.csv')
        procedural_df = pd.read_csv('dataset 2/train_procedural.csv')
        
        total_samples = len(math_df) + len(procedural_df)
        print(f"✅ Math dataset: {len(math_df)} examples")
        print(f"✅ Procedural dataset: {len(procedural_df)} examples")
        print(f"✅ Total dataset: {total_samples} examples")
        
    except Exception as e:
        print(f"❌ Error loading datasets: {e}")
        return False
    
    # Randomly select 30 samples (15 math + 15 procedural)
    print(f"\n🎲 Randomly Selecting 30 Samples...")
    
    # Set random seed for reproducibility
    random.seed(42)
    
    # Select 15 random math samples
    math_indices = random.sample(range(len(math_df)), 15)
    math_samples = [(i, math_df.iloc[i], 'math') for i in math_indices]
    
    # Select 15 random procedural samples
    proc_indices = random.sample(range(len(procedural_df)), 15)
    proc_samples = [(i, procedural_df.iloc[i], 'procedural') for i in proc_indices]
    
    # Combine all samples
    all_samples = math_samples + proc_samples
    random.shuffle(all_samples)  # Shuffle the order
    
    print(f"✅ Selected 15 math + 15 procedural = 30 total samples")
    print(f"📋 Math indices: {sorted(math_indices)[:5]}... (showing first 5)")
    print(f"📋 Procedural indices: {sorted(proc_indices)[:5]}... (showing first 5)")
    
    # Test all 30 samples
    print(f"\n🧪 TESTING 30 RANDOM SAMPLES")
    print("-" * 50)
    
    results = []
    correct_predictions = 0
    total_time = 0
    
    for i, (original_idx, sample, sample_type) in enumerate(all_samples, 1):
        question = sample['question']
        expected = sample['answer']
        
        print(f"\n📝 Sample {i}/30 ({sample_type.upper()}):")
        print(f"Index: {original_idx}")
        print(f"Question: {question[:80]}...")
        print(f"Expected: {expected[:50]}...")
        
        # Parse context for procedural problems
        context = None
        if sample_type == 'procedural':
            try:
                if pd.notna(sample.get('supporting_facts')):
                    supporting_facts = ast.literal_eval(sample['supporting_facts'])
                    context_data = ast.literal_eval(sample['context']) if pd.notna(sample.get('context')) else None
                    context = {
                        'supporting_facts': supporting_facts,
                        'context': context_data
                    }
            except:
                context = None
        
        try:
            # Get prediction from system
            start_time = time.time()
            result = system.solve_problem(question, context)
            exec_time = time.time() - start_time
            total_time += exec_time
            
            predicted = result['answer']
            confidence = result['confidence']
            domain = result['domain']
            
            print(f"Predicted: {predicted[:50]}...")
            print(f"Domain: {domain} | Confidence: {confidence:.2f} | Time: {exec_time:.1f}s")
            
            # Calculate accuracy
            is_correct = calculate_accuracy(predicted, expected, sample_type)
            if is_correct:
                correct_predictions += 1
            
            accuracy_symbol = "✅" if is_correct else "❌"
            print(f"Accuracy: {accuracy_symbol} {'CORRECT' if is_correct else 'INCORRECT'}")
            
            results.append({
                'sample_idx': i,
                'original_idx': original_idx,
                'type': sample_type,
                'question': question[:100],
                'expected': expected[:100],
                'predicted': predicted[:100],
                'correct': is_correct,
                'confidence': confidence,
                'domain': domain,
                'time': exec_time
            })
            
        except Exception as e:
            print(f"❌ Error: {e}")
            results.append({
                'sample_idx': i,
                'original_idx': original_idx,
                'type': sample_type,
                'question': question[:100],
                'expected': expected[:100],
                'predicted': 'ERROR',
                'correct': False,
                'confidence': 0.0,
                'domain': 'error',
                'time': 0.0
            })
    
    # Calculate final accuracy
    print(f"\n📊 ACCURACY ANALYSIS")
    print("-" * 50)
    
    accuracy_score = (correct_predictions / 30) * 100
    avg_time = total_time / 30
    
    # Breakdown by type
    math_results = [r for r in results if r['type'] == 'math']
    proc_results = [r for r in results if r['type'] == 'procedural']
    
    math_correct = sum(1 for r in math_results if r['correct'])
    proc_correct = sum(1 for r in proc_results if r['correct'])
    
    math_accuracy = (math_correct / 15) * 100
    proc_accuracy = (proc_correct / 15) * 100
    
    print(f"🎯 OVERALL ACCURACY: {accuracy_score:.1f}% ({correct_predictions}/30)")
    print(f"🔢 Math Accuracy: {math_accuracy:.1f}% ({math_correct}/15)")
    print(f"🧠 Procedural Accuracy: {proc_accuracy:.1f}% ({proc_correct}/15)")
    print(f"⏱️ Average Time: {avg_time:.2f}s per problem")
    print(f"🎯 Average Confidence: {sum(r['confidence'] for r in results) / 30:.2f}")
    
    # Show correct vs incorrect breakdown
    print(f"\n📋 DETAILED BREAKDOWN:")
    print(f"   Correct Predictions: {correct_predictions}")
    print(f"   Incorrect Predictions: {30 - correct_predictions}")
    print(f"   Success Rate: {accuracy_score:.1f}%")
    
    # Show some examples
    print(f"\n✅ CORRECT EXAMPLES (showing first 3):")
    correct_examples = [r for r in results if r['correct']][:3]
    for i, ex in enumerate(correct_examples, 1):
        print(f"   {i}. Q: {ex['question'][:60]}...")
        print(f"      Expected: {ex['expected'][:40]}...")
        print(f"      Predicted: {ex['predicted'][:40]}...")
        print(f"      Type: {ex['type']} | Confidence: {ex['confidence']:.2f}")
    
    print(f"\n❌ INCORRECT EXAMPLES (showing first 3):")
    incorrect_examples = [r for r in results if not r['correct']][:3]
    for i, ex in enumerate(incorrect_examples, 1):
        print(f"   {i}. Q: {ex['question'][:60]}...")
        print(f"      Expected: {ex['expected'][:40]}...")
        print(f"      Predicted: {ex['predicted'][:40]}...")
        print(f"      Type: {ex['type']} | Confidence: {ex['confidence']:.2f}")
    
    # Generate CSV output
    print(f"\n📄 GENERATING ACCURACY TEST CSV")
    print("-" * 50)
    
    try:
        predictions = []
        
        for result in results:
            if result['predicted'] != 'ERROR':
                prediction = PredictionOutput(
                    id=f"accuracy_test_{result['sample_idx']}",
                    question=result['question'],
                    predicted_answer=result['predicted'],
                    confidence=result['confidence'],
                    reasoning_trace=f"Accuracy test: {result['type']} problem, {'correct' if result['correct'] else 'incorrect'} prediction",
                    domain=result['domain']
                )
                predictions.append(prediction)
        
        csv_handler.save_predictions(predictions, "accuracy_test_30_samples.csv")
        
        print(f"✅ Accuracy Test CSV Generated")
        print(f"   File: accuracy_test_30_samples.csv")
        print(f"   Successful Predictions: {len(predictions)}/30")
        
    except Exception as e:
        print(f"❌ CSV Generation Error: {e}")
    
    # Performance assessment
    print(f"\n🏆 PERFORMANCE ASSESSMENT")
    print("-" * 50)
    
    if accuracy_score >= 80:
        status = "🟢 EXCELLENT"
        assessment = "Outstanding performance - Competition ready!"
    elif accuracy_score >= 70:
        status = "🟡 GOOD"
        assessment = "Strong performance - Minor optimizations possible"
    elif accuracy_score >= 60:
        status = "🟠 FAIR"
        assessment = "Decent performance - Some improvements needed"
    else:
        status = "🔴 NEEDS IMPROVEMENT"
        assessment = "Performance below expectations - Major improvements required"
    
    print(f"Status: {status}")
    print(f"Assessment: {assessment}")
    print(f"Accuracy Score: {accuracy_score:.1f}%")
    print(f"Processing Speed: {avg_time:.2f}s per problem")
    print(f"System Reliability: {(30 - sum(1 for r in results if r['predicted'] == 'ERROR')) / 30 * 100:.1f}%")
    
    # System statistics
    stats = system.get_performance_stats()
    print(f"\n📈 System Statistics:")
    for key, value in stats.items():
        if isinstance(value, float):
            print(f"   {key}: {value:.3f}")
        else:
            print(f"   {key}: {value}")
    
    return {
        'accuracy_score': accuracy_score,
        'math_accuracy': math_accuracy,
        'procedural_accuracy': proc_accuracy,
        'correct_predictions': correct_predictions,
        'total_samples': 30,
        'avg_time': avg_time,
        'results': results
    }

if __name__ == "__main__":
    print("🚀 Starting Accuracy Test on Random 30 Samples...")
    
    test_results = accuracy_test_30_samples()
    
    if test_results:
        print(f"\n🏁 ACCURACY TEST COMPLETE")
        print("=" * 70)
        print(f"🎯 Final Accuracy Score: {test_results['accuracy_score']:.1f}%")
        print(f"📊 Breakdown:")
        print(f"   Math Problems: {test_results['math_accuracy']:.1f}% (15 samples)")
        print(f"   Procedural Problems: {test_results['procedural_accuracy']:.1f}% (15 samples)")
        print(f"   Total Correct: {test_results['correct_predictions']}/30")
        print(f"   Average Time: {test_results['avg_time']:.2f}s per problem")
        
        if test_results['accuracy_score'] >= 70:
            print(f"\n🏆 EXCELLENT PERFORMANCE!")
            print(f"✅ System demonstrates strong accuracy on random dataset samples")
            print(f"✅ Ready for competition with proven performance")
        else:
            print(f"\n🔧 Performance shows room for improvement")
            print(f"💡 Consider prompt optimization or additional testing")
    else:
        print(f"\n❌ Accuracy test failed to complete")
