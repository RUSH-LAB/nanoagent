"""Write dependency-order-analyzer's Compose files and verifiers; check that every plausible mistake gives a wrong answer.

Run: <repo>/.venv/bin/python gen.py <repo>   (needs pyyaml: run with the task env's python or uv run --with pyyaml)
"""

import json
import sys
import tempfile
from pathlib import Path

REPO = Path(sys.argv[1])
TASK = REPO / "tasks/dependency-order-analyzer"
sys.path.insert(0, str(TASK / "verifiers"))
import compose  # noqa: E402

FILES = {
    "001": ("docker-compose.yml", """\
services:
  nginx:
    image: nginx:1.27
    ports:
      - "80:80"
    depends_on:
      - web
  web:
    build: ./web
    depends_on:
      - api
  api:
    build: ./api
    environment:
      DATABASE_URL: postgres://app:app@db:5432/app
      REDIS_URL: redis://redis:6379/0
    depends_on:
      - db
      - redis
  worker:
    build: ./api
    command: celery -A app worker
    depends_on:
      - redis
      - db
  db:
    image: postgres:16
    volumes:
      - pgdata:/var/lib/postgresql/data
  redis:
    image: redis:7
  mailhog:
    image: mailhog/mailhog
    ports:
      - "8025:8025"

volumes:
  pgdata:
"""),
    "002": ("compose.yaml", """\
services:
  traefik:
    image: traefik:v3.1
    ports:
      - "443:443"
  frontend:
    build: ./frontend
    depends_on:
      - backend
  backend:
    build: ./backend
    depends_on:
      postgres:
        condition: service_healthy
      migrations:
        condition: service_completed_successfully
      keycloak:
        condition: service_started
      minio:
        condition: service_started
        required: false
  migrations:
    build: ./backend
    command: alembic upgrade head
    depends_on:
      postgres:
        condition: service_healthy
  keycloak:
    image: quay.io/keycloak/keycloak:25.0
    depends_on:
      postgres:
        condition: service_healthy
  postgres:
    image: postgres:16
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U app"]
      interval: 5s
  minio:
    image: minio/minio
    command: server /data
"""),
    "003": ("docker-compose.yml", """\
services:
  web:
    build: ./web
    depends_on:
      - api
  api:
    build: ./api
    depends_on:
      - auth
      - db
  auth:
    build: ./auth
    depends_on:
      - sessions
  sessions:
    build: ./sessions
    depends_on:
      - api
  db:
    image: mariadb:11
  adminer:
    image: adminer
    depends_on:
      - db
"""),
    "004": ("docker-compose.prod.yml", """\
services:
  proxy:
    image: caddy:2
    depends_on:
      - app
      - grafana
  app:
    image: registry.example.com/shop/app:4.2.0
    depends_on:
      db:
        condition: service_healthy
      cache:
        condition: service_started
      search:
        condition: service_healthy
        required: false
  scheduler:
    image: registry.example.com/shop/app:4.2.0
    command: ./manage.py scheduler
    depends_on:
      - db
      - cache
  db:
    image: postgres:16
    healthcheck:
      test: ["CMD", "pg_isready"]
  cache:
    image: valkey/valkey:8
  search:
    image: opensearchproject/opensearch:2.15.0
  prometheus:
    image: prom/prometheus
    depends_on:
      - app
      - node-exporter
  node-exporter:
    image: prom/node-exporter
  grafana:
    image: grafana/grafana
    depends_on:
      prometheus:
        condition: service_started
  backup:
    image: registry.example.com/ops/pg-backup:1.3
    depends_on:
      db:
        condition: service_healthy
"""),
    "005": ("compose.yml", """\
services:
  gateway:
    build: ./gateway
    depends_on:
      - billing
      - catalog
  billing:
    build: ./billing
    depends_on:
      ledger:
        condition: service_healthy
  ledger:
    build: ./ledger
    depends_on:
      - postgres
      - notifier
  notifier:
    build: ./notifier
    depends_on:
      billing:
        condition: service_started
  catalog:
    build: ./catalog
    depends_on:
      - postgres
  postgres:
    image: postgres:16
"""),
}


def answer(needs, mistake=None):
    if mistake == "list-form-only":
        needs = {s: (others if isinstance(others, list) else []) for s, others in needs.items()}
    if mistake == "skip-optional":
        needs = {s: [o for o in others if not (isinstance(others, dict) and (others[o] or {}).get("required") is False)] for s, others in needs.items()}
    needs = {s: list(o) for s, o in needs.items()}
    if mistake == "reversed":
        flipped = {s: [] for s in needs}
        for s, others in needs.items():
            for o in others:
                flipped[o].append(s)
        needs = flipped
    order, done = [], set()
    while len(order) < len(needs):
        ready = [s for s in needs if s not in done and all(o in done for o in needs[s])]
        if not ready:
            return None
        pick = ready[0] if mistake == "file-order" else min(ready)
        order.append(pick)
        done.add(pick)
    return f"Start order: {', '.join(order)}"


def raw(case):
    import yaml

    return {s: (spec.get("depends_on") or []) for s, spec in yaml.safe_load(FILES[case][1])["services"].items()}


def judged(case, line):
    name = FILES[case][0]
    with tempfile.TemporaryDirectory() as folder:
        entries = [{"t": 0, "type": "assistant_message", "content": f"<answer>\n{line}\n</answer>"}]
        (Path(folder) / "transcript.json").write_text(json.dumps({"entries": entries}), encoding="utf-8")
        return compose.check_answer(folder, case, name, compose.expected(case, name))["correct"]


MISTAKES = ["reversed", "file-order", "list-form-only", "skip-optional"]
for case, (name, text) in FILES.items():
    folder = TASK / "use-cases/files" / case
    folder.mkdir(parents=True, exist_ok=True)
    (folder / name).write_text(text, encoding="utf-8")
    want = compose.expected(case, name)
    mine = answer(raw(case))
    assert mine is None and want[0].startswith("Cycle: ") or [mine] == want, (case, mine, want)
    print(case, want[0])
    (TASK / f"verifiers/verifier_{case}.py").write_text(
        f'''"""Use case {case} of dependency-order-analyzer: the start order of {name}'s services, or a cycle in it."""

from compose import check_answer, expected

NAME = {name!r}
EXPECTED = expected("{case}", NAME)


def check(run):
    return check_answer(run, "{case}", NAME, EXPECTED)
''',
        encoding="utf-8",
    )
for mistake in MISTAKES:
    hits = [case for case in FILES if (line := answer(raw(case), mistake)) is not None and not judged(case, line)]
    assert hits, mistake
    print(f"{mistake:16} caught by {', '.join(hits)}")
