"""
DevOps/SRE LLM Eval — OpenAI Evaluation API
============================================
This script:
1. Uploads the dataset to OpenAI
2. Creates an Eval with a model grader
3. Runs the eval against a specified model
4. Prints results

Usage:
    export OPENAI_API_KEY=sk-...
    pip install openai
    python create_eval.py
"""

import os
import json
import time
from openai import OpenAI

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

DATASET_FILE = "devops_sre_eval_dataset.jsonl"
EVAL_MODEL   = "gpt-4o-mini"   # model being evaluated (cheap for testing)
GRADER_MODEL = "gpt-4o"        # model used as judge

# ── 1. Upload dataset ────────────────────────────────────────────────────────

print("📤 Uploading dataset...")
with open(DATASET_FILE, "rb") as f:
    file_obj = client.files.create(file=f, purpose="evals")
file_id = file_obj.id
print(f"   File ID: {file_id}")

# ── 2. Create Eval ───────────────────────────────────────────────────────────

print("\n🔧 Creating eval...")
eval_obj = client.evals.create(
    name="DevOps & SRE Knowledge Eval",
    metadata={
        "description": "Evaluates LLM knowledge on Kubernetes, AWS, Terraform, CI/CD, and SRE debugging",
        "author": "andrew.amon",
        "version": "1.0",
    },
    data_source_config={
        "type": "custom",
        "item_schema": {
            "type": "object",
            "properties": {
                "question": {"type": "string"},
                "correct_answer": {"type": "string"},
                "category": {"type": "string"},
                "difficulty": {"type": "string"},
            },
            "required": ["question", "correct_answer"],
        },
        "include_sample_schema": True,
    },
    testing_criteria=[
        {
            "type": "score_model",
            "name": "DevOps Answer Quality",
            "model": GRADER_MODEL,
            "input": [
                {
                    "role": "system",
                    "content": (
                        "You are a senior DevOps/SRE engineer evaluating an AI assistant's answer. "
                        "Score the response from 0 to 1 based on technical accuracy and completeness:\n"
                        "- 1.0: Correct, complete, and clearly explained\n"
                        "- 0.7: Mostly correct with minor gaps\n"
                        "- 0.4: Partially correct but missing key details\n"
                        "- 0.0: Wrong or dangerously misleading\n"
                        "Return ONLY a number between 0 and 1."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        "Question: {{item.question}}\n\n"
                        "Expected answer: {{item.correct_answer}}\n\n"
                        "Model's answer: {{sample.output_text}}\n\n"
                        "Score (0-1):"
                    ),
                },
            ],
            "pass_threshold": 0.7,
            "range": [0, 1],
        }
    ],
)
eval_id = eval_obj.id
print(f"   Eval ID: {eval_id}")

# ── 3. Run Eval ──────────────────────────────────────────────────────────────

print(f"\n🚀 Running eval with model '{EVAL_MODEL}'...")
run = client.evals.runs.create(
    eval_id=eval_id,
    name=f"Run with {EVAL_MODEL}",
    data_source={
        "type": "completions",
        "source": {
            "type": "file_content",
            "content": [json.loads(line) for line in open(DATASET_FILE)],
        },
        "input_messages": {
            "type": "template",
            "template": [
                {
                    "role": "system",
                    "content": (
                        "You are a senior DevOps/SRE engineer. "
                        "Answer the following technical question accurately and concisely."
                    ),
                },
                {
                    "role": "user",
                    "content": "{{item.question}}",
                },
            ],
        },
        "model": EVAL_MODEL,
        "sampling_params": {
            "max_completions_tokens": 1024,
            "seed": 42,
        },
    },
)
run_id = run.id
print(f"   Run ID: {run_id}")

# ── 4. Poll until complete ───────────────────────────────────────────────────

print("\n⏳ Waiting for results", end="", flush=True)
while True:
    run_status = client.evals.runs.retrieve(eval_id=eval_id, run_id=run_id)
    if run_status.status in ("completed", "failed", "cancelled"):
        break
    print(".", end="", flush=True)
    time.sleep(5)

print(f"\n   Status: {run_status.status}")

# ── 5. Print results ─────────────────────────────────────────────────────────

if run_status.status == "completed":
    results = run_status.result_counts
    print("\n📊 Results:")
    print(f"   Total:   {results.total}")
    print(f"   Passed:  {results.passed}  ✅")
    print(f"   Failed:  {results.failed}  ❌")
    pass_rate = results.passed / results.total * 100 if results.total else 0
    print(f"   Pass rate: {pass_rate:.1f}%")

    print(f"\n🔗 View in OpenAI dashboard:")
    print(f"   https://platform.openai.com/evals/{eval_id}/runs/{run_id}")
else:
    print("   Eval did not complete successfully.")
