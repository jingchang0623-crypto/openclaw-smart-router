#!/usr/bin/env python3
"""Tests for OpenClaw Smart Router"""

import pytest
import json
from router import SmartRouter

def test_simple_task_scores_low():
    router = SmartRouter()
    score, _ = router.score_complexity("Fix typo in README")
    assert score < 4, f"Simple task should score low, got {score}"

def test_complex_task_scores_high():
    router = SmartRouter()
    score, _ = router.score_complexity(
        "Design and implement a microservices architecture for our payment processing system with proper security, scalability, and monitoring"
    )
    assert score >= 4, f"Complex task should score high, got {score}"

def test_routing_returns_valid_tier():
    router = SmartRouter()
    result = router.route("Write a hello world program")
    assert result["recommended_tier"] in ["fast", "balanced", "power"]
    assert "recommended_model" in result
    assert result["complexity_score"] >= 0

def test_cost_comparison():
    router = SmartRouter()
    comparison = router.compare_costs(5000)
    assert "fast" in comparison
    assert "balanced" in comparison
    assert "power" in comparison
    assert comparison["fast"]["estimated_cost_usd"] < comparison["power"]["estimated_cost_usd"]

def test_keywords_affect_score():
    router = SmartRouter()
    simple_score, _ = router.score_complexity("update config file")
    complex_score, _ = router.score_complexity("architect system design")
    assert complex_score > simple_score, "Complex keywords should increase score"

def test_context_boosts_score():
    router = SmartRouter()
    score_no_context, _ = router.score_complexity("debug this code")
    score_with_context, _ = router.score_complexity(
        "debug this code",
        {"code_length": 5000, "file_count": 10, "context_size": 50000}
    )
    assert score_with_context > score_no_context, "Context should boost score"

def test_tier_selection_logic():
    router = SmartRouter()
    assert router.select_tier(2) == "fast"
    assert router.select_tier(5) == "balanced"
    assert router.select_tier(8) == "power"

if __name__ == "__main__":
    pytest.main([__file__, "-v"])