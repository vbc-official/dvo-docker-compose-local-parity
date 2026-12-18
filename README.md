# Production-Parity Docker Compose Environments and Healthchecks (Môi trường Docker Compose đồng nhất Production và Healthcheck)

> **Category / Danh mục:** Cloud, DevOps & Platform | **Repository:** `vbc-official/dvo-docker-compose-local-parity` | **License:** MIT

- **EN:** Designs reproducible Docker Compose stacks with dependency healthchecks, isolated networks, named volumes, and resource limits that mirror production topology.
- **VI:** **Môi trường Docker Compose đồng nhất Production và Healthcheck** - Thiết kế stack Docker Compose tái lập dễ dàng với healthcheck phụ thuộc, mạng cô lập, named volume và giới hạn tài nguyên phản ánh đúng kiến trúc production.

---

## 1. Overview & Core Capabilities / Tổng quan & Chức năng

This bilingual SEO skill equips AI agents and practitioners with a complete, repeatable execution workflow for **Production-Parity Docker Compose Environments and Healthchecks** (**Môi trường Docker Compose đồng nhất Production và Healthcheck**):
1. **Input Schema Enforcement / Kiểm tra đầu vào:** Validates 4 required input fields before execution begins.
2. **Structured 5-Step Workflow / Quy trình 5 bước chuẩn:** Guides execution from discovery and standards checks through final deliverable generation.
3. **Guardrails & Quality Gate / Kiểm soát chất lượng:** Enforces domain rules, highlights common failure modes, and provides a 4-item verification checklist.

## 2. When to Use & Sample Prompts / Khi nào sử dụng & Câu lệnh mẫu

- Local development relies on 'works on my machine' host installations that drift from staging and production.
- Services fail on startup because depends_on waits for container start rather than database or broker readiness.
- Developers need a single command to spin up app, database, cache, and migrations consistently.

**Sample Prompts (EN / VI):**
- *"Use `dvo-docker-compose-local-parity` to execute Production-Parity Docker Compose Environments and Healthchecks for my current project."*
- *"Áp dụng skill `dvo-docker-compose-local-parity` (Môi trường Docker Compose đồng nhất Production và Healthcheck) cho dự án hiện tại và xuất checklist nghiệm thu."*
- *"Generate the required input template and verification checklist for Production-Parity Docker Compose Environments and Healthchecks."*

## 3. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn

- Use condition: service_healthy in depends_on so dependent services wait for real readiness probes.
- Separate persistent state into named volumes and mount source code with delegated/cached options only in dev overrides.
- Keep base compose.yaml production-like and isolate developer hot-reload ergonomics in compose.override.yaml.

## 4. Required Inputs / Dữ liệu đầu vào

| Input Field | Requirement & Format |
| :--- | :--- |
| **Service Inventory** | List of application containers, databases, caches, queues, and reverse proxies. |
| **Startup & Readiness Probes** | Healthcheck commands, ports, intervals, and startup grace periods per service. |
| **Environment Configuration** | Non-secret defaults in .env.example and local secret injection strategy. |
| **Persistence Requirements** | Directories requiring named volumes, seed scripts, or migration init containers. |

**Sample JSON Payload (`input.json`):**
```json
{
  "Service Inventory": "<List of application containers, databases, cache>",
  "Startup & Readiness Probes": "<Healthcheck commands, ports, intervals, and star>",
  "Environment Configuration": "<Non-secret defaults in .env.example and local se>",
  "Persistence Requirements": "<Directories requiring named volumes, seed script>"
}
```

## 5. Step-by-Step Workflow / Quy trình thực hiện từng bước

### Step 1: Model Services and Network Segmentation
  - Define frontend and backend bridge networks so databases are unreachable from untrusted external containers.
  - Standardize service names and internal DNS ports to match production service discovery.

### Step 2: Implement Deterministic Healthchecks
  - Add native healthcheck definitions (e.g., pg_isready, redis-cli ping, curl -f /healthz) with realistic intervals and retries.
  - Configure depends_on with condition: service_healthy and add one-shot migration services using service_completed_successfully.

### Step 3: Configure Volumes, Limits, and Logging
  - Attach named volumes for stateful services and configure json-file log rotation (max-size, max-file) to prevent disk exhaustion.
  - Set conservative memory and CPU limits under deploy.resources to catch OOM issues locally.

### Step 4: Separate Dev Overrides from Base Parity
  - Place bind mounts, debug ports, and watch/hot-reload settings in compose.override.yaml or a dev profile.
  - Provide a .env.example template with documented variables and safe local-only defaults.

### Step 5: Validate Clean Boot and Teardown
  - Run docker compose down -v && docker compose up --build -d from a clean state to verify cold-start ordering.
  - Confirm all services reach healthy state and integration smoke tests pass.

## 6. Rules, Formulas & Guardrails / Quy tắc & Định mức kiểm soát

- Startup timeout budget: start_period + (interval * retries) must exceed worst-case DB initialization + migration time.
- Log rotation baseline: max-size: '10m' and max-file: '3' per container.
- Never commit .env with real credentials; commit .env.example and enforce .gitignore.

## 7. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu

### Common Pitfalls to Avoid
- [!] Using depends_on without condition: service_healthy, causing race conditions on database connections.
- [!] Binding host ports for internal databases by default, causing port conflicts across projects.
- [!] Mounting host node_modules or virtualenvs over container-compiled native binaries.

### Verification Checklist
- [ ] Production-parity compose.yaml with healthchecks and isolated networks
- [ ] Optional compose.override.yaml or profiles for local hot-reload
- [ ] Documented .env.example with safe local defaults
- [ ] Verified cold-start test with docker compose down -v && docker compose up -d

## 8. Installation & Repository Layout / Hướng dẫn Cài đặt & Cấu trúc Kho

### Quick Install / Cài đặt nhanh
```bash
git clone https://github.com/vbc-official/dvo-docker-compose-local-parity.git
```

- **Antigravity Plugin:** Copy this repository into `%USERPROFILE%\.gemini\config\plugins\dvo-docker-compose-local-parity` (Windows) or `~/.gemini/config/plugins/dvo-docker-compose-local-parity` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** Copy `skills/dvo-docker-compose-local-parity/` into `.agents/skills/dvo-docker-compose-local-parity` or `.claude/skills/dvo-docker-compose-local-parity`.

### Repository Layout / Cấu trúc tệp
```text
dvo-docker-compose-local-parity/
├── SKILL.md                              # Bilingual EN/VI agent instruction specification
├── skills/dvo-docker-compose-local-parity/SKILL.md         # Plugin-compatible skill path
├── plugin.json                           # Antigravity plugin manifest
├── README.md                             # Bilingual EN/VI user & SEO guide
└── assets/icon.svg
```

## License / Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
