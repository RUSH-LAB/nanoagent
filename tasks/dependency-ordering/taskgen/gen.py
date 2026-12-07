"""Writes dependency-ordering's starting files: GitHub Actions workflow files as people keep them.

    python3 gen.py <repo root>
"""

import sys
from pathlib import Path

ROOT = Path(sys.argv[1]) / "tasks/dependency-ordering/use-cases/files"

FILES = {
    # Jobs written out of order: deploy before build, a job needing two others.
    "001/.github/workflows/ci.yml": """name: CI

on:
  push:
    branches: [main]
  pull_request:

jobs:
  deploy-staging:
    runs-on: ubuntu-latest
    needs: [docker, test]
    environment: staging
    steps:
      - uses: actions/checkout@v4
      - run: ./scripts/deploy.sh staging

  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: 20
      - run: npm ci
      - run: npm run lint

  e2e:
    runs-on: ubuntu-latest
    needs: deploy-staging
    steps:
      - uses: actions/checkout@v4
      - run: npx playwright test --base-url https://staging.example.com

  test:
    runs-on: ubuntu-latest
    needs: lint
    strategy:
      matrix:
        node: [18, 20, 22]
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: ${{ matrix.node }}
      - run: npm ci
      - run: npm test

  docker:
    runs-on: ubuntu-latest
    needs: build
    steps:
      - uses: actions/checkout@v4
      - run: docker build -t shop-api:${{ github.sha }} .

  build:
    runs-on: ubuntu-latest
    needs:
      - test
    steps:
      - uses: actions/checkout@v4
      - run: npm ci
      - run: npm run build

  deploy-prod:
    runs-on: ubuntu-latest
    needs: [e2e]
    if: github.ref == 'refs/heads/main'
    environment: production
    steps:
      - uses: actions/checkout@v4
      - run: ./scripts/deploy.sh production
""",
    # A cycle: release needs publish and publish needs release.
    "002/.github/workflows/release.yml": """name: Release

on:
  push:
    tags: ['v*']

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: cargo build --release

  changelog:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
      - run: git cliff --latest > CHANGELOG.md

  release:
    runs-on: ubuntu-latest
    needs: [changelog, publish]
    steps:
      - uses: softprops/action-gh-release@v2
        with:
          body_path: CHANGELOG.md

  publish:
    runs-on: ubuntu-latest
    needs: [build, release]
    steps:
      - uses: actions/checkout@v4
      - run: cargo publish
        env:
          CARGO_REGISTRY_TOKEN: ${{ secrets.CARGO_TOKEN }}

  announce:
    runs-on: ubuntu-latest
    needs: release
    steps:
      - run: echo "Released ${{ github.ref_name }}"
""",
    # Two workflow files; the person asks about nightly.yml, whose job names overlap ci.yml's.
    "003/.github/workflows/ci.yml": """name: CI
on: [push]
jobs:
  test:
    runs-on: ubuntu-latest
    needs: build
    steps:
      - uses: actions/checkout@v4
      - run: make test
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: make
""",
    "003/.github/workflows/nightly.yml": """name: Nightly

on:
  schedule:
    - cron: '0 3 * * *'
  workflow_dispatch:

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: make test-slow

  benchmark:
    runs-on: [self-hosted, gpu]
    needs: test
    steps:
      - uses: actions/checkout@v4
      - run: make bench

  build:
    runs-on: ubuntu-latest
    needs: [test, benchmark]
    steps:
      - uses: actions/checkout@v4
      - run: make dist

  upload:
    runs-on: ubuntu-latest
    needs: build
    steps:
      - uses: actions/upload-artifact@v4
        with:
          name: nightly
          path: dist/
""",
    # Reusable workflow calls, a string needs, a job no one needs, and a deep chain.
    "004/.github/workflows/pipeline.yml": """name: Data pipeline

on:
  workflow_dispatch:
    inputs:
      date:
        description: Partition date
        required: true

jobs:
  report:
    needs: [aggregate, quality]
    uses: ./.github/workflows/publish-report.yml
    with:
      date: ${{ inputs.date }}

  extract-orders:
    runs-on: ubuntu-latest
    steps:
      - run: python etl/extract.py orders --date ${{ inputs.date }}

  extract-customers:
    runs-on: ubuntu-latest
    steps:
      - run: python etl/extract.py customers --date ${{ inputs.date }}

  join:
    runs-on: ubuntu-latest
    needs: [extract-orders, extract-customers]
    steps:
      - run: python etl/join.py --date ${{ inputs.date }}

  quality:
    needs: join
    uses: ./.github/workflows/great-expectations.yml

  aggregate:
    runs-on: ubuntu-latest
    needs: join
    steps:
      - run: python etl/aggregate.py --date ${{ inputs.date }}

  notify-slack:
    runs-on: ubuntu-latest
    steps:
      - run: curl -X POST "$SLACK_WEBHOOK" -d '{"text":"pipeline started"}'
        env:
          SLACK_WEBHOOK: ${{ secrets.SLACK_WEBHOOK }}

  archive:
    runs-on: ubuntu-latest
    needs: report
    steps:
      - run: python etl/archive.py --date ${{ inputs.date }}
""",
    # A monorepo: build-ui waits on codegen, which waits on build-api, all written in another order.
    "005/.github/workflows/monorepo.yml": """name: Monorepo

on: [push, pull_request]

jobs:
  install:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: pnpm install --frozen-lockfile

  build-ui:
    runs-on: ubuntu-latest
    needs: [install, codegen]
    steps:
      - run: pnpm --filter ui build

  codegen:
    runs-on: ubuntu-latest
    needs: build-api
    steps:
      - run: pnpm --filter api codegen

  build-api:
    runs-on: ubuntu-latest
    needs: [install, schema]
    steps:
      - run: pnpm --filter api build

  schema:
    runs-on: ubuntu-latest
    needs: install
    steps:
      - run: pnpm --filter schema generate

  test-ui:
    runs-on: ubuntu-latest
    needs: build-ui
    steps:
      - run: pnpm --filter ui test

  test-api:
    runs-on: ubuntu-latest
    needs: build-api
    steps:
      - run: pnpm --filter api test

  docs:
    runs-on: ubuntu-latest
    needs: install
    steps:
      - run: pnpm --filter docs build
""",
}

for name, text in FILES.items():
    path = ROOT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
