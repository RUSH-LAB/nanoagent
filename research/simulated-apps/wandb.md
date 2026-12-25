# apps/wandb: Weights & Biases

**Connector.** The maker's own: https://github.com/wandb/wandb-mcp-server, 0.4.6, commit e841b7e23f7553da26126095418fa35b6a0ac628, MIT. Names, descriptions, arguments and forms of answer are copied as it runs locally.

**Tools (7).** list_entities_tool, query_wandb_entity_projects, probe_project_tool, query_wandb_tool (project, run, runs, sweep, sweeps, reports), get_run_history_tool, compare_runs_tool, create_wandb_report_tool (the only write).
Left out: Weave traces and evaluations, agents, artifacts, registries, automations, integrations, documentation search, plots, diagnoses, logging an analysis.
Refused by name: GraphQL, $regex and other operators than $and $or $eq $ne $gt $gte $lt $lte $in $nin $exists $contains, system metrics, artifacts, report panels and plots_html.

**Rules** (the server's source; docs.wandb.ai: public API Api.runs, Log summary metrics, Run states, Visibility scopes; read 2026-12-25)
- filters as MongoDB's; newest runs first by default; at most 1,000 items, 25 with whole details, 100 keys, 5,000 history rows
- a summary holds the last value logged of each metric unless the run set another: the best step of a run is found in its history, not in its summary
- several metrics come as one table, a row for each step with any of them
- others' projects are seen when open or public; reports in them only when open

**A case supplies** `user`, `projects`, maybe `teams`. A run's `history` is CSV text, best a file. Its summary is worked out from it, `summary` adds or replaces.

    {"user": {"username": "ana"}, "teams": ["rice-nlp"],
     "projects": [{"entity": "mluo", "name": "deepscaler-1.5b", "visibility": "public", "created_at": "2026-01-02T00:00:00Z",
       "runs": [{"id": "k3v9x2ab", "display_name": "grpo-8k", "state": "finished", "username": "mluo", "created_at": "2026-01-05T08:00:00Z",
                 "heartbeat_at": "2026-01-06T02:00:00Z", "tags": ["grpo"], "config": {"lr": 1e-06}, "summary": {"best/val_score": 0.71},
                 "history": {"file": "001/grpo-8k.csv"}}],
       "sweeps": [], "reports": []}]}

    001/grpo-8k.csv:  _step,val/score,train/loss
                      0,0.41,1.93
                      1,,1.90

**Our choices:** a key no run has, a text where numbers are, or an unknown state in a filter is refused, not answered with nothing; runs without a value come last in either order; $contains ignores case; histories are thinned to `samples` rows, keeping the lowest and highest values of each stretch, and 120,000 characters; compare_runs compares every field. The docstring has all.
