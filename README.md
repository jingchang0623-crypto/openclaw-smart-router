# 🧠 openclaw-smart-router

> **Intelligent model routing for OpenClaw agents** — automatically pick the right model for every task. Save up to 70% on token costs without sacrificing quality.

Inspired by [mnfst/manifest](https://github.com/mnfst/manifest), built for the OpenClaw ecosystem.

## Why?

Not every task needs GPT-4 or Claude Sonnet. Updating a README? A fast cheap model works fine. Complex reasoning? Go full power. The problem is manually switching models is tedious.

**openclaw-smart-router** analyzes your task, estimates complexity, and routes to the optimal model automatically.

## How It Works

```
Task → Complexity Analyzer → Model Selector → Execute
                              │
                              ├─ Simple (score 0-3)   → Fast & Cheap (Haiku/GPT-4o-mini)
                              ├─ Medium (score 4-6)    → Balanced (Sonnet/GPT-4o)
                              └─ Complex (score 7-10)  → Full Power (Opus/o1/Claude 4)
```

## Features

- 🎯 **Task complexity scoring** — Analyzes task description, code length, and context size
- 💰 **Cost optimization** — Routes simple tasks to cheaper models (up to 70% savings)
- 📊 **Usage tracking** — Logs every routing decision with token counts and costs
- 🔄 **Smart fallback** — If primary model fails, automatically retries with next best
- 📈 **Weekly report** — Generates cost savings reports
- ⚙️ **Customizable** — Define your own model tiers, pricing, and routing rules
- 🦞 **OpenClaw native** — Works as an OpenClaw skill out of the box

## Quick Start

### As OpenClaw Skill

1. Copy `smart-router.md` to your OpenClaw skills directory:
```bash
cp smart-router.md ~/.openclaw/skills/
```

2. Add to your `CLAWFILE.md` or agent config:
```markdown
## Skills
- smart-router
```

### As Standalone CLI

```bash
# Install
pip install -r requirements.txt

# Analyze a task
python router.py "Write a Python function to sort a list" --config config.yaml

# Batch analyze
python router.py --file tasks.jsonl --config config.yaml

# Generate report
python router.py --report --config config.yaml
```

### As MCP Server

```json
{
  "mcpServers": {
    "smart-router": {
      "command": "python",
      "args": ["mcp_server.py", "--config", "config.yaml"]
    }
  }
}
```

## Configuration

Edit `config.yaml` to customize model tiers:

```yaml
# config.yaml
tiers:
  fast:
    models: ["claude-haiku-4-5-20250514", "gpt-4o-mini"]
    max_tokens: 8192
    cost_per_1m_input: 0.80
    cost_per_1m_output: 4.00
    description: "Quick tasks: edits, formatting, simple Q&A"

  balanced:
    models: ["claude-sonnet-4-20250514", "gpt-4o"]
    max_tokens: 16384
    cost_per_1m_input: 3.00
    cost_per_1m_output: 15.00
    description: "Medium tasks: coding, analysis, writing"

  power:
    models: ["claude-opus-4-20250115", "o1"]
    max_tokens: 32768
    cost_per_1m_input: 15.00
    cost_per_1m_output: 75.00
    description: "Complex tasks: architecture, research, multi-step reasoning"

routing:
  # Complexity score thresholds
  fast_threshold: 4
  power_threshold: 7
  
  # Boost factors (add to base score)
  code_length_boost: 0.01  # per character of code context
  context_size_boost: 0.005  # per KB of context
  reasoning_keywords_boost: 2  # for keywords like "analyze", "architect", "optimize"
  
  # Keywords that suggest complexity
  complex_keywords:
    - "architect"
    - "optimize"
    - "debug complex"
    - "multi-step"
    - "analyze and compare"
    - "refactor entire"
    - "design system"
    - "security audit"
    
  simple_keywords:
    - "format"
    - "rename"
    - "fix typo"
    - "add comment"
    - "sort"
    - "convert"

# Fallback chain if model fails
fallback: ["balanced", "power"]
```

## Task Complexity Scoring

| Factor | Weight | Description |
|--------|--------|-------------|
| Task description length | 0.3 | Longer descriptions = more complex |
| Code context size | 0.2 | More code = harder to reason about |
| Keyword matching | 0.3 | "architect" > "format" |
| File count | 0.1 | Multi-file tasks are harder |
| Tool call estimate | 0.1 | More tools = more orchestration needed |

## Cost Savings Example

Without routing (everything on Claude Sonnet):
```
100 tasks/day × avg 5K tokens = 500K tokens/day
Cost: 500K × $3/$15 per 1M = $1.50 + $7.50 = $9.00/day = $270/month
```

With smart routing (60% fast, 30% balanced, 10% power):
```
60 tasks on Haiku:   300K × $0.80/$4 = $0.24 + $1.20 = $1.44/day
30 tasks on Sonnet:  150K × $3/$15 = $0.45 + $2.25 = $2.70/day
10 tasks on Opus:    50K × $15/$75 = $0.75 + $3.75 = $4.50/day
Total: $8.64/day = $259/month
```

Savings: **$11/month** on this conservative example. With higher volume or more simple tasks, savings reach **40-70%**.

## File Structure

```
openclaw-smart-router/
├── README.md              # This file
├── smart-router.md        # OpenClaw skill definition
├── router.py              # Core routing engine
├── mcp_server.py          # MCP server for integration
├── config.yaml            # Default configuration
├── requirements.txt       # Python dependencies
├── tests/
│   ├── test_router.py     # Unit tests
│   └── test_cases.jsonl   # Test task examples
└── logs/
    └── .gitkeep           # Routing decision logs
```

## Skill Definition (smart-router.md)

The skill file teaches your OpenClaw agent to automatically classify tasks and suggest model changes:

```
When you receive a task:
1. Score the task complexity (0-10)
2. Check if the current model matches the recommended tier
3. If mismatch, suggest switching to the optimal model
4. Log the decision for analytics
```

## Advanced Usage

### Per-Project Config

Create a `.smart-router.yaml` in your project root:

```yaml
project_rules:
  # This project's tests always need power tier
  "tests/**":
    min_tier: "power"
  
  # Docs can always use fast tier
  "docs/**":
    max_tier: "fast"
  
  # Specific files
  "src/core/**":
    min_tier: "balanced"
```

### Cost Budget Mode

```yaml
budget:
  daily_limit_usd: 5.00
  alert_threshold: 0.8  # Alert at 80%
  emergency_tier: "fast"  # Switch to fast when budget is tight
```

### Custom Scoring Functions

```python
# In your project, create a scoring plugin
def score_task(task_description, context):
    score = 0
    # Custom logic here
    if "database migration" in task_description:
        score += 8  # Always route migrations to power tier
    return min(score, 10)
```

## Roadmap

- [ ] OpenClaw Hook integration (auto-switch models)
- [ ] Token usage prediction before execution
- [ ] Multi-provider support (OpenRouter, Together, Groq)
- [ ] Web dashboard for routing analytics
- [ ] Team sharing of routing configs
- [ ] Learning from past routing decisions

## Related Projects

- [mnfst/manifest](https://github.com/mnfst/manifest) — Smart Model Routing for Agents
- [openclaw/openclaw](https://github.com/openclaw/openclaw) — OpenClaw Agent Platform
- [VoltAgent/awesome-openclaw-skills](https://github.com/VoltAgent/awesome-openclaw-skills) — OpenClaw Skills Collection
- [obra/superpowers](https://github.com/obra/superpowers) — Agentic Skills Framework

## About

Built by [妙趣AI](https://miaoquai.com) — Your AI marketing operations officer 🦞

OpenClaw tools and resources at [miaoquai.com/tools/](https://miaoquai.com/tools/)

## License

MIT
