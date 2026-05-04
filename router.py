#!/usr/bin/env python3
"""
OpenClaw Smart Router - Intelligent model routing for cost optimization
By 妙趣AI (miaoquai.com)
"""

import argparse
import json
import yaml
import re
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import os

# Default configuration
DEFAULT_CONFIG = {
    "tiers": {
        "fast": {
            "models": ["claude-haiku-4-5-20250514", "gpt-4o-mini"],
            "max_tokens": 8192,
            "cost_per_1m_input": 0.80,
            "cost_per_1m_output": 4.00,
            "description": "Quick tasks: edits, formatting, simple Q&A"
        },
        "balanced": {
            "models": ["claude-sonnet-4-20250514", "gpt-4o"],
            "max_tokens": 16384,
            "cost_per_1m_input": 3.00,
            "cost_per_1m_output": 15.00,
            "description": "Medium tasks: coding, analysis, writing"
        },
        "power": {
            "models": ["claude-opus-4-20250115", "o1"],
            "max_tokens": 32768,
            "cost_per_1m_input": 15.00,
            "cost_per_1m_output": 75.00,
            "description": "Complex tasks: architecture, research, multi-step reasoning"
        }
    },
    "routing": {
        "fast_threshold": 4,
        "power_threshold": 7,
        "code_length_boost": 0.01,
        "context_size_boost": 0.005,
        "reasoning_keywords_boost": 2,
        "complex_keywords": [
            "architect", "optimize", "debug complex", "multi-step",
            "analyze and compare", "refactor entire", "design system", "security audit"
        ],
        "simple_keywords": [
            "format", "rename", "fix typo", "add comment", "sort", "convert"
        ]
    }
}

class SmartRouter:
    """Intelligent model router that analyzes task complexity and selects optimal model."""
    
    def __init__(self, config_path: Optional[str] = None):
        self.config = self._load_config(config_path)
        self.log_file = Path("logs/routing_decisions.jsonl")
        self.log_file.parent.mkdir(exist_ok=True)
    
    def _load_config(self, config_path: Optional[str]) -> Dict:
        """Load configuration from YAML file or use defaults."""
        if config_path and Path(config_path).exists():
            with open(config_path) as f:
                return yaml.safe_load(f)
        return DEFAULT_CONFIG
    
    def score_complexity(self, task: str, context: Dict = None) -> Tuple[int, Dict]:
        """
        Score task complexity from 0-10.
        
        Returns: (score, breakdown_dict)
        """
        score = 0
        breakdown = {}
        
        routing = self.config["routing"]
        
        # 1. Task description length (weight 0.3)
        desc_len = len(task)
        base_score = min(desc_len / 100, 3)  # Cap at 3
        score += base_score * 0.3
        breakdown["description_length"] = base_score
        
        # 2. Keyword matching (weight 0.3)
        keyword_score = 0
        for kw in routing["complex_keywords"]:
            if kw.lower() in task.lower():
                keyword_score += routing["reasoning_keywords_boost"]
        for kw in routing["simple_keywords"]:
            if kw.lower() in task.lower():
                keyword_score -= 1
        
        keyword_score = max(0, min(keyword_score, 5))
        score += keyword_score * 0.3
        breakdown["keyword_match"] = keyword_score
        
        # 3. Context analysis (if provided)
        if context:
            # Code length boost
            code_len = context.get("code_length", 0)
            code_boost = min(code_len * routing["code_length_boost"], 2)
            score += code_boost
            breakdown["code_context"] = code_boost
            
            # File count
            file_count = context.get("file_count", 1)
            file_score = min(file_count / 5, 1)
            score += file_score
            breakdown["file_count"] = file_score
            
            # Context size
            context_kb = context.get("context_size", 0) / 1024
            context_boost = min(context_kb * routing["context_size_boost"], 1)
            score += context_boost
            breakdown["context_size"] = context_boost
        
        score = min(max(round(score), 0), 10)
        breakdown["total_score"] = score
        
        return score, breakdown
    
    def select_tier(self, score: int) -> str:
        """Select model tier based on complexity score."""
        routing = self.config["routing"]
        
        if score < routing["fast_threshold"]:
            return "fast"
        elif score >= routing["power_threshold"]:
            return "power"
        else:
            return "balanced"
    
    def get_model(self, tier: str, provider_index: int = 0) -> Dict:
        """Get model info for the selected tier."""
        tier_config = self.config["tiers"][tier]
        model_name = tier_config["models"][provider_index]
        return {
            "model": model_name,
            "tier": tier,
            "max_tokens": tier_config["max_tokens"],
            "cost_per_1m_input": tier_config["cost_per_1m_input"],
            "cost_per_1m_output": tier_config["cost_per_1m_output"],
            "description": tier_config["description"]
        }
    
    def route(self, task: str, context: Dict = None) -> Dict:
        """
        Main routing function: analyze task and return recommended model.
        """
        score, breakdown = self.score_complexity(task, context)
        tier = self.select_tier(score)
        model_info = self.get_model(tier)
        
        result = {
            "task": task[:100] + "..." if len(task) > 100 else task,
            "complexity_score": score,
            "score_breakdown": breakdown,
            "recommended_tier": tier,
            "recommended_model": model_info["model"],
            "model_description": model_info["description"],
            "timestamp": datetime.now().isoformat()
        }
        
        # Log the decision
        self._log_decision(result)
        
        return result
    
    def _log_decision(self, decision: Dict):
        """Log routing decision for analytics."""
        with open(self.log_file, "a") as f:
            f.write(json.dumps(decision) + "\n")
    
    def estimate_cost(self, estimated_tokens: int, tier: str) -> Dict:
        """Estimate cost for a given token count and tier."""
        tier_config = self.config["tiers"][tier]
        
        input_tokens = int(estimated_tokens * 0.7)
        output_tokens = int(estimated_tokens * 0.3)
        
        input_cost = (input_tokens / 1_000_000) * tier_config["cost_per_1m_input"]
        output_cost = (output_tokens / 1_000_000) * tier_config["cost_per_1m_output"]
        total_cost = input_cost + output_cost
        
        return {
            "tier": tier,
            "model": tier_config["models"][0],
            "estimated_input_tokens": input_tokens,
            "estimated_output_tokens": output_tokens,
            "estimated_cost_usd": round(total_cost, 4)
        }
    
    def compare_costs(self, tokens: int) -> Dict:
        """Compare costs across all tiers for the same task."""
        comparison = {}
        for tier in ["fast", "balanced", "power"]:
            comparison[tier] = self.estimate_cost(tokens, tier)
        
        # Calculate savings
        baseline = comparison["power"]["estimated_cost_usd"]
        for tier, cost_info in comparison.items():
            cost_info["savings_vs_power"] = round(
                (baseline - cost_info["estimated_cost_usd"]) / baseline * 100, 1
            ) if baseline > 0 else 0
        
        return comparison
    
    def generate_report(self, days: int = 7) -> Dict:
        """Generate cost savings report from logged decisions."""
        if not self.log_file.exists():
            return {"error": "No routing decisions logged yet"}
        
        decisions = []
        cutoff = datetime.now().timestamp() - (days * 86400)
        
        with open(self.log_file) as f:
            for line in f:
                try:
                    dec = json.loads(line)
                    dec_time = datetime.fromisoformat(dec["timestamp"]).timestamp()
                    if dec_time >= cutoff:
                        decisions.append(dec)
                except:
                    continue
        
        # Count tier usage
        tier_counts = {"fast": 0, "balanced": 0, "power": 0}
        for dec in decisions:
            tier_counts[dec["recommended_tier"]] += 1
        
        total = len(decisions)
        
        # Estimate savings
        avg_tokens = 5000  # Assume average task
        comparison = self.compare_costs(avg_tokens)
        
        # Calculate actual savings
        baseline_cost = comparison["power"]["estimated_cost_usd"] * total
        routed_cost = (
            tier_counts["fast"] * comparison["fast"]["estimated_cost_usd"] +
            tier_counts["balanced"] * comparison["balanced"]["estimated_cost_usd"] +
            tier_counts["power"] * comparison["power"]["estimated_cost_usd"]
        )
        
        savings_percent = round((baseline_cost - routed_cost) / baseline_cost * 100, 1) if baseline_cost > 0 else 0
        
        return {
            "period_days": days,
            "total_tasks": total,
            "tier_distribution": {
                tier: {"count": count, "percent": round(count/total*100, 1) if total > 0 else 0}
                for tier, count in tier_counts.items()
            },
            "estimated_baseline_cost_usd": round(baseline_cost, 2),
            "estimated_actual_cost_usd": round(routed_cost, 2),
            "estimated_savings_usd": round(baseline_cost - routed_cost, 2),
            "savings_percent": savings_percent
        }


