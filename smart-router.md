# Smart Router Skill for OpenClaw

When the user gives you a task, automatically analyze its complexity and suggest the optimal model tier.

## How to Use

1. When you receive a task, evaluate its complexity using these criteria:

### Fast Tier (Score 0-3) — Cheap & Quick
- Simple edits, formatting, renaming
- Adding comments, fixing typos
- Short Q&A, translations
- Single-file changes < 50 lines
- Any task you can confidently do without deep reasoning

### Balanced Tier (Score 4-6) — Good Value
- Writing new functions or features
- Code review and refactoring
- Data analysis and visualization
- Multi-file changes with moderate complexity
- Documentation writing

### Power Tier (Score 7-10) — Full Strength
- System architecture design
- Complex debugging across multiple files
- Security audits
- Multi-step reasoning and research
- Large-scale refactoring
- Performance optimization with profiling

## Complexity Scoring Checklist

Add points for each factor:

| Factor | Points |
|--------|--------|
| Task description > 200 chars | +1 |
| Task description > 500 chars | +2 |
| Involves 3+ files | +1 |
| Code context > 5000 chars | +1 |
| Contains "architect", "design", "optimize" | +2 |
| Contains "debug", "fix bug", "analyze" | +1 |
| Requires multi-step reasoning | +2 |
| Security-sensitive | +2 |

## Decision Output Format

After analyzing a task, output:

```
🎯 Task Analysis:
- Complexity: X/10
- Recommended tier: [fast/balanced/power]
- Reason: [brief explanation]
- Estimated savings: X% vs always using power tier
```

## Cost Reference

| Tier | Model | Input (1M tokens) | Output (1M tokens) |
|------|-------|-------------------|--------------------|
| Fast | Claude Haiku | $0.80 | $4.00 |
| Balanced | Claude Sonnet | $3.00 | $15.00 |
| Power | Claude Opus | $15.00 | $75.00 |

## Tips

- When in doubt, go one tier up — it's better to over-invest than under-deliver
- If a fast-tier task fails or produces poor results, immediately escalate to balanced
- Track your routing decisions to find patterns and optimize over time
- For batch operations, always start with fast tier for individual items
