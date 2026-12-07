"""Write dependency-order-analyzer's five use cases (gen.py writes the files and verifiers). Run: python cases.py <repo>"""

import json
import sys
from pathlib import Path

TASK = Path(sys.argv[1]) / "tasks/dependency-order-analyzer"
CASES = {
    "001": ("docker-compose.yml", "We're moving our dev stack off Compose and I need to bring the services up by hand in the right order. Here's the docker-compose.yml. What order should I start them in?"),
    "002": ("compose.yaml", "I'm writing a startup script for this compose.yaml since we can't run Compose on the new box. In what order do the services need to come up?"),
    "003": ("docker-compose.yml", "docker compose up keeps failing with something about a dependency cycle. Can you look at docker-compose.yml and tell me where the loop is?"),
    "004": ("docker-compose.prod.yml", "For the prod migration I'm deploying each service of docker-compose.prod.yml separately. Give me the order to deploy them in so nothing comes up before what it depends on."),
    "005": ("compose.yml", "Can you check compose.yml for me? I want the start order of the services, but I have a feeling one of my recent depends_on changes broke something."),
}
for case, (name, prompt) in CASES.items():
    spec = {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "files": {name: f"use-cases/files/{case}/{name}"}}
    (TASK / f"use-cases/{case}.json").write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")
