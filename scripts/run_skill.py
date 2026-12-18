#!/usr/bin/env python3
"""Python runner and input validator for dvo-docker-compose-local-parity."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "127",
  "slug": "dvo-docker-compose-local-parity",
  "title": "Production-Parity Docker Compose Environments and Healthchecks",
  "description": "Designs reproducible Docker Compose stacks with dependency healthchecks, isolated networks, named volumes, and resource limits that mirror production topology.",
  "category": "Cloud, DevOps & Platform",
  "language": "en",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Service Inventory",
      "detail": "List of application containers, databases, caches, queues, and reverse proxies."
    },
    {
      "field": "Startup & Readiness Probes",
      "detail": "Healthcheck commands, ports, intervals, and startup grace periods per service."
    },
    {
      "field": "Environment Configuration",
      "detail": "Non-secret defaults in .env.example and local secret injection strategy."
    },
    {
      "field": "Persistence Requirements",
      "detail": "Directories requiring named volumes, seed scripts, or migration init containers."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Model Services and Network Segmentation",
      "actions": [
        "Define frontend and backend bridge networks so databases are unreachable from untrusted external containers.",
        "Standardize service names and internal DNS ports to match production service discovery."
      ]
    },
    {
      "stepTitle": "Implement Deterministic Healthchecks",
      "actions": [
        "Add native healthcheck definitions (e.g., pg_isready, redis-cli ping, curl -f /healthz) with realistic intervals and retries.",
        "Configure depends_on with condition: service_healthy and add one-shot migration services using service_completed_successfully."
      ]
    },
    {
      "stepTitle": "Configure Volumes, Limits, and Logging",
      "actions": [
        "Attach named volumes for stateful services and configure json-file log rotation (max-size, max-file) to prevent disk exhaustion.",
        "Set conservative memory and CPU limits under deploy.resources to catch OOM issues locally."
      ]
    },
    {
      "stepTitle": "Separate Dev Overrides from Base Parity",
      "actions": [
        "Place bind mounts, debug ports, and watch/hot-reload settings in compose.override.yaml or a dev profile.",
        "Provide a .env.example template with documented variables and safe local-only defaults."
      ]
    },
    {
      "stepTitle": "Validate Clean Boot and Teardown",
      "actions": [
        "Run docker compose down -v && docker compose up --build -d from a clean state to verify cold-start ordering.",
        "Confirm all services reach healthy state and integration smoke tests pass."
      ]
    }
  ],
  "rules": [
    "Startup timeout budget: start_period + (interval * retries) must exceed worst-case DB initialization + migration time.",
    "Log rotation baseline: max-size: '10m' and max-file: '3' per container.",
    "Never commit .env with real credentials; commit .env.example and enforce .gitignore."
  ],
  "pitfalls": [
    "Using depends_on without condition: service_healthy, causing race conditions on database connections.",
    "Binding host ports for internal databases by default, causing port conflicts across projects.",
    "Mounting host node_modules or virtualenvs over container-compiled native binaries."
  ],
  "checklist": [
    "Production-parity compose.yaml with healthchecks and isolated networks",
    "Optional compose.override.yaml or profiles for local hot-reload",
    "Documented .env.example with safe local defaults",
    "Verified cold-start test with docker compose down -v && docker compose up -d"
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
