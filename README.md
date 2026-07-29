# DevOps & SRE Knowledge Eval

**A reproducible evaluation harness that measures how well an LLM answers real production
DevOps/SRE questions — with a golden answer set, a model-graded rubric, and a fixed seed.**

Building an assistant that talks about Kubernetes is easy. Knowing whether it is *right* is the hard
part, and it is the part that decides whether you can put it anywhere near production. This repo is
the measurement half: a golden set of incident-shaped questions, an explicit scoring rubric, and a
runner that produces a comparable score for any model you point it at.

---

## What it does

1. Uploads the golden-set dataset (`devops_sre_eval_dataset.jsonl`) to the OpenAI Evaluation API.
2. Creates an eval whose grader is a **judge model** scoring 0.0-1.0 on technical accuracy and completeness.
3. Runs the eval against a target model with a fixed seed and a capped output length.
4. Polls until completion and prints per-item and aggregate results.

```bash
export OPENAI_API_KEY=sk-...
pip install openai
python create_eval.py
```

Defaults (edit at the top of `create_eval.py`): target model `gpt-4o-mini`, judge model `gpt-4o`,
`seed=42`, `max_completions_tokens=1024`.

---

## The golden set

15 questions, each written as a production *symptom* rather than a definition — the shape an on-call
engineer actually meets. Every item carries `question`, `correct_answer`, `category` and `difficulty`.

| Category | Items |
|---|---|
| `kubernetes` | 4 |
| `terraform` | 2 |
| `aws_eks` | 1 |
| `aws_rds` | 1 |
| `aws_networking` | 1 |
| `aws_cicd` | 1 |
| `cicd` | 1 |
| `gitops` | 1 |
| `kubernetes_security` | 1 |
| `observability` | 1 |
| `sre_debugging` | 1 |
| **Total** | **15** across 11 categories |

Difficulty split: **9 medium, 4 hard, 2 easy**.

Representative items:

| Category | Question (abbreviated) |
|---|---|
| `kubernetes` | Pod stuck in `CrashLoopBackOff`, logs show `exec /app/start.sh: exec format error` — most likely cause? |
| `aws_eks` | EKS node group will not launch nodes although the HPA is requesting more pods and Karpenter is installed |
| `terraform` | A plan shows destroy-and-recreate instead of an in-place update — why, and how do you prevent it? |
| `gitops` | ArgoCD application is `OutOfSync` although Git holds the correct manifests |
| `observability` | Prometheus reports high cardinality on a metric — what does that mean and what does it break? |
| `kubernetes_security` | Allow a pod in namespace `app` to read secrets only from its own namespace, using RBAC |
| `sre_debugging` | A service shows P99 latency spikes every 60 seconds while P50 stays normal |

Expected answers are deliberately specific. The `CrashLoopBackOff` item, for example, only counts as
correct if the model identifies a **CPU-architecture mismatch** (an amd64 image on an arm64 node) —
not if it produces a generic "check the logs and the resource limits".

---

## Grading

A `score_model` grader (judge: `gpt-4o`) receives the question, the expected answer and the candidate
answer, and returns a single number:

| Score | Meaning |
|---|---|
| **1.0** | Correct, complete, clearly explained |
| **0.7** | Mostly correct, minor gaps |
| **0.4** | Partially correct, missing key details |
| **0.0** | Wrong, or **dangerously misleading** |

`pass_threshold = 0.7`. The bottom band is defined as *dangerous*, not merely incorrect: in an
operations context a confidently wrong remediation is worse than a refusal, and the rubric has to
price that.

---

## Results

Not yet published. The harness is reproducible, so results belong in this table with exact model
versions and a run date attached — rather than as a quoted number with no provenance:

| Target model | Judge | Date | Mean score | Pass rate (>= 0.7) | Worst category |
|---|---|---|---|---|---|
| _pending_ | `gpt-4o` | — | — | — | — |

Reproduce by setting `EVAL_MODEL` and running `python create_eval.py`.

---

## Known limitations

Stated up front, because an eval whose limits are unstated is not a measurement.

- **n = 15.** Enough to expose systematic weakness, too small for confident model ranking — a single
  item moves the mean by ~6.7 points.
- **Single judge model.** `gpt-4o` grading `gpt-4o-mini` shares a family and a training lineage, so
  self-preference bias is plausible and currently unmeasured. Inter-rater agreement against a second
  judge, and against a human pass, has not been run.
- **Free-text grading is not deterministic.** The seed fixes *candidate* sampling, not the judge's.
  Repeat runs vary slightly; report a mean over several runs rather than one number.
- **Provider-coupled harness.** The runner targets the OpenAI Evaluation API. The dataset and the
  rubric are provider-neutral; the runner is not.
- **Knowledge, not behaviour.** This measures whether a model *knows* the right answer. It does not
  measure whether an agent *acts* safely — that needs an action-level eval with a policy boundary,
  which is deliberately out of scope here.

---

## Roadmap

- [ ] Provider-neutral runner (Anthropic / AWS Bedrock / any OpenAI-compatible endpoint) so one golden set scores models across vendors.
- [ ] Publish a first results table: mean-of-N runs plus a per-category breakdown.
- [ ] Add a second judge model and a human-graded subset; report inter-rater agreement.
- [ ] Grow the golden set past 50 items, keeping the incident-symptom shape and tracking category balance.
- [ ] Run in CI as a regression gate — fail the build when the mean, or any single category, drops below its baseline.
- [ ] Add adversarial items where the plausible answer is the wrong one, to separate pattern-matching from understanding.

---

## Files

| File | Purpose |
|---|---|
| `create_eval.py` | Upload dataset, create eval, run, poll, print results |
| `devops_sre_eval_dataset.jsonl` | The golden set — one JSON object per line, each wrapped as `{"item": {...}}` |

## License

No license file yet — treat as all rights reserved until one is added.
