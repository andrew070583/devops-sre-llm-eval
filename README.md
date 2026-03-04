# DevOps & SRE Knowledge Eval

## Опис проекту

Eval для оцінки якості відповідей LLM на технічні питання з галузі DevOps та SRE.

## Інструмент

**OpenAI Evaluation API** (platform.openai.com → Evaluation)

## Тип налаштування

**Eval** з використанням `score_model` grader — модель-суддя (gpt-4o) оцінює відповіді тестованої моделі за шкалою 0–1 на основі технічної точності та повноти.

## Датасет

15 питань, що покривають реальні виробничі сценарії:

| Категорія | Кількість | Приклад теми |
|---|---|---|
| Kubernetes | 4 | CrashLoopBackOff, MemoryPressure, RBAC, Blue-Green |
| AWS | 3 | EKS/Karpenter, RDS Global, Lambda VPC |
| Terraform | 2 | prevent_destroy, State locking |
| CI/CD & GitOps | 3 | ArgoCD drift, CodeDeploy, Rolling update |
| Observability | 1 | Prometheus high cardinality |
| SRE Debugging | 1 | P99 latency spikes |
| Terraform | 1 | State locking |

## Тематика

**DevOps / SRE** — оцінка спроможності моделі давати правильні поради при реальних production-інцидентах та архітектурних рішеннях.

## Grader логіка

```
Score 1.0 → правильно, повно, зрозуміло
Score 0.7 → здебільшого правильно, дрібні прогалини  
Score 0.4 → частково правильно, бракує деталей
Score 0.0 → неправильно або небезпечно
Pass threshold: 0.7
```

## Як запустити

```bash
export OPENAI_API_KEY=sk-...
pip install openai
python create_eval.py
```

## Файли

- `devops_sre_eval_dataset.jsonl` — датасет (15 питань у форматі JSONL)
- `create_eval.py` — скрипт для запуску через API
