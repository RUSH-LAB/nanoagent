# apps/kubernetes: a Kubernetes cluster (spec)

**Connector.** github.com/Flux159/mcp-server-kubernetes 4.2.5, commit e0331ca, MIT (licence kept beside the app), the one Toolathlon uses.

**Tools, 8 of 23.** kubectl_get, kubectl_describe, kubectl_logs, kubectl_apply, kubectl_delete, kubectl_scale, kubectl_patch,
kubectl_rollout. Left out: helm, exec_in_pod, port_forward, node_management, kubectl_generic, kubectl_create and the server's upkeep.

**Kinds.** Pod, Service, Deployment, ReplicaSet, StatefulSet, Job, CronJob, ConfigMap, Secret, Event, Ingress, PersistentVolumeClaim,
ServiceAccount, StorageClass, Namespace, Node. Refused by name: DaemonSets, init containers, required affinity,
YAML tags, Jobs of several pods. A JSON patch may add, replace and remove. YAML is read by PyYAML's safe loader.

**Rules and where they come from**

| Rule | Source (kubernetes.io/docs/concepts) |
|---|---|
| A rollout starts only when the pod template changes; 25% surge (up) and 25% unavailable (down) bound it, so a bad one stops | workloads/controllers/deployment |
| StatefulSet pods come in order, are updated from the last, and a broken one is deleted by hand; claims stay | workloads/controllers/statefulset |
| A Job fails after backoffLimit (6) retries; its template cannot be changed | workloads/controllers/job |
| A container that ends is started again after 10 s, doubling to 300 s: CrashLoopBackOff | workloads/pods/pod-lifecycle |
| A claim only grows, and only where its class has allowVolumeExpansion | storage/persistent-volumes |
| kubectl apply --force deletes and makes anew what cannot be changed; undo restores the change cause | kubectl (from memory) |
| A ConfigMap read as environment needs a pod restart | configuration/configmap |
| Scheduling by the sum of requests; over the memory limit is OOMKilled | configuration/manage-resources-containers |
| Lists are summaries, Secrets are masked, an apply never crosses namespaces, scale tells a failure in an ordinary answer | connector code |

**Our choices, where nothing settles it.** Time stands still, and a call returns when the cluster has come to rest: new pods run or fail
at once, a rollout is complete or stands where its limits stop it. What a container does follows from its image in the data, never from its
command. A ready pod stays as it is; one that is not ready is tried again after every change.

**What a case supplies** (full form in the docstring; pods, ReplicaSets, status and events are made from the workloads)

```json
{"context": "prod",
 "objects": [
  {"apiVersion": "v1", "kind": "Node", "metadata": {"name": "node-1", "creationTimestamp": "2025-11-01T08:00:00Z"}, "status": {"allocatable": {"cpu": "4", "memory": "8Gi"}}},
  {"apiVersion": "v1", "kind": "Namespace", "metadata": {"name": "shop", "creationTimestamp": "2025-11-01T08:00:00Z"}},
  {"apiVersion": "v1", "kind": "ConfigMap", "metadata": {"name": "api-config", "namespace": "shop", "creationTimestamp": "2025-11-01T08:00:00Z"}, "data": {"DATABASE_HOST": "db.old"}},
  {"apiVersion": "apps/v1", "kind": "Deployment", "metadata": {"name": "api", "namespace": "shop", "creationTimestamp": "2025-12-01T09:00:00Z"},
   "spec": {"replicas": 2, "selector": {"matchLabels": {"app": "api"}},
            "template": {"metadata": {"labels": {"app": "api"}},
                         "spec": {"containers": [{"name": "api", "image": "shop/api:1.4", "envFrom": [{"configMapRef": {"name": "api-config"}}]}]}}}}],
 "images": {"shop/api:1.4": {"log": ["api 1.4 starting"], "needs": [{"env": "DATABASE_HOST", "matches": "db.shop", "log": "fatal: cannot reach the database"}]}}}
```

Here the api crashes until DATABASE_HOST is db.shop. A verifier reads `objects`: specs, and each pod's and workload's `status`.