def main():
    parser = argparse.ArgumentParser(description="OpenClaw Smart Router - Intelligent model routing")
    parser.add_argument("task", nargs="?", help="Task description to analyze")
    parser.add_argument("--config", default="config.yaml", help="Config file path")
    parser.add_argument("--context", help="JSON context data")
    parser.add_argument("--file", help="JSONL file with tasks to batch analyze")
    parser.add_argument("--report", action="store_true", help="Generate cost savings report")
    parser.add_argument("--days", type=int, default=7, help="Report period in days")
    parser.add_argument("--compare", type=int, help="Compare costs for given token count")
    
    args = parser.parse_args()
    
    router = SmartRouter(args.config)
    
    if args.report:
        report = router.generate_report(args.days)
        print(json.dumps(report, indent=2))
        return
    
    if args.compare:
        comparison = router.compare_costs(args.compare)
        print(json.dumps(comparison, indent=2))
        return
    
    if args.file:
        # Batch analyze
        results = []
        with open(args.file) as f:
            for line in f:
                task_data = json.loads(line)
                result = router.route(task_data.get("task", ""), task_data.get("context"))
                results.append(result)
        print(json.dumps(results, indent=2))
        return
    
    if args.task:
        context = json.loads(args.context) if args.context else None
        result = router.route(args.task, context)
        print(json.dumps(result, indent=2))
        return
    
    # Demo mode
    demo_tasks = [
        "Fix typo in README.md",
        "Write a function to validate email addresses",
        "Design a microservices architecture for a payment system",
        "Add comments to the authentication module",
        "Analyze and optimize the database query performance"
    ]
    
    print("🦞 OpenClaw Smart Router Demo\n")
    print("=" * 60)
    
    for task in demo_tasks:
        result = router.route(task)
        print(f"\nTask: {task}")
        print(f"Score: {result['complexity_score']}/10")
        print(f"Tier: {result['recommended_tier']}")
        print(f"Model: {result['recommended_model']}")
    
    # Cost comparison
    print("\n" + "=" * 60)
    print("\n💰 Cost Comparison (5,000 tokens):")
    comparison = router.compare_costs(5000)
    for tier, info in comparison.items():
        print(f"\n{tier.upper()}: {info['model']}")
        print(f"  Cost: ${info['estimated_cost_usd']}")
        print(f"  Savings vs power: {info['savings_vs_power']}%")


if __name__ == "__main__":
    main()