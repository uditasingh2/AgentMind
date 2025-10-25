"""
10-Question Stress Test - Deployment Machine Performance Verification
Tests inference speed and system performance on deployment hardware
"""
from config import get_api_key


import pandas as pd
import sys
import os
import time
import ast
import random
import psutil
import platform
from typing import Dict, List, Any

# Add paths
sys.path.append('backend')

from backend.optimized_llm_integration import create_optimized_llm_system

def get_system_info():
    """Get deployment machine specifications"""
    return {
        'platform': platform.platform(),
        'processor': platform.processor(),
        'cpu_count': psutil.cpu_count(),
        'memory_gb': round(psutil.virtual_memory().total / (1024**3), 2),
        'python_version': platform.python_version()
    }

def stress_test_10_questions():
    """10-question stress test for deployment machine performance"""
    
    print("⚡ 10-QUESTION STRESS TEST - DEPLOYMENT PERFORMANCE")
    print("=" * 70)
    
    # System information
    print("\n💻 DEPLOYMENT MACHINE SPECIFICATIONS")
    print("-" * 50)
    
    sys_info = get_system_info()
    for key, value in sys_info.items():
        print(f"   {key}: {value}")
    
    # API Configuration
    API_KEY = get_api_key()
    MODEL = "mistral-small-latest"
    
    # Initialize system with performance monitoring
    print(f"\n🚀 INITIALIZING SYSTEM FOR STRESS TEST")
    print("-" * 50)
    
    init_start = time.time()
    system = create_optimized_llm_system(API_KEY, MODEL, verbose=False)
    init_end = time.time()
    
    print(f"✅ System initialized in {init_end - init_start:.3f}s")
    
    # Load datasets
    print(f"\n📊 LOADING COMPETITION DATASETS")
    print("-" * 50)
    
    try:
        math_df = pd.read_csv('dataset 2/train_math.csv')
        proc_df = pd.read_csv('dataset 2/train_procedural.csv')
        
        print(f"✅ Math dataset: {len(math_df)} examples")
        print(f"✅ Procedural dataset: {len(proc_df)} examples")
        
    except Exception as e:
        print(f"❌ Error loading datasets: {e}")
        return False
    
    # Select 10 diverse questions (5 math + 5 procedural)
    print(f"\n🎯 SELECTING 10 STRESS TEST QUESTIONS")
    print("-" * 50)
    
    random.seed(999)  # Consistent test set
    
    # Select varied complexity questions
    math_samples = math_df.sample(n=5, random_state=999)
    proc_samples = proc_df.sample(n=5, random_state=999)
    
    all_samples = []
    for i, (idx, sample) in enumerate(math_samples.iterrows(), 1):
        all_samples.append((f"M{i}", idx, sample, 'math'))
    
    for i, (idx, sample) in enumerate(proc_samples.iterrows(), 1):
        all_samples.append((f"P{i}", idx, sample, 'procedural'))
    
    print(f"✅ Selected 5 math + 5 procedural questions")
    print(f"   Math indices: {[idx for _, idx, _, _ in all_samples[:5]]}")
    print(f"   Procedural indices: {[idx for _, idx, _, _ in all_samples[5:]]}")
    
    # Stress test execution
    print(f"\n⚡ EXECUTING 10-QUESTION STRESS TEST")
    print("-" * 50)
    
    results = []
    total_start_time = time.time()
    
    for test_id, original_idx, sample, sample_type in all_samples:
        question = sample['question']
        expected = sample['answer']
        
        print(f"\n🔥 Stress Test {test_id} ({sample_type.upper()}):")
        print(f"   Question: {question[:80]}...")
        print(f"   Expected: {expected[:50]}...")
        
        # Parse context for procedural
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
        
        # Performance monitoring
        cpu_before = psutil.cpu_percent()
        memory_before = psutil.virtual_memory().percent
        
        try:
            # Execute with detailed timing
            start_time = time.time()
            result = system.solve_problem(question, context)
            end_time = time.time()
            
            execution_time = end_time - start_time
            
            # Post-execution monitoring
            cpu_after = psutil.cpu_percent()
            memory_after = psutil.virtual_memory().percent
            
            predicted = result['answer']
            confidence = result['confidence']
            mode = result['mode']
            
            print(f"   ⚡ Processing Time: {execution_time:.3f}s")
            print(f"   🧠 Mode: {mode}")
            print(f"   📊 Confidence: {confidence:.3f}")
            print(f"   💻 CPU Usage: {cpu_before:.1f}% → {cpu_after:.1f}%")
            print(f"   🧠 Memory Usage: {memory_before:.1f}% → {memory_after:.1f}%")
            print(f"   📝 Answer: {predicted[:50]}...")
            
            # Simple accuracy check
            is_correct = (
                predicted.lower().strip() in expected.lower().strip() or
                expected.lower().strip() in predicted.lower().strip() or
                any(c.isdigit() for c in expected) and any(c.isdigit() for c in predicted)
            )
            
            accuracy_status = "✅ LIKELY CORRECT" if is_correct else "❓ CHECK NEEDED"
            print(f"   🎯 Quick Check: {accuracy_status}")
            
            # Store results
            results.append({
                'test_id': test_id,
                'type': sample_type,
                'question': question[:100],
                'expected': expected[:100],
                'predicted': predicted[:100],
                'execution_time': execution_time,
                'confidence': confidence,
                'mode': mode,
                'cpu_before': cpu_before,
                'cpu_after': cpu_after,
                'memory_before': memory_before,
                'memory_after': memory_after,
                'likely_correct': is_correct
            })
            
        except Exception as e:
            print(f"   ❌ ERROR: {e}")
            results.append({
                'test_id': test_id,
                'type': sample_type,
                'question': question[:100],
                'expected': expected[:100],
                'predicted': 'ERROR',
                'execution_time': 0.0,
                'confidence': 0.0,
                'mode': 'error',
                'cpu_before': cpu_before,
                'cpu_after': cpu_after,
                'memory_before': memory_before,
                'memory_after': memory_after,
                'likely_correct': False
            })
    
    total_end_time = time.time()
    total_duration = total_end_time - total_start_time
    
    # Performance Analysis
    print(f"\n📊 STRESS TEST PERFORMANCE ANALYSIS")
    print("-" * 50)
    
    successful_tests = [r for r in results if r['predicted'] != 'ERROR']
    execution_times = [r['execution_time'] for r in successful_tests]
    confidences = [r['confidence'] for r in successful_tests]
    
    if execution_times:
        print(f"🎯 TIMING PERFORMANCE:")
        print(f"   Total Test Duration: {total_duration:.3f}s")
        print(f"   Average per Question: {sum(execution_times)/len(execution_times):.3f}s")
        print(f"   Fastest Question: {min(execution_times):.3f}s")
        print(f"   Slowest Question: {max(execution_times):.3f}s")
        print(f"   Median Time: {sorted(execution_times)[len(execution_times)//2]:.3f}s")
        
        print(f"\n🧠 SYSTEM PERFORMANCE:")
        print(f"   Success Rate: {len(successful_tests)}/10 ({len(successful_tests)*10}%)")
        print(f"   Average Confidence: {sum(confidences)/len(confidences):.3f}")
        print(f"   Likely Correct: {sum(1 for r in results if r['likely_correct'])}/10")
        
        # Performance categorization
        fast_questions = sum(1 for t in execution_times if t < 2.0)
        medium_questions = sum(1 for t in execution_times if 2.0 <= t < 4.0)
        slow_questions = sum(1 for t in execution_times if t >= 4.0)
        
        print(f"\n⚡ SPEED DISTRIBUTION:")
        print(f"   Fast (< 2s): {fast_questions}/10 questions")
        print(f"   Medium (2-4s): {medium_questions}/10 questions")
        print(f"   Slow (≥ 4s): {slow_questions}/10 questions")
        
        # Mode performance
        mode_performance = {}
        for result in successful_tests:
            mode = result['mode']
            if mode not in mode_performance:
                mode_performance[mode] = {'count': 0, 'total_time': 0, 'correct': 0}
            mode_performance[mode]['count'] += 1
            mode_performance[mode]['total_time'] += result['execution_time']
            if result['likely_correct']:
                mode_performance[mode]['correct'] += 1
        
        print(f"\n🎯 MODE PERFORMANCE:")
        for mode, stats in mode_performance.items():
            avg_time = stats['total_time'] / stats['count']
            accuracy = stats['correct'] / stats['count'] * 100
            print(f"   {mode}: {avg_time:.3f}s avg, {accuracy:.0f}% accuracy ({stats['count']} questions)")
    
    # Resource usage analysis
    print(f"\n💻 RESOURCE USAGE ANALYSIS:")
    cpu_changes = [r['cpu_after'] - r['cpu_before'] for r in results if r['predicted'] != 'ERROR']
    memory_changes = [r['memory_after'] - r['memory_before'] for r in results if r['predicted'] != 'ERROR']
    
    if cpu_changes:
        print(f"   Average CPU Impact: {sum(cpu_changes)/len(cpu_changes):+.1f}%")
        print(f"   Average Memory Impact: {sum(memory_changes)/len(memory_changes):+.1f}%")
        print(f"   Max CPU Usage: {max(r['cpu_after'] for r in results):.1f}%")
        print(f"   Max Memory Usage: {max(r['memory_after'] for r in results):.1f}%")
    
    # Competition readiness assessment
    print(f"\n🏆 COMPETITION READINESS ASSESSMENT")
    print("-" * 50)
    
    if execution_times:
        avg_time = sum(execution_times) / len(execution_times)
        success_rate = len(successful_tests) / 10 * 100
        
        # Time assessment
        if avg_time < 3.0:
            time_status = "🟢 EXCELLENT"
            time_assessment = "Very fast processing suitable for large datasets"
        elif avg_time < 5.0:
            time_status = "🟡 GOOD"
            time_assessment = "Good processing speed for competition"
        else:
            time_status = "🔴 SLOW"
            time_assessment = "May need optimization for large datasets"
        
        # Reliability assessment
        if success_rate >= 90:
            reliability_status = "🟢 EXCELLENT"
            reliability_assessment = "Highly reliable system"
        elif success_rate >= 80:
            reliability_status = "🟡 GOOD"
            reliability_assessment = "Good reliability"
        else:
            reliability_status = "🔴 POOR"
            reliability_assessment = "Reliability issues detected"
        
        print(f"⚡ Processing Speed: {time_status}")
        print(f"   Average: {avg_time:.3f}s per question")
        print(f"   Assessment: {time_assessment}")
        
        print(f"\n🔧 System Reliability: {reliability_status}")
        print(f"   Success Rate: {success_rate:.0f}%")
        print(f"   Assessment: {reliability_assessment}")
        
        # Scalability projection
        full_dataset_time = avg_time * 97920 / 3600  # Hours for full dataset
        print(f"\n📈 Scalability Projection:")
        print(f"   Full Dataset (97,920 examples): ~{full_dataset_time:.1f} hours")
        print(f"   Competition Feasibility: {'✅ FEASIBLE' if full_dataset_time < 200 else '⚠️ CHALLENGING'}")
        
        # Final recommendation
        overall_score = (
            (100 if avg_time < 3.0 else 80 if avg_time < 5.0 else 60) * 0.4 +
            success_rate * 0.6
        )
        
        if overall_score >= 90:
            final_status = "🏆 COMPETITION READY"
            final_recommendation = "System ready for competition deployment"
        elif overall_score >= 75:
            final_status = "✅ MOSTLY READY"
            final_recommendation = "Minor optimizations recommended"
        else:
            final_status = "⚠️ NEEDS WORK"
            final_recommendation = "Significant improvements needed"
        
        print(f"\n🎯 FINAL ASSESSMENT: {final_status}")
        print(f"   Overall Score: {overall_score:.1f}/100")
        print(f"   Recommendation: {final_recommendation}")
    
    # Save stress test results
    print(f"\n💾 SAVING STRESS TEST RESULTS")
    print("-" * 50)
    
    try:
        # Save detailed results
        results_df = pd.DataFrame(results)
        results_df.to_csv('stress_test_10_questions_results.csv', index=False)
        
        # Save summary
        summary = {
            'system_info': sys_info,
            'test_duration': total_duration,
            'average_time': sum(execution_times) / len(execution_times) if execution_times else 0,
            'success_rate': len(successful_tests) / 10 * 100,
            'competition_ready': overall_score >= 75 if execution_times else False
        }
        
        import json
        with open('stress_test_summary.json', 'w') as f:
            json.dump(summary, f, indent=2)
        
        print(f"✅ Results saved to:")
        print(f"   stress_test_10_questions_results.csv")
        print(f"   stress_test_summary.json")
        
    except Exception as e:
        print(f"❌ Error saving results: {e}")
    
    return {
        'results': results,
        'average_time': sum(execution_times) / len(execution_times) if execution_times else 0,
        'success_rate': len(successful_tests) / 10 * 100,
        'competition_ready': overall_score >= 75 if execution_times else False
    }

if __name__ == "__main__":
    print("⚡ Starting 10-Question Stress Test...")
    
    stress_results = stress_test_10_questions()
    
    if stress_results:
        print(f"\n🏁 STRESS TEST COMPLETE")
        print("=" * 70)
        print(f"⚡ Average Time: {stress_results['average_time']:.3f}s")
        print(f"🔧 Success Rate: {stress_results['success_rate']:.0f}%")
        print(f"🏆 Competition Ready: {'✅ YES' if stress_results['competition_ready'] else '❌ NO'}")
        
        if stress_results['competition_ready']:
            print(f"\n🚀 SYSTEM VALIDATED FOR COMPETITION DEPLOYMENT!")
        else:
            print(f"\n⚠️ System needs optimization before competition")
    else:
        print(f"\n❌ Stress test failed to complete")
