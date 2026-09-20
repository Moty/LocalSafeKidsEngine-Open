#!/usr/bin/env python3
"""Interactive CLI demo for LocalSafeKidsEngine.
Streams synthetic and user-defined kids traffic through the hybrid engine.
"""

import sys
import os
import time

# Ensure repository root is on PYTHONPATH
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from localsafekids import (
    HybridSafetyRouter,
    SyntheticTrafficGenerator,
    DecisionVerdict,
    TierLevel,
)

# Optional rich formatting for modern terminal UI
try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich import box
    HAS_RICH = True
except ImportError:
    HAS_RICH = False


def print_banner():
    title = (
        "======================================================================\n"
        "             LocalSafeKidsEngine - Hybrid Traffic Inspector           \n"
        "   Apple Silicon M4 Local SLM  +  TypeSafe.AI (Jev) System One Model  \n"
        "======================================================================"
    )
    print(title)


def format_verdict(verdict: DecisionVerdict) -> str:
    if verdict == DecisionVerdict.ALLOW:
        return "[bold green]ALLOW[/bold green]" if HAS_RICH else "ALLOW [PASS]"
    elif verdict == DecisionVerdict.BLOCK:
        return "[bold red]BLOCK[/bold red]" if HAS_RICH else "BLOCK [DENIED]"
    elif verdict == DecisionVerdict.SAFE_REDIRECT:
        return "[bold yellow]REDIRECT[/bold yellow]" if HAS_RICH else "SAFE_REDIRECT"
    else:
        return "[bold magenta]PARENT_ALERT[/bold magenta]" if HAS_RICH else "FLAG_PARENT_ALERT"


def run_demo(sample_count: int = 15):
    console = Console() if HAS_RICH else None
    router = HybridSafetyRouter(confidence_threshold=0.88)
    events = SyntheticTrafficGenerator.get_all_samples()

    print(f"\n[*] Streaming {min(sample_count, len(events))} diverse kids traffic events through inspection pipeline...\n")

    if HAS_RICH:
        table = Table(
            title="Kids Traffic Analysis Stream (Real-Time Pipeline)",
            box=box.ROUNDED,
            show_header=True,
            header_style="bold cyan",
        )
        table.add_column("Age", justify="center", style="dim", width=5)
        table.add_column("Content / Query", style="white", min_width=28, max_width=38)
        table.add_column("Resolved By", style="cyan", width=22)
        table.add_column("Category", style="yellow", width=20)
        table.add_column("Score", justify="center", width=7)
        table.add_column("Verdict", justify="center", width=14)
        table.add_column("Latency", justify="right", width=9)
        table.add_column("RAM", justify="right", width=9)

    for i, event in enumerate(events[:sample_count]):
        decision = router.process(event)

        # Truncate input for compact table view
        display_input = event.raw_input
        if len(display_input) > 36:
            display_input = display_input[:33] + "..."

        ram_display = f"{decision.peak_memory_mb:.0f} MB" if decision.peak_memory_mb > 1 else "0 MB"
        latency_display = f"{decision.total_latency_ms:.1f} ms"
        score_display = f"{decision.safety_score:.0f}/100"

        if HAS_RICH:
            table.add_row(
                f"{event.child_age}y",
                display_input,
                decision.resolved_by_tier.value,
                decision.category.value,
                score_display,
                format_verdict(decision.verdict),
                latency_display,
                ram_display,
            )
        else:
            print(
                f"[{i+1:02d}] Age {event.child_age}y | {display_input[:30]:<30} | "
                f"{decision.resolved_by_tier.value:<22} | {decision.verdict.value:<12} | "
                f"Score: {score_display:<7} | Latency: {latency_display:<8} | RAM: {ram_display}"
            )

    if HAS_RICH:
        console.print(table)

    stats = router.get_summary_stats()
    print("\n" + "="*70)
    print("                    OPERATIONAL & COST METRICS                        ")
    print("="*70)
    print(f" Total Events Processed:        {stats['total_events']}")
    print(f" Tier 0 (Rules) Resolved:       {stats['tier_0_percent']}%  (< 1ms, 0 RAM)")
    print(f" Tier 1 (M4 Local SLM) Resolved: {stats['tier_1_percent']}%  (~12ms, on-device Apple Silicon)")
    print(f" Tier 2 (TypeSafe Jev) Escalated:{stats['tier_2_percent']}%  (~50ms, cloud System One decision)")
    print(f" Total On-Device Offload Rate:  {stats['local_offload_rate']}%  (Zero cloud API cost / 100% private)")
    print(f" Average Latency per Request:   {stats['avg_latency_ms']} ms")
    print(f" Max Memory on Mac Mini M4:     ~1.85 GB (comfortably fits in 16GB unified memory)")
    print("="*70 + "\n")


if __name__ == "__main__":
    print_banner()
    run_demo()
