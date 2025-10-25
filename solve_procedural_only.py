#!/usr/bin/env python3
"""
Procedural Dataset Solver - Solve only the procedural test dataset
For parallel execution with math solver
"""

import pandas as pd
import sys
import os
import time
import csv
from pathlib import Path

# Add backend to path
sys.path.append('backend')
sys.path.append('.')

from backend.optimized_llm_integration import create_optimized_llm_system
from config import get_api_key, get_model

def count_reasoning_steps(reasoning_trace):
    """Count the number of reasoning steps in the trace"""
    if not reasoning_trace:
        return 1
    
    # Count key reasoning indicators
    step_indicators = ['Step', 'ANALYSIS', 'GIVEN', 'FIND', 'METHOD', 'CALCULATION', 'VERIFICATION']
    steps = sum(1 for indicator in step_indicators if indicator in reasoning_trace)
    
    return max(1, min(steps, 8))  # Between 1-8 steps

def solve_procedural_dataset():
    """Solve the complete procedural test dataset"""
    
    print("🔍 PROCEDURAL DATASET SOLVER - PARALLEL MODE")
    print("=" * 50)
    
    try:
        df = pd.read_csv('test dataset/test_procedural.csv')
        
        print(f"📊 Total Procedural Questions: {len(df)}")
        
        # Prepare questions with context
        questions = []
        for _, row in df.iterrows():
            question_data = {
                'question': row['question'],
                'context': {
                    'type': row.get('type', ''),
                    'level': row.get('level', ''),
                    'supporting_facts': str(row.get('supporting_facts', ''))[:200]  # Limit context
                }
            }
            questions.append(question_data)
        
        # Initialize system
        api_key = get_api_key()
        system = create_optimized_llm_system(api_key, verbose=False)
        
        results = []
        start_time = time.time()
        
        for idx, question_data in enumerate(questions):
            question_num = idx + 1
            
            try:
                question = question_data.get('question', str(question_data))
                context = question_data.get('context', {})
                
                # Solve the problem
                result = system.solve_problem(question, context)
                
                # Extract and clean components
                answer = str(result.get('answer', 'No answer')).strip()
                reasoning = str(result.get('reasoning_trace', 'No reasoning')).strip()
                
                # Limit reasoning length for CSV compatibility
                if len(reasoning) > 300:
                    reasoning = reasoning[:297] + "..."
                
                steps = count_reasoning_steps(reasoning)
                
                results.append({
                    'problem': question,
                    'reasoning': reasoning,
                    'steps': steps,
                    'answer': answer
                })
                
                # Progress indicator and auto-save every 20 questions
                if question_num % 10 == 0:
                    elapsed = time.time() - start_time
                    avg_time = elapsed / question_num
                    eta = (len(questions) - question_num) * avg_time
                    print(f"   ✅ {question_num}/{len(questions)} ({question_num/len(questions)*100:.1f}%) - ETA: {eta/60:.1f}min")
                
                # Auto-save every 20 questions
                if question_num % 20 == 0:
                    df_temp = pd.DataFrame(results)
                    df_temp.to_csv('procedural_test_submission.csv', index=False, quoting=csv.QUOTE_ALL)
                    print(f"   💾 Auto-saved at {question_num} questions")
                
            except Exception as e:
                print(f"   ❌ Error Q{question_num}: {str(e)[:50]}...")
                results.append({
                    'problem': str(question_data),
                    'reasoning': f"Error: {str(e)}",
                    'steps': 0,
                    'answer': "Error"
                })
        
        # Save results
        df_results = pd.DataFrame(results)
        df_results.to_csv('procedural_test_submission.csv', index=False, quoting=csv.QUOTE_ALL)
        
        total_time = time.time() - start_time
        success_count = sum(1 for r in results if r['answer'] != 'Error')
        
        print(f"\n✅ PROCEDURAL DATASET COMPLETED!")
        print(f"⏰ Time: {total_time/60:.1f} minutes")
        print(f"📊 Questions: {len(results)}")
        print(f"✅ Solved: {success_count}")
        print(f"📈 Success Rate: {success_count/len(results)*100:.1f}%")
        print(f"💾 Saved: procedural_test_submission.csv")
        
        return results
        
    except Exception as e:
        print(f"❌ Error loading procedural dataset: {e}")
        return []

if __name__ == "__main__":
    solve_procedural_dataset()
