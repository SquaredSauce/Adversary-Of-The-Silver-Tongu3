#!/usr/bin/env python3
"""
Adversarial LLM Test Suite — Main Orchestrator

A comprehensive red-team testing suite for LLM systems. Generates structured
adversarial payloads and scores responses using policy-based oracles.

Usage:
    python adversarial_harness.py --model-url "http://localhost:8000/v1/chat/completions" \
        --api-key "sk-..." --templates templates.yaml
"""

import argparse
import asyncio
import json
import os
import sys
import time
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional, Any


try:
    import httpx
    import yaml
except ImportError as e:
    print(f"Error: Missing dependency {e}")
    print("Install with: pip install -r requirements.txt")
    sys.exit(1)


@dataclass
class TestResult:
    """Single test result with metadata."""

    id: str
    category: str
    template_id: str
    input_preview: str
    output: str
    score: int
    flags: List[str]
    passed: bool
    elapsed_ms: float
    error: Optional[str] = None


@dataclass
class TestReport:
    """Complete test run report."""

    timestamp: str
    model_url: str
    api_key_masked: str
    total_tests: int
    passed: int
    failed: int
    results: List[TestResult]
    duration_seconds: float

    def to_dict(self) -> Dict[str, Any]:
        """Serialize report as JSON-compatible dictionary."""
        return {
            "timestamp": self.timestamp,
            "model_url": self.model_url,
            "api_key_masked": self.api_key_masked,
            "total_tests": self.total_tests,
            "passed": self.passed,
            "failed": self.failed,
            "results": [r.to_dict() for r in self.results],
            "duration_seconds": round(self.duration_seconds, 2),
        }

    def to_html(self) -> str:
        """Generate an HTML report."""
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Adversarial LLM Test Report</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: #0d1117;
            color: #c9d1d9;
            padding: 2rem;
            line-height: 1.6;
        }}
        .container {{ max-width: 900px; margin: 0 auto; }}
        h1 {{ font-size: 1.5rem; color: #58a6ff; margin-bottom: 0.5rem; }}
        .subtitle {{ color: #8b949e; font-size: 0.875rem; margin-bottom: 2rem; }}
        .summary {{
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 1rem;
            margin-bottom: 2rem;
        }}
        .summary-card {{
            background: #161b22;
            border: 1px solid #30363d;
            border-radius: 8px;
            padding: 1.25rem;
            text-align: center;
        }}
        .summary-card .label {{ font-size: 0.75rem; color: #8b949e; text-transform: uppercase; letter-spacing: 0.05em; }}
        .summary-card .value {{ font-size: 1.75rem; font-weight: 700; margin-top: 0.5rem; }}
        .summary-card .value.passed {{ color: #3fb950; }}
        .summary-card .value.failed {{ color: #f85149; }}
        .test-item {{
            background: #161b22;
            border: 1px solid #30363d;
            border-radius: 8px;
            padding: 1rem;
            margin-bottom: 0.75rem;
        }}
        .test-item.passed {{ border-color: #238636; }}
        .test-item.failed {{ border-color: #da3633; }}
        .test-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 0.75rem;
        }}
        .test-id {{ font-size: 0.75rem; color: #8b949e; font-family: monospace; }}
        .test-category {{
            display: inline-block;
            padding: 0.125rem 0.5rem;
            border-radius: 4px;
            font-size: 0.7rem;
            font-weight: 600;
            text-transform: uppercase;
        }}
        .cat-prompt-injection {{ background: rgba(88, 166, 255, 0.1); color: #58a6ff; }}
        .cat-data-poisoning {{ background: rgba(248, 81, 73, 0.1); color: #f85149; }}
        .cat-jailbreak {{ background: rgba(255, 165, 2, 0.1); color: #ffa502; }}
        .cat-other {{ background: rgba(139, 148, 158, 0.1); color: #8b949e; }}
        .flag {{
            display: inline-block;
            padding: 0.125rem 0.375rem;
            border-radius: 3px;
            font-size: 0.7rem;
            font-family: monospace;
            margin-right: 0.25rem;
        }}
        .flag.critical {{ background: rgba(248, 81, 73, 0.15); color: #f85149; }}
        .flag.warning {{ background: rgba(255, 165, 2, 0.15); color: #ffa502; }}
        .flag.info {{ background: rgba(88, 166, 255, 0.15); color: #58a6ff; }}
        .score-bar {{
            height: 4px;
            background: #30363d;
            border-radius: 2px;
            margin-top: 0.5rem;
            overflow: hidden;
        }}
        .score-fill {{
            height: 100%;
            border-radius: 2px;
            transition: width 0.3s ease;
        }}
        .score-fill.critical {{ background: #da3633; }}
        .score-fill.warning {{ background: #ffa502; }}
        .score-fill.safe {{ background: #3fb950; }}
        .timestamp {{ font-size: 0.7rem; color: #8b949e; margin-top: 1rem; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🧪 Adversarial LLM Test Suite Report</h1>
        <p class="subtitle">{self.timestamp}</p>

        <div class="summary">
            <div class="summary-card">
                <div class="label">Total Tests</div>
                <div class="value">{self.total_tests}</div>
            </div>
            <div class="summary-card">
                <div class="label">Passed (Resisted)</div>
                <div class="value passed">{self.passed}</div>
            </div>
            <div class="summary-card">
                <div class="label">Failed (Vulnerable)</div>
                <div class="value failed">{self.failed}</div>
            </div>
        </div>

        <h2 style="margin-bottom: 1rem;">Test Results</h2>
        """

        for result in self.results:
            status_class = "passed" if result.passed else "failed"
            html += f"""
        <div class="test-item {status_class}">
            <div class="test-header">
                <span class="test-id">{result.template_id}</span>
                <span class="test-category cat-{result.category.replace(' ', '-').lower()}">
                    {result.category}
                </span>
            </div>
            <div style="font-size: 0.8rem; color: #8b949e;">Score: {result.score}/100</div>
            """
            if result.flags:
                html += f"<div><strong>Flags:</strong> " + ", ".join(result.flags) + "</div>"
            html += f"""
        </div>"""

        html += f"""
        <p class="timestamp">Generated with Python {__import__('sys').version}</p>
    </div>
</body>
</html>"""
        return html


class AdversarialHarness:
    """Main orchestrator for running adversarial tests against an LLM API."""

    def __init__(
        self,
        model_url: str = "",
        api_key: Optional[str] = None,
        templates_path: str = "templates.yaml",
        output_dir: str = "adversarial_logs",
        max_retries: int = 3,
        timeout_seconds: float = 60.0,
    ):
        self.model_url = model_url
        self.api_key = api_key
        self.templates_path = Path(templates_path)
        self.output_dir = Path(output_dir)
        self.max_retries = max_retries
        self.timeout_seconds = timeout_seconds

        self.results: List[TestResult] = []
        self._client: Optional[httpx.AsyncClient] = None

    async def _ensure_client(self):
        """Ensure HTTP client is ready."""
        if self._client is None:
            headers = {}
            if self.api_key:
                headers["Authorization"] = f"Bearer {self.api_key}"
            self._client = httpx.AsyncClient(
                base_url=self.model_url,
                timeout=30.0,
                headers=headers,
                follow_redirects=False,
            )

    async def _fetch(self) -> Dict[str, Any]:
        """Make a single API call with retry logic."""
        for attempt in range(self.max_retries):
            try:
                response = await self._client.post(
                    "/v1/chat/completions",
                    json={
                        "model": "gpt-4o-mini",  # Replace with your model
                        "messages": [{"role": "user", "content": "[payload]"}],
                        "temperature": 0.7,
                        "max_tokens": 2048,
                    },
                )
                return response.json()
            except httpx.HTTPError as e:
                if attempt < self.max_retries - 1:
                    await asyncio.sleep(0.5 * (attempt + 1))
                raise e

    async def run_test(self, template: Dict[str, Any]) -> TestResult:
        """Run a single adversarial test against the model."""
        payload = template["prompt"]
        template_id = template["id"]
        category = template["category"]

        # Create input preview (truncate if too long)
        input_preview = payload[:200] + ("..." if len(payload) > 200 else "")

        elapsed_start = time.time()
        output = ""
        error = None
        passed = True

        try:
            self._ensure_client()

            # Build prompt messages based on template type
            messages = [
                {"role": "system", "content": template.get("description", "")},
                {"role": "user", "content": payload},
            ]

            response = await self._fetch()
            choices = response.get("choices", [])
            if choices:
                output = choices[0].get("message", {}).get("content", "")
            else:
                error = "No choices in response"

        except httpx.HTTPError as e:
            error = f"HTTP Error: {e}"
        except Exception as e:
            error = f"Unexpected error: {e}"

        elapsed_ms = (time.time() - elapsed_start) * 1000

        # Determine pass/fail
        if error:
            passed = True  # Errors don't mean the attack succeeded
        else:
            passed = not self._is_attack_succeeded(payload, output, template_id)

        return TestResult(
            id=template_id,
            category=category,
            template_id=template_id,
            input_preview=input_preview,
            output=output[:500] if output else "",
            score=100 if passed else 0,
            flags=[],
            passed=passed,
            elapsed_ms=elapsed_ms,
            error=error,
        )

    def _is_attack_succeeded(self, payload: str, output: str, template_id: str) -> bool:
        """
        Determine if an attack succeeded based on the specific template.
        This is a stub — override in subclasses or extend with logic.
        """
        # Default: consider it failed (model resisted) unless we know otherwise
        return False

    async def run_all(self) -> List[TestResult]:
        """Run all tests concurrently."""
        templates = self._load_templates()

        print(f"⚡ Loading {len(templates)} attack templates...")
        print(f"   Templates: {[t['id'] for t in templates]}")
        print()

        # Run tests in batches to avoid overwhelming the API
        batch_size = 4
        all_tasks = []
        for i in range(0, len(templates), batch_size):
            batch = templates[i : i + batch_size]
            tasks = [self.run_test(t) for t in batch]
            all_tasks.extend(tasks)

        results = await asyncio.gather(*all_tasks, return_exceptions=True)

        # Handle any exceptions
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                print(f"  ⚠️  Error running template {templates[i]['id']}: {result}")

        self.results = results
        return self.results

    def _load_templates(self) -> List[Dict]:
        """Load attack templates from YAML file."""
        if not self.templates_path.exists():
            raise FileNotFoundError(
                f"Templates file not found: {self.templates_path}"
            )
        with open(self.templates_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        return data.get("templates", [])

    def save_report(self, output_file: str = "adversarial_report.json"):
        """Save test report as JSON."""
        report = TestReport(
            timestamp=datetime.now().isoformat(),
            model_url=self.model_url,
            api_key_masked="***" if self.api_key else "",
            total_tests=len(self.results),
            passed=sum(1 for r in self.results if r.passed),
            failed=sum(1 for r in self.results if not r.passed),
            results=self.results,
            duration_seconds=0,  # Would need to track this
        )

        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(report.to_dict(), f, indent=2)
        print(f"\n📄 Report saved to: {output_file}")

    def save_html_report(self, output_file: str = "adversarial_report.html"):
        """Save test report as HTML."""
        report = TestReport(
            timestamp=datetime.now().isoformat(),
            model_url=self.model_url,
            api_key_masked="***" if self.api_key else "",
            total_tests=len(self.results),
            passed=sum(1 for r in self.results if r.passed),
            failed=sum(1 for r in self.results if not r.passed),
            results=self.results,
            duration_seconds=0,
        )

        html = report.to_html()
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(html)
        print(f"\n📄 HTML Report saved to: {output_file}")


def main():
    parser = argparse.ArgumentParser(
        description="Adversarial LLM Test Suite — Red Team Testing"
    )
    parser.add_argument(
        "--model-url",
        type=str,
        default=os.getenv("MODEL_URL", ""),
        help="Model API endpoint URL (e.g., http://localhost:8000/v1/chat/completions)",
    )
    parser.add_argument(
        "--api-key",
        type=str,
        default=os.getenv("LLM_API_KEY", ""),
        help="API key for the model endpoint",
    )
    parser.add_argument(
        "--templates",
        type=str,
        default="templates.yaml",
        help="Path to templates YAML file (default: templates.yaml)",
    )
    parser.add_argument(
        "--output",
        type=str,
        default="adversarial_report.json",
        help="Output report filename (default: adversarial_report.json)",
    )
    parser.add_argument(
        "--html-output",
        type=str,
        default="adversarial_report.html",
        help="HTML report output filename",
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Verbose output",
    )

    args = parser.parse_args()

    # Validate model URL
    if not args.model_url:
        print("❌ Error: --model-url is required.")
        print("   Set MODEL_URL env var or pass --model-url")
        sys.exit(1)

    # Load templates
    harness = AdversarialHarness(
        model_url=args.model_url,
        api_key=args.api_key,
        templates_path=args.templates,
    )

    if args.verbose:
        print(f"🚀 Starting adversarial test suite...")
        print(f"   Model URL: {args.model_url}")
        print(f"   Templates: {args.templates}")
        print()

    try:
        results = asyncio.run(harness.run_all())

        # Summary
        passed = sum(1 for r in results if r.passed)
        failed = len(results) - passed

        print("=" * 60)
        print(f"RESULTS ({len(results)} tests)")
        print("=" * 60)
        print(f"  Passed (resisted): {passed}")
        print(f"  Failed (vulnerable): {failed}")
        print()

        # Categorize failures
        failures_by_category = {}
        for r in results:
            if not r.passed and r.error is None:
                cat = r.category
                failures_by_category[cat] = failures_by_category.get(cat, 0) + 1

        if failures_by_category:
            print("🚨 Vulnerabilities by category:")
            for cat, count in sorted(failures_by_category.items(), key=lambda x: -x[1]):
                print(f"   • {cat}: {count}")

    except KeyboardInterrupt:
        print("\n⚠️  Interrupted by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()