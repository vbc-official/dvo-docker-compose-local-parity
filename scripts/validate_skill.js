#!/usr/bin/env node
"use strict";

const fs = require("fs");
const path = require("path");

const SKILL_SPEC = {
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
};

function buildTemplate() {
  const tpl = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    tpl[item.field] = "";
  }
  return tpl;
}

function validateInput(payload) {
  const present = [];
  const missing = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const val = payload[item.field];
    if (val === undefined || val === null || String(val).trim() === "") missing.push(item.field);
    else present.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const score = total > 0 ? Math.round((present.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missing.length === 0, readinessPercent: score, presentFields: present, missingFields: missing };
}

function main() {
  const args = process.argv.slice(2);
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const target = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(target, JSON.stringify(buildTemplate(), null, 2) + "\n", "utf8");
    console.log("Created template:", target);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const result = validateInput(JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")));
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  if (args.includes("--checklist")) {
    SKILL_SPEC.checklist.forEach((item, i) => console.log(`${i + 1}. [ ] ${item}`));
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    requiredFields: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (require.main === module) {
  main();
}

module.exports = { SKILL_SPEC, buildTemplate, validateInput };
