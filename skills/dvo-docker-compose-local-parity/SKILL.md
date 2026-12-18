---
name: dvo-docker-compose-local-parity
description: >-
  Use when: Local development relies on 'works on my machine' host installations that drift from staging and production. Designs reproducible Docker Compose stacks with dependency healthchecks, isolated networks, named volumes, and resource limits that mirror production topology. Produces: Production-parity compose.yaml with healthchecks and isolated networks. | Kích hoạt khi cần: Môi trường Docker Compose đồng nhất Production và Healthcheck - Thiết kế stack Docker Compose tái lập dễ dàng với healthcheck phụ thuộc, mạng cô lập, named volume và giới hạn tài nguyên phản ánh đúng kiến trúc production..
---

# Production-Parity Docker Compose Environments and Healthchecks (Môi trường Docker Compose đồng nhất Production và Healthcheck)

> **Language Rule / Quy tắc ngôn ngữ:** Respond in the user's language (English or Vietnamese) or bilingually when requested.
> **Category / Danh mục:** Cloud, DevOps & Platform | **Repository:** `vbc-official/dvo-docker-compose-local-parity`
> **VI Summary:** Thiết kế stack Docker Compose tái lập dễ dàng với healthcheck phụ thuộc, mạng cô lập, named volume và giới hạn tài nguyên phản ánh đúng kiến trúc production.

## 1. When to Use / Khi nào kích hoạt
- Local development relies on 'works on my machine' host installations that drift from staging and production.
- Services fail on startup because depends_on waits for container start rather than database or broker readiness.
- Developers need a single command to spin up app, database, cache, and migrations consistently.

## 2. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn
- Use condition: service_healthy in depends_on so dependent services wait for real readiness probes.
- Separate persistent state into named volumes and mount source code with delegated/cached options only in dev overrides.
- Keep base compose.yaml production-like and isolate developer hot-reload ergonomics in compose.override.yaml.

## 3. Required Inputs / Dữ liệu đầu vào
| Input Field | Requirement & Format |
| :--- | :--- |
| **Service Inventory** | List of application containers, databases, caches, queues, and reverse proxies. |
| **Startup & Readiness Probes** | Healthcheck commands, ports, intervals, and startup grace periods per service. |
| **Environment Configuration** | Non-secret defaults in .env.example and local secret injection strategy. |
| **Persistence Requirements** | Directories requiring named volumes, seed scripts, or migration init containers. |

## 4. Step-by-Step Workflow / Quy trình thực hiện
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

## 5. Rules, Formulas & Guardrails / Quy tắc kiểm soát
- Startup timeout budget: start_period + (interval * retries) must exceed worst-case DB initialization + migration time.
- Log rotation baseline: max-size: '10m' and max-file: '3' per container.
- Never commit .env with real credentials; commit .env.example and enforce .gitignore.

## 6. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu
### Common Pitfalls to Avoid
- [!] Using depends_on without condition: service_healthy, causing race conditions on database connections.
- [!] Binding host ports for internal databases by default, causing port conflicts across projects.
- [!] Mounting host node_modules or virtualenvs over container-compiled native binaries.

### Verification Checklist
- [ ] Production-parity compose.yaml with healthchecks and isolated networks
- [ ] Optional compose.override.yaml or profiles for local hot-reload
- [ ] Documented .env.example with safe local defaults
- [ ] Verified cold-start test with docker compose down -v && docker compose up -d
