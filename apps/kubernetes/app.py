"""A Kubernetes cluster as plain data, behind the tools of the most used open connector: no cluster, no kubectl, no container.

The tools and their schemas (connector.json) are those of https://github.com/Flux159/mcp-server-kubernetes 4.2.5 at commit e0331ca (MIT, see LICENSE), read from
src/tools/: 8 of its 23. Left out are helm, exec_in_pod, port_forward, node_management, kubectl_generic, kubectl_create (kubectl_apply makes the same) and the
server's upkeep. As the connector has it: a list is a summary, in which a workload without a ready pod reads "Active"; the values of Secrets are shown as ***;
an apply always passes -n, so a manifest for another namespace than the call's is refused; kubectl_scale tells a failure in an ordinary answer; kubectl_rollout takes
``revision`` to undo and ``toRevision`` for the history, and passes over the other. The agent's files are not on the server: manifests and patches come as text.

What Kubernetes itself says, read on 2026-12-25 at kubernetes.io/docs/concepts/...:

  * workloads/controllers/deployment: a rollout starts "if and only if the Deployment's Pod template" changes; maxUnavailable (25%, rounded down) and maxSurge (25%,
    rounded up) bound it, so a bad one stops by itself and old pods go on; the selector is immutable;
  * workloads/controllers/statefulset: pods are made in order, each once those before are ready, and updated from the last; after a bad update the broken pod must be
    deleted by hand; the claims of its volumes stay when it is scaled down or deleted;
  * workloads/controllers/job: a Job fails after backoffLimit (6) retries; its template is immutable;
  * workloads/pods/pod-lifecycle: a container that ends is started again after 10 s, 20 s, 40 s ... at most 300 s: CrashLoopBackOff;
  * configuration/configmap: "ConfigMaps consumed as environment variables are not updated automatically and require a pod restart";
  * configuration/manage-resources-containers: a node takes a pod by the sum of requests; one over its memory limit is OOMKilled.

Time stands still at the start of the run's date, in UTC. Our choice is that a call returns when the cluster has come to rest, so what a change leads to is there at once:

  * new pods run, or fail, as they would after some minutes: a pod just made may be in CrashLoopBackOff at age 0s. A rollout is complete, or stands where its limits
    stop it. What waits for something (a ConfigMap, room on a node, an image) starts as soon as it is there;
  * a ready pod stays as it is until it is replaced, whatever changes around it; one that is not ready is tried again after every change;
  * what a container does follows from its image, by the data's ``images``: one not listed cannot be pulled; one with ``needs`` ends with code 1 and that line in its
    log when a variable is not there or not like ``matches`` ("db.*", as in fnmatch); one with ``memory`` is OOMKilled under a lower limit; one with ``exits`` ends
    with that code; any other runs, whatever its command. An HTTP or TCP probe fails on a port not in ``ports`` or a path not in ``paths``, if there; others pass;
  * a pod goes to the ready node with the most CPU free that its requests, nodeSelector and the taints allow. A claim is bound at once when its storage class is
    there. A CronJob starts nothing; a Job is run to its end. Service accounts are kept and not looked for;
  * what a deleted owner had goes with it; a node takes its pods along, and a namespace all it holds. A claim in use goes with its last pod;
  * a manifest or patch is applied whole or not at all; status and what else the server fills in are passed over; an unknown field is refused, since it would do
    nothing: among them initContainers, startupProbe and a required affinity (a preferred one is kept). Only Deployments have a history, of every revision;
  * there are no DaemonSets, no JSON patch, no pausing of a rollout, and no kinds but KINDS; a Service's endpoints are told by kubectl_describe, and the output custom is wide;
  * YAML is read as people write it for Kubernetes; anchors, tags, "? " keys and plain or quoted texts over several lines are refused by name;
  * kubectl_describe writes every kind as kubectl writes a custom resource, all its fields, then its events of the last hour.

The data file is {context, objects, images, logs}. ``context`` is the kubeconfig's. ``objects`` are Kubernetes' own, as JSON, each with metadata.creationTimestamp
("2026-02-01T09:00:00Z"); at least one Node, with status.allocatable {cpu, memory}, and every namespace. Pods, ReplicaSets and status are made at the start from the
workloads, so a case leaves them out; an earlier revision of a Deployment is a ReplicaSet with ownerReferences [{"kind": "Deployment", "name"}], its template and
replicas (0, or those a rollout has left). ``images`` is {"nginx:1.27": {log?: [line], needs?: [{env, matches?, log}], memory?, exits?, ports?: [8080], paths?:
["/healthz"]}}. ``logs`` is {"namespace/pod/container": [{at, text}]}, where the image's ``log`` does not do; the names of the pods made at the start never vary.
What calls leave in it: ``objects``, with the pods and every status as they are then, and ``logs`` without those of pods that are gone.
"""

import base64
import copy
import fnmatch
import functools
import hashlib
import json
import math
import re
import uuid
from datetime import UTC, datetime, timedelta

from apps import App, ToolError

# Each kind: its API version, its names in kubectl, and whether it lies in a namespace.
KINDS = {kind: (version, names.split(","), scope == "ns") for kind, version, names, scope in (one.split() for one in """
Pod v1 pods,pod,po ns; Service v1 services,service,svc ns; Deployment apps/v1 deployments,deployment,deploy ns; ReplicaSet apps/v1 replicasets,replicaset,rs ns;
StatefulSet apps/v1 statefulsets,statefulset,sts ns; Job batch/v1 jobs,job ns; CronJob batch/v1 cronjobs,cronjob,cj ns; ConfigMap v1 configmaps,configmap,cm ns;
Secret v1 secrets,secret ns; Event v1 events,event,ev ns; Ingress networking.k8s.io/v1 ingresses,ingress,ing ns;
PersistentVolumeClaim v1 persistentvolumeclaims,persistentvolumeclaim,pvc ns; ServiceAccount v1 serviceaccounts,serviceaccount,sa ns;
StorageClass storage.k8s.io/v1 storageclasses,storageclass,sc all; Namespace v1 namespaces,namespace,ns all; Node v1 nodes,node,no all
""".split(";"))}

# The fields of each shape and their types: s text, i whole number, b yes or no, p a port's number or name, m texts by name, q quantities by
# name, a|b one of these, [X] a list of X, X another shape; nothing after the name: kept, and not looked into. ! is for what must be there.
SHAPES = {name.strip(): {part.split(":")[0].rstrip("!"): (part.rstrip("!").partition(":")[2], part[-1] == "!") for part in fields.split()} for name, fields in (one.split("=") for one in """
Meta = name:s! namespace:s labels:m annotations:m creationTimestamp:s deletionTimestamp:s uid:s ownerReferences:[Owner] resourceVersion generation managedFields;
Owner = kind:s! name:s! apiVersion:s uid:s controller:b; Selector = matchLabels:m!; Template = metadata:TemplateMeta spec:PodSpec!;
TemplateMeta = labels:m annotations:m name:s namespace:s creationTimestamp; Deployment = spec:DeploymentSpec!;
DeploymentSpec = replicas:i selector:Selector! template:Template! strategy:Strategy minReadySeconds:i revisionHistoryLimit:i progressDeadlineSeconds:i;
Strategy = type:RollingUpdate|Recreate rollingUpdate:Rolling; Rolling = maxUnavailable:p maxSurge:p; ReplicaSet = spec:ReplicaSetSpec!;
ReplicaSetSpec = replicas:i selector:Selector! template:Template! minReadySeconds:i; StatefulSet = spec:StatefulSetSpec!;
StatefulSetSpec = replicas:i selector:Selector! template:Template! serviceName:s podManagementPolicy:OrderedReady updateStrategy:SetUpdate revisionHistoryLimit:i minReadySeconds:i
    volumeClaimTemplates:[ClaimTemplate]; SetUpdate = type:RollingUpdate|OnDelete rollingUpdate:Partition; Partition = partition:i;
ClaimTemplate = metadata:Meta! spec:ClaimSpec! apiVersion:s kind:s status; Job = spec:JobSpec!; JobSpec = template:Template! backoffLimit:i activeDeadlineSeconds:i ttlSecondsAfterFinished:i;
CronJob = spec:CronJobSpec!; CronJobSpec = schedule:s! jobTemplate:JobTemplate! concurrencyPolicy:Allow|Forbid|Replace suspend:b successfulJobsHistoryLimit:i failedJobsHistoryLimit:i timeZone:s;
JobTemplate = metadata:TemplateMeta spec:JobSpec!; Pod = spec:PodSpec!;
PodSpec = containers:[Container]! volumes:[Volume] restartPolicy:Always|OnFailure|Never nodeSelector:m nodeName:s tolerations:[Toleration] affinity serviceAccountName:s serviceAccount:s
    automountServiceAccountToken:b securityContext hostNetwork:b hostPID:b hostIPC:b dnsPolicy:s terminationGracePeriodSeconds:i imagePullSecrets:[Ref] priorityClassName:s;
Container = name:s! image:s! command:[s] args:[s] workingDir:s ports:[Port] env:[Env] envFrom:[EnvFrom] resources:Resources volumeMounts:[Mount] livenessProbe:Probe readinessProbe:Probe lifecycle
    imagePullPolicy:Always|IfNotPresent|Never securityContext; Port = containerPort:i! name:s protocol:TCP|UDP|SCTP hostPort:i hostIP:s; Env = name:s! value:s valueFrom:Source;
Source = configMapKeyRef:KeyRef secretKeyRef:KeyRef fieldRef resourceFieldRef; KeyRef = name:s! key:s! optional:b; EnvFrom = configMapRef:Ref secretRef:Ref prefix:s; Ref = name:s! optional:b;
Resources = limits:q requests:q; Mount = name:s! mountPath:s! subPath:s readOnly:b;
Volume = name:s! configMap:MapVolume secret:SecretVolume persistentVolumeClaim:ClaimVolume emptyDir hostPath projected downwardAPI; MapVolume = name:s! items defaultMode:i optional:b;
SecretVolume = secretName:s! items defaultMode:i optional:b; ClaimVolume = claimName:s! readOnly:b;
Probe = httpGet:Http tcpSocket:Tcp exec grpc initialDelaySeconds:i periodSeconds:i timeoutSeconds:i successThreshold:i failureThreshold:i; Http = port:p! path:s scheme:HTTP|HTTPS httpHeaders;
Tcp = port:p!; Toleration = key:s operator:Equal|Exists value:s effect:NoSchedule|PreferNoSchedule|NoExecute tolerationSeconds:i; Service = spec:ServiceSpec!;
ServiceSpec = type:ClusterIP|NodePort|LoadBalancer|ExternalName selector:m ports:[ServicePort] clusterIP:s externalName:s externalTrafficPolicy:s sessionAffinity:s;
ServicePort = port:i! name:s targetPort:p nodePort:i protocol:TCP|UDP|SCTP; ConfigMap = data:m binaryData:m; Secret = data:m stringData:m type:s;
Event = involvedObject:About! reason:s! message:s! type:Normal|Warning! firstTimestamp:s! lastTimestamp:s! count:i source; About = kind:s! name:s! namespace:s apiVersion:s uid:s; Ingress = spec!;
PersistentVolumeClaim = spec:ClaimSpec!; ClaimSpec = accessModes:[s]! resources:Resources! storageClassName:s volumeName:s volumeMode:s;
ServiceAccount = secrets imagePullSecrets automountServiceAccountToken:b; StorageClass = provisioner:s! parameters reclaimPolicy:s volumeBindingMode:s allowVolumeExpansion:b; Namespace = spec;
Node = spec:NodeSpec; NodeSpec = unschedulable:b taints:[Taint]; Taint = key:s! value:s effect:NoSchedule|PreferNoSchedule|NoExecute!;
Image = log:[s] needs:[Need] memory:s exits:i ports:[i] paths:[s]; Need = env:s! matches:s log:s!; Line = at:s! text:s!;
Condition = type:s! status:s! reason:s message:s lastTransitionTime:s lastHeartbeatTime:s; Cause = reason:s message:s exitCode:i startedAt:s finishedAt:s;
PodStatus = phase:Pending|Running|Succeeded|Failed podIP:s conditions:[Condition] containerStatuses:[Part]; Part = name:s! image:s! ready:b! restartCount:i! state:State! lastState:State;
State = waiting:Cause running:Cause terminated:Cause; NodeStatus = allocatable:q conditions:[Condition] capacity:q addresses nodeInfo images;
JobStatus = startTime:s active:i succeeded:i failed:i conditions:[Condition]
""".split(";"))}
SHAPES |= {kind: {"apiVersion": ("s", True), "kind": ("s", True), "metadata": ("Meta", True), "status": (f"{kind}Status" if kind in ("Pod", "Job", "Node") else "", False)} | SHAPES[kind] for kind in KINDS}
SIMPLE = {"s": (str, "a text"), "i": (int, "a whole number"), "b": (bool, "true or false"), "p": ((int, str), "a number or a text"), "m": (dict, "a map"), "q": (dict, "a map")}
UNITS = {"": 1, "m": 0.001, "k": 10**3, "M": 10**6, "G": 10**9, "T": 10**12, "Ki": 2**10, "Mi": 2**20, "Gi": 2**30, "Ti": 2**40}
# The lists a strategic merge patch merges, and by which of their items' keys; it replaces every other.
MERGED = {"containers": "name", "env": "name", "volumes": "name", "volumeMounts": "mountPath", "imagePullSecrets": "name", "ports": "containerPort"}
# What cannot be changed once an object is there.
FIXED = {"Deployment": ["selector"], "ReplicaSet": ["selector"], "StatefulSet": ["selector", "serviceName", "volumeClaimTemplates"], "Job": ["template"], "Service": ["clusterIP"],
         "PersistentVolumeClaim": ["accessModes", "storageClassName", "volumeName", "volumeMode"], "Secret": ["type"], "StorageClass": ["provisioner"]}
SERVERS = ("uid", "creationTimestamp", "deletionTimestamp", "resourceVersion", "generation", "managedFields", "ownerReferences")
APPLIED, RESTARTED = "kubectl.kubernetes.io/last-applied-configuration", "kubectl.kubernetes.io/restartedAt"
REVISION, CAUSE, HASH, SET_HASH = "deployment.kubernetes.io/revision", "kubernetes.io/change-cause", "pod-template-hash", "controller-revision-hash"
SHORT_NAME, NAME = r"[a-z0-9]([-a-z0-9]{0,61}[a-z0-9])?", r"[a-z0-9]([-a-z0-9.]{0,251}[a-z0-9])?"
LABEL = r"(([A-Za-z0-9][-A-Za-z0-9_.]{0,61})?[A-Za-z0-9])?"
MOST, DEEPEST = 200, 40  # the pods of one workload here, and the levels of a manifest


def must(right, why: str, error: type[Exception] = ValueError) -> None:
    """Refuses an object or a data file unless it is right."""
    if not right:
        raise error(why)


need = functools.partial(must, error=ToolError)  # the same for a call


def dig(value, *path, default=None):
    """What lies under these keys and places, or ``default``."""
    for step in path:
        try:
            value = value[step]
        except (KeyError, IndexError, TypeError):
            return default
    return default if value is None else value


def amount(text) -> float:
    """A quantity, 250m or 128Mi, as a number."""
    found = re.fullmatch(r"(\d+(?:\.\d+)?|\.\d+)(m|[KMGT]i|[kMGT]|)", str(text))
    must(found, f"{text!r} is not a quantity such as 250m, 1.5, 128Mi or 2Gi")
    return float(found[1]) * UNITS[found[2]]


def stamp(at: datetime) -> str:
    return at.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def moment(text: str) -> datetime:
    must(re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(\.\d{1,6})?(Z|[+-]\d\d:\d\d)", text), f"{text!r} is not a time such as 2026-02-01T09:00:00Z")
    return datetime.fromisoformat(text)


def digest(value, length: int = 10) -> str:
    """Letters and digits as Kubernetes puts them in names, the same for the same value."""
    number = int(hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest(), 16)
    return "".join("bcdfghjklmnpqrstvwxz2456789"[number // 27**at % 27] for at in range(length))


def image_name(text: str) -> str:
    """An image as the data names it: without docker.io/ and library/, and with :latest when it has no tag."""
    text = re.sub(r"\A(docker\.io/)?(library/)?", "", text)
    return text if re.search(r":[^/]+\Z|@", text) else text + ":latest"


def fits(value, kind: str, path: str = "") -> None:
    """A ValueError unless ``value`` is a ``kind`` of SHAPES."""
    said = json.dumps(value)[:200]
    if not kind or kind[0].isupper() and kind not in SHAPES:
        return must(not kind or value in kind.split("|"), f"{path}: must be {kind.replace('|', ' or ')} here, not {said}")
    types, called = SIMPLE.get(kind, (list, "a list") if kind[0] == "[" else (dict, "a map"))
    must(isinstance(value, types) and (kind == "b" or not isinstance(value, bool)), f"{path}: must be {called}, not {said}{' (put it in quotes)' if kind == 's' and isinstance(value, (int, float)) else ''}")
    must(kind != "i" or 0 <= value < 2**31, f"{path}: must be a whole number of 0 or more, not {said}")
    for at, one in enumerate(value) if types is list else ():
        fits(one, kind[1:-1], f"{path}[{at}]")
    for key, one in value.items() if types is dict else ():
        if kind in "mq":
            fits(one, "s", f"{path}.{key}") if kind == "m" else amount(one)
        else:
            must(key in SHAPES[kind], f"{path}: unknown field {json.dumps(key)}; the simulation has {', '.join(SHAPES[kind])}")
            fits(one, SHAPES[kind][key][0], f"{path}.{key}")
    for key, (_, needed) in SHAPES.get(kind, {}).items():
        must(not needed or value.get(key) not in (None, "", [], {}), f"{path}.{key}: Required value")


class Yaml:
    """A reader for the YAML a person writes for Kubernetes. ``documents`` are what it finds between the lines ---."""

    TEXT = r"""(?<![^\s\[{,:])(?:"(?:[^"\\]|\\.)*"|'(?:[^']|'')*')"""
    TOKEN = re.compile(rf"\s*({TEXT}|[\[\]{{}},]|:(?![^\s\[\]{{}},\"'])|(?:[^\s\[\]{{}},:]|:(?=[^\s\[\]{{}},]))(?:[^\[\]{{}},:]|:(?=[^\s\[\]{{}},]))*)")
    KEY = re.compile(rf"""({TEXT}|(?:[^\s"'\[\]{{}}#,-]|-(?=\S))[^#]*?)\s*:(?=\s|\Z)""")
    ITEM, MARK = re.compile(r"-(\s|\Z)"), re.compile(r"(---|\.\.\.)(\s|\Z)")

    def __init__(self, text: str) -> None:
        self.lines, self.at, self.documents = text.removeprefix("\ufeff").replace("\r\n", "\n").split("\n"), 0, []
        while self.at < len(self.lines):
            if (indent := self.indent()) >= 0:
                self.documents.append(self.block(indent, 0))
                self.need(self.indent() < 0, "did not find expected key: the indentation does not fit the lines above")
            elif self.at < len(self.lines):
                self.need(not self.bare(self.lines[self.at][3:]), "the simulation reads nothing on the line of ---")
                self.at += 1

    def need(self, right, why: str) -> None:
        need(right, f"error parsing manifest: error converting YAML to JSON: yaml: line {self.at + 1}: {why}")

    def bare(self, line: str) -> str:
        """A line without its comment and the blanks around it."""
        return re.match(rf"(?:{self.TEXT}|(?<!\s)#|[^#])*", " " + line)[0].strip()

    def indent(self) -> int:
        """The indentation of the next line that says something, or -1 at the end of the document."""
        while self.at < len(self.lines) and not self.bare(self.lines[self.at]):
            self.at += 1
        if self.at == len(self.lines) or self.MARK.match(line := self.lines[self.at]):
            return -1
        self.need("\t" not in line[:len(line) - len(line.lstrip())], "found character that cannot start any token: a tab in the indentation")
        return len(line) - len(line.lstrip(" "))

    def block(self, indent: int, depth: int):
        """The map, list or single value whose lines begin at ``indent``."""
        line, items, found = self.lines[self.at][indent:], [], {}
        self.need(depth <= DEEPEST, f"the simulation reads {DEEPEST} levels, not more")
        if not (listed := self.ITEM.match(line)) and not self.KEY.match(line):
            return self.value(line, indent - 1, depth)
        while self.indent() == indent and (self.ITEM.match(line := self.lines[self.at][indent:]) or not listed):
            if listed:
                rest, text = line[1:], self.bare(line[1:])
                if inside := self.KEY.match(text) or self.ITEM.match(text):
                    # What follows the dash is a map or a list of its own, that begins there.
                    inner = indent + len(line) - len(rest.lstrip(" "))
                    self.lines[self.at] = " " * inner + rest.lstrip(" ")
            else:
                key, inside = self.KEY.match(line), None
                self.need(key and not self.ITEM.match(line), "could not find expected ':'")
                name, rest = self.word(key[1], True), line[key.end():]
                self.need(name not in found and name != "<<", f"key {json.dumps(name)} already set in map, or a merge key, which the simulation does not read")
            if not inside and self.bare(rest):
                one = self.value(rest, indent, depth)
            else:
                self.at += not inside
                deeper = self.indent()
                one = self.block(deeper, depth + 1) if deeper > indent or deeper == indent and not listed and self.ITEM.match(self.lines[self.at][indent:]) else None
            items.append(one) if listed else found.update({name: one})
        return items if listed else found

    def word(self, text: str, key: bool = False):
        """A quoted or plain text as Kubernetes reads it, by YAML 1.1: yes is true, 0644 is 420; a key is always a text."""
        if re.fullmatch(self.TEXT, text):
            try:
                return text[1:-1].replace("''", "'") if text[0] == "'" else json.loads(re.sub(r"\\x([0-9a-fA-F]{2})", r"\\u00\1", text).replace("\t", "\\t"))
            except ValueError:
                self.need(False, f"found unknown escape character in {text}")
        self.need(text[:1] not in tuple("&*!|>%@`\"'?]},"), f"the simulation reads no plain text that begins with {text[:1]}: put it in quotes, whole on its line; anchors, tags and texts over several lines are not read")
        if key or text in ("~", "null", "Null", "NULL"):
            return text if key else None
        if re.fullmatch(r"y|n|yes|no|on|off|true|false", text.lower()) and text in (text.lower(), text.upper(), text.capitalize()):
            return text.lower() in ("y", "yes", "on", "true")
        if number := re.fullmatch(r"([-+]?)(?:0o?([0-7]{1,20})|0x([0-9a-fA-F]{1,16})|(0|[1-9][0-9]{0,18}))", text):
            return int(number[1] + (number[2] or number[3] or number[4]), 8 if number[2] else 16 if number[3] else 10)
        return float(text) if re.fullmatch(r"[-+]?(\d+\.\d*|\.\d+|\d+(?=[eE]))([eE][-+]?\d{1,2})?", text) else text

    def value(self, rest: str, indent: int, depth: int):
        """The value that begins with ``rest``, the end of the present line, under a key at ``indent``."""
        text = self.bare(rest)
        if re.fullmatch(r"[|>][-+]?", text):
            return self.long(text, indent)
        if text[0] in "[{":
            while self.at + 1 < len(self.lines) and len(re.findall(r"[\[{]", plain := re.sub(self.TEXT, "", text))) > len(re.findall(r"[\]}]", plain)):
                self.need(not re.search(r"(?<![^\s\[{,:])[\"']", plain), "the simulation reads no quoted text over several lines")
                self.at += 1
                text += " " + self.bare(self.lines[self.at])
            self.tokens = [token.strip() for token in self.TOKEN.findall(text)]
            found = self.flow(depth)
            self.need(not self.tokens and not re.sub(r"\s", "", self.TOKEN.sub("", text)), "did not find expected ',' or closing bracket")
        else:
            self.need(not self.KEY.match(text), "mapping values are not allowed in this context")
            found = self.word(text)
        self.at += 1
        self.need(self.indent() <= indent, "a value stands on the line before: either the indentation is wrong, or a plain text goes on, which needs | or >")
        return found

    def flow(self, depth: int):
        """The value the next tokens of [..] or {..} write."""
        first, items, found = self.tokens.pop(0) if self.tokens else "", [], {}
        self.need(first not in ("", "]", "}", ",", ":") and depth <= DEEPEST, f"did not find expected value before {first or 'the end'}, or more than {DEEPEST} levels")
        if first not in ("[", "{"):
            return self.word(first)
        closes = "]" if first == "[" else "}"
        while self.tokens and self.tokens[0] != closes:
            if first == "{":
                name = self.word(self.tokens.pop(0), True)
                self.need(self.tokens[:1] == [":"] and name not in found, f"did not find expected ':' after {json.dumps(name)}, or it is already set in map")
                self.tokens.pop(0)
            one = None if first == "{" and self.tokens[:1] in ([","], ["}"]) else self.flow(depth + 1)
            items.append(one) if first == "[" else found.update({name: one})
            self.need(self.tokens[:1] in ([","], [closes]), f"did not find expected ',' or '{closes}'")
            self.tokens[:1] = [] if self.tokens[0] == "," else [closes]
        self.need(self.tokens, f"did not find expected '{closes}'")
        self.tokens.pop(0)
        return items if first == "[" else found

    def long(self, text: str, indent: int) -> str:
        """A block text: | keeps its line breaks, > folds them."""
        width, lines, self.at = 0, [], self.at + 1
        while self.at < len(self.lines) and (not (line := self.lines[self.at]).strip(" ") or len(line) - len(line.lstrip(" ")) >= (width or indent + 1)):
            width = width or (len(line) - len(line.lstrip(" ")) if line.strip(" ") else 0)
            lines.append(line[width:] if width else "")
            self.at += 1
        whole = "\n".join(lines)
        body = whole.rstrip("\n")
        if text[0] == ">":
            self.need(not re.search(r"(?m)^[ \t]", body), "the simulation reads no > with lines indented further; use |")
            body = re.sub(r"(?<=[^\n])\n(\n*)", lambda found: found[1] or " ", body)
        return body + ("" if text[1:] == "-" or not body else whole[len(body):] + "\n" if text[1:] == "+" else "\n")


def written(value, pad: str = "") -> str:
    """A value as kubectl writes YAML, its keys in order, and in quotes a text that has line breaks or could be read as something else."""
    if isinstance(value, (dict, list)) and value:
        if isinstance(value, list):
            return "\n".join(f"{pad}- {written(one, pad + '  ').removeprefix(pad + '  ')}" for one in value)
        return "\n".join(f"{pad}{written(key)}:{chr(10) if isinstance(one, (dict, list)) and one else ' '}{written(one, pad + ('' if isinstance(one, list) else '  '))}" for key, one in sorted(value.items()))
    plain = isinstance(value, str) and re.fullmatch(r"[A-Za-z/._][\w/.=()+@ -]*(:[\w/.=()+@-]+)*|\d+(\.\d+)?(m|[KMG]i|%)|(\d+\.){3}\d+", value, re.ASCII) and value[-1] != " " and not re.fullmatch(r"(?i)y|n|yes|no|on|off|true|false|null|\.\w*", value)
    return value if plain else json.dumps(value, ensure_ascii=False)


def full(value):
    """A copy without what is null, which is nothing said."""
    return {key: full(one) for key, one in value.items() if one is not None} if isinstance(value, dict) else [full(one) for one in value] if isinstance(value, list) else value


def port_of(containers: list[dict], port: int | str) -> int | str:
    """A port's number, when it is given by the name a container has for it."""
    return next((had["containerPort"] for part in containers for had in part.get("ports", []) if had.get("name") == port), port)


def merge_key(name: str, items: list) -> str | None:
    """The key by which a strategic merge patch merges the list ``name``, a Service's ports by port."""
    return "port" if name == "ports" and any("port" in one for one in items if isinstance(one, dict)) else MERGED.get(name)


def merged(old, patch, strategic: bool):
    """``old`` with ``patch`` on it: a strategic merge patch, or a JSON merge patch."""
    if not isinstance(patch, dict):
        return patch
    need(not strategic or all(key[:1] != "$" or (key, one) == ("$patch", "replace") for key, one in patch.items()), "Failed to patch resource: of the $ directives the simulation has $patch: replace, and $patch: delete in a list")
    out = dict(old) if isinstance(old, dict) and not (strategic and "$patch" in patch) else {}
    for key, one in patch.items():
        if one is None:
            out.pop(key, None)
        elif strategic and isinstance(one, list) and (by := merge_key(key, one)):
            items = list(out.get(key) or [])
            for item in one:
                need(isinstance(item, dict) and by in item, f"Failed to patch resource: map: {json.dumps(item)} does not contain declared merge key: {by}")
                at = next((at for at, had in enumerate(items) if had.get(by) == item[by]), len(items))
                items[at:at + 1] = [] if item.get("$patch") == "delete" else [merged(dig(items, at, default={}), item, True)]
            out[key] = items
        elif key != "$patch" or not strategic:
            changed = strategic and key == "strategy" and dig(one, "type", default=dig(out, key, "type")) != dig(out, key, "type")
            out[key] = merged({} if changed else out.get(key), one, strategic)
    return out


def change(last, new):
    """The strategic merge patch of an apply: all of ``new``, and what ``last``, applied before it, has and it has not, deleted."""
    if not isinstance(last, dict) or not isinstance(new, dict):
        return new
    out = {key: None for key in last if key not in new}
    for key, one in new.items():
        if isinstance(one, list) and isinstance(last.get(key), list) and (by := merge_key(key, one or last[key])):
            before, now = ({item.get(by): item for item in items if isinstance(item, dict)} for items in (last[key], one))
            out[key] = [change(before.get(item.get(by)), item) if isinstance(item, dict) else item for item in one]
            out[key] += [{by: value, "$patch": "delete"} for value in before if value not in now]
        else:
            out[key] = change(last.get(key), one)
    return out


def selects(selector: str, labels: dict) -> bool:
    """Whether a label selector as kubectl takes it fits: a=b, a!=b, a in (b, c), a notin (b), a, !a."""
    for part in re.split(r",(?![^(]*\))", selector):
        found = re.fullmatch(r"\s*(!?)\s*([\w./-]+)\s*(?:(==?|!=)\s*([\w.-]*)|\s(in|notin)\s*\(([^()]*)\))?\s*", part)
        need(found and not (found[1] and (found[3] or found[5])), f"error: unable to parse requirement: {part.strip()!r} is not a label selector such as app=web, tier!=db or env in (dev,test)")
        wanted = [found[4]] if found[3] else [one.strip() for one in found[6].split(",")] if found[5] else None
        if (found[2] in labels if wanted is None else labels.get(found[2]) in wanted) == (found[1] == "!" or found[3] == "!=" or found[5] == "notin"):
            return False
    return True


def ref(one: dict) -> str:
    """deployment.apps/web: how kubectl names an object."""
    group = KINDS[one["kind"]][0].rpartition("/")[0]
    return f"{one['kind'].lower()}{'.' + group if group else ''}/{one['metadata']['name']}"


def template_of(one: dict) -> dict | None:
    """The pod template of a workload, or a pod itself."""
    return one if one["kind"] == "Pod" else dig(one, "spec", "jobTemplate", "spec", "template") if one["kind"] == "CronJob" else dig(one, "spec", "template") if f"{one['kind']}Spec" in SHAPES else None


def owner_of(one: dict) -> dict | None:
    return dig(one, "metadata", "ownerReferences", 0)


def ready(pod: dict) -> bool:
    return dig(pod, "status", "phase") == "Running" and all(one["ready"] for one in pod["status"].get("containerStatuses", [{"ready": False}]))


def sensible(one: dict) -> None:
    """A ValueError when an object of the right shape makes no sense."""
    kind, name, spec, template = one["kind"], one["metadata"]["name"], one.get("spec", {}), template_of(one)
    must(re.fullmatch(SHORT_NAME if kind in ("Namespace", "Service") else NAME, name), f"metadata.name: Invalid value: {json.dumps(name)}: a lowercase RFC 1123 name has lower case letters, digits, '-' or '.', and no sign at its ends")
    for key, value in [*one["metadata"].get("labels", {}).items(), *dig(template, "metadata", "labels", default={}).items()]:
        must(re.fullmatch(LABEL, value) and re.fullmatch(rf"({NAME}/)?(?=.){LABEL}", key), f"metadata.labels: Invalid value: '{key}={value}': a label has at most 63 letters, digits, '-', '_' or '.', and no sign at its ends")
    must(isinstance(json.loads(dig(one, "metadata", "annotations", APPLIED, default="{}")), dict), f"metadata.annotations: Invalid value: {APPLIED} is written by kubectl_apply")
    for key, value in one.get("data", {}).items() if kind in ("ConfigMap", "Secret") else ():
        must(re.fullmatch(r"[-._a-zA-Z0-9]{1,253}", key), f"data: Invalid value: {json.dumps(key)}: a key must consist of letters, digits, '-', '_' or '.'")
        must(kind == "ConfigMap" or re.fullmatch(r"(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?", value), f"data.{key}: illegal base64 data; plain text goes in stringData")
    if kind == "Service":
        ports = spec.get("ports", [])
        must(ports or spec["type"] == "ExternalName" or spec.get("clusterIP") == "None", "spec.ports: Required value")
        must(all(1 <= port["port"] <= 65535 and 30000 <= port.get("nodePort", 30000) <= 32767 for port in ports), "spec.ports: Invalid value: a port must be between 1 and 65535, and a nodePort in the range of valid ports, 30000-32767")
        must(len(ports) < 2 or len({port.get("name") for port in ports} - {None}) == len(ports), "spec.ports: Required value: each of several ports needs a name of its own")
        must(spec["type"] in ("NodePort", "LoadBalancer") or not any("nodePort" in port for port in ports), f"spec.ports[0].nodePort: Forbidden: may not be used when `type` is '{spec['type']}'")
    if template is None:
        return
    must(kind != "CronJob" or re.fullmatch(r"@(yearly|annually|monthly|weekly|daily|midnight|hourly)|[\d*/,A-Za-z?-]+( +[\d*/,A-Za-z?-]+){4}", spec["schedule"]), "spec.schedule: Invalid value: expected exactly 5 fields")
    pod, labels, rolling = template["spec"], dig(template, "metadata", "labels", default={}), dig(spec, "strategy", "rollingUpdate", default={})
    must(dig(spec, "selector", "matchLabels", default={}).items() <= labels.items(), f"spec.template.metadata.labels: Invalid value: {json.dumps(labels)}: `selector` does not match template `labels`")
    policies = ["OnFailure", "Never"] if kind in ("Job", "CronJob") else ["Always", "OnFailure", "Never"] if kind == "Pod" else ["Always"]
    must(pod.get("restartPolicy", "Always") in policies, f"spec.template.spec.restartPolicy: Unsupported value: {json.dumps(pod.get('restartPolicy', 'Always'))}: supported values: {', '.join(policies)}")
    must(spec.get("replicas", 0) <= MOST, f"spec.replicas: the simulation has at most {MOST} pods of a workload")
    must(all(isinstance(value, int) or re.fullmatch(r"\d{1,2}%|100%", value) for value in rolling.values()) and [str(value).strip("%") for value in rolling.values()] != ["0", "0"],
         "spec.strategy.rollingUpdate: Invalid value: maxSurge and maxUnavailable must be a number of pods or a percentage such as 25%, and not both 0")
    must(not rolling or spec["strategy"]["type"] != "Recreate", "spec.strategy.rollingUpdate: Forbidden: may not be specified when strategy `type` is 'Recreate'")
    must("requiredDuringScheduling" not in json.dumps(pod.get("affinity")), "spec.template.spec.affinity: the simulation has no required affinity; it places pods by nodeSelector, taints, CPU and memory")
    names, volumes = [part["name"] for part in pod["containers"]], {had["name"] for had in [*pod.get("volumes", []), *(claim["metadata"] for claim in spec.get("volumeClaimTemplates", []))]}
    for part in pod["containers"]:
        at, limits = f"spec.containers[{part['name']}]", dig(part, "resources", "limits", default={})
        must(re.fullmatch(SHORT_NAME, part["name"]) and names.count(part["name"]) == 1 and not re.search(r"\s", part["image"]), f"{at}: Invalid value: a container has a name of its own, of lower case letters, digits and '-', and an image without blanks")
        must(not (lost := {mount["name"] for mount in part.get("volumeMounts", [])} - volumes), f"{at}.volumeMounts: Not found: {', '.join(sorted(lost))}")
        for key, value in dig(part, "resources", "requests", default={}).items():
            must(amount(value) <= amount(limits.get(key, value)), f"{at}.resources.requests: Invalid value: {json.dumps(value)}: must be less than or equal to {key} limit of {limits.get(key)}")
        for entry in part.get("env", []):
            must("valueFrom" not in entry or "value" not in entry and len(entry["valueFrom"]) == 1, f"{at}.env.{entry['name']}: Invalid value: it takes either value or valueFrom, and valueFrom exactly one source")


class Kubernetes(App):
    """The cluster of a case, and kubectl on it."""

    def check_state(self) -> None:
        self.now = datetime.combine(self.today, datetime.min.time(), UTC)
        state, seen, starting, self.started = self.state, set(), not hasattr(self, "started"), True
        must(set(state) <= {"context", "objects", "images", "logs"} and isinstance(state.get("context"), str) and isinstance(state.get("objects"), list)
             and all(isinstance(state.setdefault(key, {}), dict) for key in ("images", "logs")), "the data is {context, objects, images, logs}: a text, a list and two maps")
        odd = [one for one in state["objects"] if not isinstance(one, dict) or one.get("kind") not in list(KINDS) or one.get("apiVersion") != KINDS[one["kind"]][0]]
        must(not odd, f"not an object with an apiVersion and kind of KINDS: {json.dumps(odd[:1])[:200]}")
        for one in state["objects"]:
            self.sound(one, ValueError)
            meta = one["metadata"]
            must((key := (one["kind"], meta.get("namespace"), meta["name"])) not in seen, f"{key} is there twice")
            seen.add(key)
            for at in [meta.get("creationTimestamp", "")] + ([one["firstTimestamp"], one["lastTimestamp"]] if one["kind"] == "Event" else []):
                must(moment(at) <= self.now, f"{key} has a time after the run's date")
        for kind, space, name in seen:
            owner = owner_of(self.find(kind, space, name))
            must((not space or ("Namespace", None, space) in seen) and (not owner or (owner["kind"], space, owner["name"]) in seen), f"{kind} {space}/{name} lies in a namespace, or belongs to an object, which the data has not")
        must(self.of("Node") and all(amount(dig(node, "status", "allocatable", name)) for node in self.of("Node") for name in ("cpu", "memory")), "the cluster has no Node, or one without CPU or memory")
        for name, image in state["images"].items():
            fits(image, "Image", f"images[{name}]")
            must(name == image_name(name), f"images: write {name} as {image_name(name)}")
            amount(image.get("memory", 0))
        must(len(ports := self.node_ports()) == len(set(ports)), "two Services have one nodePort")
        self.settle(starting)
        for key, lines in state["logs"].items():
            space, name, part = (key.split("/") + ["", ""])[:3]
            must(part in [one["name"] for one in dig(self.find("Pod", space, name), "spec", "containers", default=[])], f"logs: {key} is no <namespace>/<pod>/<container> of the pods {[one['metadata']['name'] for one in self.of('Pod', space)]}")
            fits(lines, "[Line]", f"logs[{key}]")
            must(all(moment(line["at"]) <= self.now for line in lines), f"logs: {key} has a line after the run's date")

    def normalize_arguments(self, tool, arguments):
        """As the connector has it: events are those of every namespace unless one is named; null is nothing given."""
        given = {key: value for key, value in arguments.items() if value is not None}
        return given | ({"allNamespaces": True} if tool["name"] == "kubectl_get" and "namespace" not in given and str(given.get("resourceType")).lower() in KINDS["Event"][1] else {})

    def of(self, kind: str, space: str | None = None) -> list[dict]:
        """The objects of a kind, in one namespace or all, in kubectl's order."""
        found = [one for one in self.state["objects"] if one["kind"] == kind and space in (None, one["metadata"].get("namespace"))]
        return sorted(found + (self.events(space) if kind == "Event" else []), key=lambda one: (one["metadata"].get("namespace", ""), one["metadata"]["name"]))

    def find(self, kind: str, space: str | None, name: str | None) -> dict | None:
        among = self.of(kind, space) if kind == "Event" else self.state["objects"]
        return next((one for one in among if one["kind"] == kind and one["metadata"]["name"] == name and one["metadata"].get("namespace") == space), None)

    def owned(self, owner: dict, kind: str) -> list[dict]:
        """What an object owns, the oldest first."""
        meta = owner["metadata"]
        found = [one for one in self.of(kind, meta["namespace"]) if (by := owner_of(one)) and (by["kind"], by["name"]) == (owner["kind"], meta["name"])]
        return sorted(found, key=lambda one: moment(one["metadata"]["creationTimestamp"]))

    def node_ports(self, but: dict | None = None) -> list[int]:
        return [port["nodePort"] for one in self.of("Service") if one is not but for port in one["spec"].get("ports", []) if "nodePort" in port]

    @staticmethod
    def free(start: str, used: set) -> str:
        return next(address for at in range(10, 60000) if (address := f"{start}{at // 250}.{at % 250 + 1}") not in used)

    def fill(self, one: dict) -> None:
        """What the server fills in where a manifest is silent."""
        kind, meta, spec = one["kind"], one["metadata"], one.get("spec", {})
        meta.setdefault("namespace", "default") if KINDS[kind][2] else meta.pop("namespace", None)
        meta.setdefault("uid", str(uuid.uuid5(uuid.NAMESPACE_URL, f"{kind}/{meta.get('namespace')}/{meta['name']}")))
        if kind == "Secret":
            one.setdefault("type", "Opaque")
            if text := one.pop("stringData", None):
                one["data"] = one.get("data", {}) | {key: base64.b64encode(value.encode()).decode() for key, value in text.items()}
        elif kind in ("Deployment", "ReplicaSet", "StatefulSet"):
            spec.setdefault("replicas", 1)
            if kind == "Deployment" and spec.setdefault("strategy", {}).setdefault("type", "RollingUpdate") == "RollingUpdate":
                spec["strategy"]["rollingUpdate"] = {"maxSurge": "25%", "maxUnavailable": "25%"} | spec["strategy"].get("rollingUpdate", {})
        elif kind == "PersistentVolumeClaim" and "storageClassName" not in spec:
            if usual := next((had for had in self.of("StorageClass") if dig(had, "metadata", "annotations", "storageclass.kubernetes.io/is-default-class") == "true"), None):
                spec["storageClassName"] = usual["metadata"]["name"]
        elif kind == "Service":
            if spec.setdefault("type", "ClusterIP") != "ExternalName" and not spec.get("clusterIP"):
                spec["clusterIP"] = self.free("10.96.", {dig(had, "spec", "clusterIP") for had in self.of("Service")})
            for port in spec.get("ports", []):
                port.setdefault("protocol", "TCP")
                port.setdefault("targetPort", port["port"])
                if spec["type"] in ("NodePort", "LoadBalancer") and "nodePort" not in port:
                    port["nodePort"] = next(number for number in range(30086, 32768) if number not in [*self.node_ports(), *(had.get("nodePort") for had in spec["ports"])])

    def sound(self, one: dict, kind: type[Exception] = ToolError) -> None:
        """Checks an object, and fills in what the server does."""
        try:
            fits(one, one["kind"])
            self.fill(one)
            sensible(one)
        except ValueError as error:
            raise kind(f'The {one["kind"]} "{dig(one, "metadata", "name")}" is invalid: {str(error).lstrip(".: ")}') from error

    def put(self, new: dict, old: dict | None, force: bool = False) -> bool:
        """Puts an object in the cluster, in place of ``old``, once it is whole. Whether it differs from it."""
        new = {key: value for key, value in full(new).items() if key != "status"}
        kind, name, had = new["kind"], new["metadata"]["name"], dig(old, "metadata", default={"creationTimestamp": stamp(self.now), "uid": str(uuid.uuid5(uuid.NAMESPACE_URL, f"{new['kind']}/{self.new_number()}"))})
        meta = new["metadata"] = {key: value for key, value in new["metadata"].items() if key not in SERVERS} | {key: value for key, value in had.items() if key in SERVERS}
        self.sound(new)
        need(not KINDS[kind][2] or self.find("Namespace", None, meta["namespace"]), f'Error from server (NotFound): namespaces "{meta.get("namespace")}" not found')
        fixed = [key for key in FIXED.get(kind, []) if old and old.get("spec", old).get(key) != new.get("spec", new).get(key) and (kind != "Service" or old["spec"]["type"] == new["spec"]["type"])]
        if kind == "Pod" and old:
            bare = [one["spec"] | {"containers": [part | {"image": ""} for part in one["spec"]["containers"]]} for one in (old, new)]
            fixed = ["spec (all but the images of a pod)"] if bare[0] != bare[1] else ["metadata.labels (of a workload's pod)"] if owner_of(old) and had.get("labels") != meta.get("labels") else []
        need(force or not fixed, f'The {kind} "{name}" is invalid: {"".join(fixed[:1])}: Invalid value: field is immutable')
        mine = [port["nodePort"] for port in new["spec"].get("ports", []) if "nodePort" in port] if kind == "Service" else []
        need(len({*mine, *self.node_ports(old)}) == len(mine) + len(self.node_ports(old)), f'The Service "{name}" is invalid: spec.ports[0].nodePort: Invalid value: {mine}: provided port is already allocated')
        differs = not old or {**old, "status": None} != {**new, "status": None}
        if "status" in (old or {}) and (kind != "Pod" or old["spec"] == new["spec"]):
            new["status"] = old["status"]
        self.state["objects"] = [one for one in self.state["objects"] if one is not old] + [new]
        return differs

    def settle(self, starting: bool = False) -> None:
        """Brings the cluster to rest. ``starting``: what the workloads have is as old as they are."""
        self.starting, objects, before = starting, self.state["objects"], None
        while before != (before := json.dumps(objects)):
            spaces, nodes = ({one["metadata"]["name"] for one in self.of(kind)} for kind in ("Namespace", "Node"))
            used = {(pod["metadata"]["namespace"], dig(volume, "persistentVolumeClaim", "claimName")) for pod in self.of("Pod") for volume in pod["spec"].get("volumes", [])}
            def stays(one: dict) -> bool:
                meta, by, space = one["metadata"], owner_of(one), one["metadata"].get("namespace")
                return (space is None or space in spaces) and (not by or bool(self.find(by["kind"], space, by["name"]))) and dig(one, "spec", "nodeName") in (None, *nodes) and ("deletionTimestamp" not in meta or (space, meta["name"]) in used)
            objects[:] = [one for one in objects if stays(one)]
            for claim in self.of("PersistentVolumeClaim"):
                bound = dig(claim, "status", "phase") == "Bound" or "volumeName" in claim["spec"] or self.find("StorageClass", None, claim["spec"].get("storageClassName"))
                claim["status"] = {"phase": "Bound" if bound else "Pending"}
            for kind, bring in (("Deployment", self.deployment), ("ReplicaSet", self.resize), ("StatefulSet", self.stateful), ("Job", self.job), ("Pod", self.run)):
                for one in self.of(kind):
                    bring(one)
        self.state["logs"] = {key: lines for key, lines in self.state["logs"].items() if starting or self.find("Pod", *key.split("/")[:2])}

    def make(self, kind: str, owner: dict, name: str, labels: dict, spec: dict) -> dict:
        """A new object of a workload's."""
        at, above = owner["metadata"]["creationTimestamp"] if self.starting else stamp(self.now), owner["metadata"]
        by = {"apiVersion": KINDS[owner["kind"]][0], "kind": owner["kind"], "name": above["name"], "uid": above["uid"], "controller": True}
        meta = {"name": name, "namespace": above["namespace"], "labels": labels, "creationTimestamp": at, "ownerReferences": [by], "uid": str(uuid.uuid5(uuid.NAMESPACE_URL, f"{name}/{self.new_number()}"))}
        self.state["objects"].append(one := {"apiVersion": KINDS[kind][0], "kind": kind, "metadata": meta, "spec": copy.deepcopy(spec)})
        return one

    def pod(self, owner: dict, name: str = "", **labels) -> dict:
        """A new pod of a workload, started."""
        template, above, space = owner["spec"]["template"], owner["metadata"]["name"], owner["metadata"]["namespace"]
        while not name or self.find("Pod", space, name):
            name = f"{above}-{digest([above, space, self.new_number()], 5)}"
        one = self.make("Pod", owner, name, dig(template, "metadata", "labels", default={}) | labels, template["spec"])
        one["metadata"] |= {"annotations": dict(notes)} if (notes := dig(template, "metadata", "annotations")) else {}
        for claim in owner["spec"].get("volumeClaimTemplates", []):
            volume = claim["metadata"]["name"]
            if not self.find("PersistentVolumeClaim", space, f"{volume}-{name}"):
                about = {"name": f"{volume}-{name}", "namespace": space, "creationTimestamp": one["metadata"]["creationTimestamp"]}
                self.fill(new := {"apiVersion": "v1", "kind": "PersistentVolumeClaim", "metadata": about, "spec": copy.deepcopy(claim["spec"])})
                self.state["objects"].append(new)
            one["spec"].setdefault("volumes", []).append({"name": volume, "persistentVolumeClaim": {"claimName": f"{volume}-{name}"}})
        self.run(one)
        return one

    def count(self, owner: dict, pods: list[dict], updated: int = 0) -> None:
        """A workload's status; like Kubernetes, it says nothing of what is 0."""
        up = sum(map(ready, pods))
        owner["status"] = {"replicas": len(pods)} | {key: value for key, value in {"readyReplicas": up, "availableReplicas": up, "updatedReplicas": updated}.items() if value}

    def resize(self, owner: dict, want: int | None = None) -> None:
        """Gives a ReplicaSet its pods; those not ready go first, then the newest."""
        want = owner["spec"]["replicas"] = owner["spec"]["replicas"] if want is None else want
        pods = self.owned(owner, "Pod")
        pods += [self.pod(owner) for _ in range(want - len(pods))]
        for one in sorted(reversed(pods), key=ready)[:max(0, len(pods) - want)]:
            self.state["objects"].remove(one)
        self.count(owner, self.owned(owner, "Pod"))

    def deployment(self, one: dict) -> None:
        """Rolls a Deployment out as far as its limits let it."""
        spec, sets, want = one["spec"], self.owned(one, "ReplicaSet"), one["spec"]["replicas"]
        def number(had: dict) -> int:
            return int(text) if (text := dig(had, "metadata", "annotations", REVISION, default="")).isdecimal() else 0
        def bare(template: dict) -> dict:
            return {**template, "metadata": {**template.get("metadata", {}), "labels": {key: value for key, value in dig(template, "metadata", "labels", default={}).items() if key != HASH}}}
        for had in sets:
            if not number(had):
                had["metadata"].setdefault("annotations", {})[REVISION] = str(max(map(number, sets)) + 1)
        new, last = next((had for had in sets if bare(had["spec"]["template"]) == bare(spec["template"])), None), max(map(number, sets), default=0)
        if not new or number(new) < last:
            if not new:
                taken = self.find("ReplicaSet", one["metadata"]["namespace"], f"{one['metadata']['name']}-{digest(spec['template'])}")
                mark = {HASH: digest([spec["template"], self.new_number()] if taken else spec["template"])}
                template = spec["template"] | {"metadata": spec["template"]["metadata"] | {"labels": spec["template"]["metadata"]["labels"] | mark}}
                new = self.make("ReplicaSet", one, f"{one['metadata']['name']}-{mark[HASH]}", template["metadata"]["labels"], {"replicas": 0, "selector": {"matchLabels": spec["selector"]["matchLabels"] | mark}, "template": template})
            new["metadata"].setdefault("annotations", {})[REVISION] = str(last + 1)
            new["metadata"]["annotations"] |= {CAUSE: cause} if (cause := dig(one, "metadata", "annotations", CAUSE)) else {}
        one["metadata"].setdefault("annotations", {})[REVISION] = str(number(new))
        olds, rolling = [had for had in sets if had is not new], spec["strategy"].get("rollingUpdate", {})
        surge, fewer = (value if isinstance(value, int) else rounded(int(value[:-1]) * want / 100) for value, rounded in ((rolling.get("maxSurge", 0), math.ceil), (rolling.get("maxUnavailable", 0), math.floor)))
        fewer = min(want, fewer or int(not surge))
        for had in [*olds, new]:
            self.resize(had, 0 if had is not new and spec["strategy"]["type"] == "Recreate" else None)
        before = None
        while before != (before := [had["spec"]["replicas"] for had in [*olds, new]]):
            size, old = before[-1], sum(before[:-1])
            self.resize(new, want if size > want or not old else min(want, max(size, want + surge - old)))
            fit = {had["metadata"]["name"]: had["status"].get("readyReplicas", 0) for had in [*olds, new]}
            room = old + fit[new["metadata"]["name"]] - (want - fewer)
            # The broken pods of the old go first, then as many good ones as the limit spares.
            for broken in (True, False):
                for had in olds:
                    have, good = had["spec"]["replicas"], fit[had["metadata"]["name"]]
                    if (cut := min(room, have - good if broken else have, room if broken else sum(fit.values()) - (want - fewer))) > 0:
                        self.resize(had, have - cut)
                        fit[had["metadata"]["name"]], room = had["status"].get("readyReplicas", 0), room - cut
        pods, mine = [pod for had in [*olds, new] for pod in self.owned(had, "Pod")], self.owned(new, "Pod")
        up = sum(map(ready, pods))
        done, enough = len(mine) == want == len(pods) == up, up >= want - fewer
        late = self.now - moment(new["metadata"]["creationTimestamp"]) > timedelta(seconds=spec.get("progressDeadlineSeconds", 600))
        going = "NewReplicaSetAvailable" if done else "ProgressDeadlineExceeded" if late else "ReplicaSetUpdated"
        self.count(one, pods, len(mine))
        one["status"]["conditions"] = [{"type": "Available", "status": str(enough), "reason": "MinimumReplicas" + ("Available" if enough else "Unavailable")}, {"type": "Progressing", "status": str(done or not late), "reason": going}]

    def stateful(self, one: dict) -> None:
        spec, name, space = one["spec"], one["metadata"]["name"], one["metadata"]["namespace"]
        mark, want, whole = f"{name}-{digest(spec['template'])}", spec["replicas"], True
        [self.state["objects"].remove(pod) for pod in self.owned(one, "Pod") if int(pod["metadata"]["name"].rpartition("-")[2]) >= want]
        for at in range(want):
            if not (pod := self.find("Pod", space, f"{name}-{at}")):
                pod = self.pod(one, f"{name}-{at}", **{SET_HASH: mark})
            self.run(pod)
            # A pod of that name which is not the set's own is in its way.
            if not (whole := ready(pod) and owner_of(pod) is not None):
                break
        for at in reversed(range(dig(spec, "updateStrategy", "rollingUpdate", "partition", default=0), want)) if whole and dig(spec, "updateStrategy", "type") != "OnDelete" else ():
            pod = self.find("Pod", space, f"{name}-{at}")
            if pod["metadata"]["labels"].get(SET_HASH) != mark:
                self.state["objects"].remove(pod)
                if not ready(self.pod(one, f"{name}-{at}", **{SET_HASH: mark})):
                    break
        pods = self.owned(one, "Pod")
        self.count(one, pods, sum(pod["metadata"]["labels"].get(SET_HASH) == mark for pod in pods))

    def job(self, one: dict) -> None:
        if dig(one, "status", "conditions"):
            return
        tries, at, pods = one["spec"].get("backoffLimit", 6) + 1, one["metadata"]["creationTimestamp"], self.owned(one, "Pod")
        while len(pods) < tries and all(pod["status"]["phase"] == "Failed" for pod in pods):
            pods.append(self.pod(one, **{"job-name": one["metadata"]["name"]}))
        self.run(pods[-1])
        phases = [pod["status"]["phase"] for pod in pods]
        # A container started again in its pod (OnFailure) takes the pod with it when the tries are over.
        if crashed := "lastState" in dig(pods[-1], "status", "containerStatuses", 0, default={}):
            self.state["objects"].remove(pods[-1])
        failed, done = tries if crashed else phases.count("Failed"), phases[-1] == "Succeeded"
        one["status"] = {"startTime": at} | {key: value for key, value in {"active": int(not done and failed < tries), "succeeded": int(done), "failed": failed}.items() if value}
        if done or failed >= tries:
            one["status"]["conditions"] = [{"type": "Complete" if done else "Failed", "status": "True", "reason": "CompletionsReached" if done else "BackoffLimitExceeded"}]

    def place(self, pod: dict) -> tuple[str | None, str]:
        """The node a pod goes to, or None and why."""
        for name in filter(None, (dig(volume, "persistentVolumeClaim", "claimName") for volume in pod["spec"].get("volumes", []))):
            claim = self.find("PersistentVolumeClaim", pod["metadata"]["namespace"], name)
            if not claim or dig(claim, "status", "phase") != "Bound":
                return None, "pod has unbound immediate PersistentVolumeClaims" if claim else f'persistentvolumeclaim "{name}" not found'
        def asks(one: dict, name: str) -> float:
            return sum(amount(dig(part, "resources", "requests", name) or dig(part, "resources", "limits", name) or 0) for part in one["spec"]["containers"])
        def refuses(node: dict) -> str | None:
            if not pod["spec"].get("nodeSelector", {}).items() <= (node["metadata"].get("labels", {}) | {"kubernetes.io/hostname": node["metadata"]["name"]}).items():
                return "node(s) didn't match Pod's node affinity/selector"
            if dig(node, "spec", "unschedulable"):
                return "node(s) were unschedulable"
            for taint in dig(node, "spec", "taints", default=[]) + [{"key": "node.kubernetes.io/not-ready", "effect": "NoSchedule"}] * (self.status(node) == "NotReady"):
                if taint["effect"] != "PreferNoSchedule" and not any(had.get("key") in (None, taint["key"]) and had.get("effect") in (None, taint["effect"]) and (had.get("operator") == "Exists" or had.get("value", "") == taint.get("value", ""))
                                                                     for had in pod["spec"].get("tolerations", [])):
                    return f"node(s) had untolerated taint {{{taint['key']}: {taint.get('value', '')}}}"
            return next((f"Insufficient {name}" for name in ("cpu", "memory") if asks(pod, name) > left[name] + 1e-9), None)
        reasons, good, nodes = [], [], self.of("Node")
        for node in nodes:
            on = [had for had in self.of("Pod") if had["spec"].get("nodeName") == node["metadata"]["name"] and dig(had, "status", "phase") not in ("Succeeded", "Failed")]
            left = {name: amount(node["status"]["allocatable"][name]) - sum(asks(had, name) for had in on) for name in ("cpu", "memory")}
            why = refuses(node)
            reasons.append(why) if why else good.append((-left["cpu"], node["metadata"]["name"]))
        return (min(good)[1], "") if good else (None, f"0/{len(nodes)} nodes are available: {', '.join(f'{reasons.count(why)} {why}' for why in sorted(set(reasons)))}.")

    def environment(self, pod: dict, part: dict) -> tuple[dict, str | None]:
        """The variables of a container, and what they lack to be made."""
        found, space = {}, pod["metadata"]["namespace"]
        for entry in [*part.get("envFrom", []), *part.get("env", [])]:
            field, at = next(iter(entry.get("valueFrom", entry).items())) if "name" not in entry or "valueFrom" in entry else ("value", None)
            if not field.startswith(("configMap", "secret")):
                found[entry["name"]] = entry.get("value", "set by the cluster" if at else "")
                continue
            kind = "Secret" if field.startswith("secret") else "ConfigMap"
            one = self.find(kind, space, at["name"])
            had = {key: base64.b64decode(value).decode(errors="replace") if kind == "Secret" else value for key, value in dig(one, "data", default={}).items()}
            if not at.get("optional") and (not one or at.get("key", None) not in (None, *had)):
                return found, f"couldn't find key {at['key']} in {kind} {space}/{at['name']}" if one else f'{kind.lower()} "{at["name"]}" not found'
            found |= {entry["name"]: had[at["key"]]} if at.get("key") in had else {} if "key" in at else {entry.get("prefix", "") + key: value for key, value in had.items()}
        return found, None

    def probed(self, pod: dict, part: dict, name: str) -> str | None:
        """What a probe of a container finds wrong, or None."""
        image, probe = self.state["images"].get(image_name(part["image"]), {}), part.get(name, {})
        if not (at := probe.get("httpGet") or probe.get("tcpSocket")) or "ports" not in image:
            return None
        port, path, said = port_of([part], at["port"]), at.get("path", "/"), f"{name.removesuffix('Probe').capitalize()} probe failed: "
        address = f"{pod['status']['podIP']}:{port}"
        if port not in image["ports"]:
            return said + (f'Get "http://{address}{path}": ' if "httpGet" in probe else "") + f"dial tcp {address}: connect: connection refused"
        return f"{said}HTTP probe failed with statuscode: 404" if "httpGet" in probe and path not in image.get("paths", [path]) else None

    def ending(self, pod: dict, part: dict) -> tuple[int, str, list[str]] | None:
        """How a container that starts now ends: its code, the reason and what it says last. None when it goes on."""
        image, had = self.state["images"].get(image_name(part["image"]), {}), self.environment(pod, part)[0]
        for need in image.get("needs", []):
            if not fnmatch.fnmatchcase(had.get(need["env"], ""), need.get("matches", "?*")):
                return 1, "Error", [need["log"]]
        if "memory" in image and amount(image["memory"]) > amount(dig(part, "resources", "limits", "memory", default=image["memory"])):
            return 137, "OOMKilled", []
        if "exits" in image:
            return image["exits"], "Error" if image["exits"] else "Completed", []
        return (137, "Error", []) if self.probed(pod, part, "livenessProbe") else None

    def run(self, pod: dict) -> None:
        """Starts a pod, or tries again one that is not ready."""
        meta, spec, had = pod["metadata"], pod["spec"], pod.get("status", {})
        if had.get("phase") in ("Succeeded", "Failed") or "containerStatuses" in had and ready(pod):
            return
        node, why = (spec["nodeName"], "") if "nodeName" in spec else self.place(pod)
        if not node:
            pod["status"] = {"phase": "Pending", "conditions": [{"type": "PodScheduled", "status": "False", "reason": "Unschedulable", "message": why}]}
            return
        spec["nodeName"], at = node, meta["creationTimestamp"]
        pod["status"] = {"podIP": had.get("podIP") or self.free("10.244.", {dig(one, "status", "podIP") for one in self.of("Pod")})}
        missing = next((f'MountVolume.SetUp failed for volume "{volume["name"]}" : {kind.lower()} "{name}" not found' for volume in spec.get("volumes", []) for kind, field, key in (("ConfigMap", "configMap", "name"), ("Secret", "secret", "secretName"))
                        if (name := dig(volume, field, key)) and not volume[field].get("optional") and not self.find(kind, meta["namespace"], name)), None)
        # How often a container that keeps ending was started again since: after 10, 30, 70, 150 and 310 s, then every 300 s.
        age = (self.now - moment(at)).total_seconds()
        again = 1 + sum(age >= 10 * (2**step - 1) for step in range(1, 6)) + max(0, int((age - 310) // 300))
        def status(part: dict) -> dict:
            before = next((one["restartCount"] for one in had.get("containerStatuses", []) if one["name"] == part["name"]), 0)
            one = {"name": part["name"], "image": part["image"], "ready": False, "restartCount": before}
            stuck = (("ContainerCreating", missing) if missing else ("ImagePullBackOff", f'Back-off pulling image "{part["image"]}": not found') if image_name(part["image"]) not in self.state["images"]
                     else ("CreateContainerConfigError", lacks) if (lacks := self.environment(pod, part)[1]) else None)
            if stuck:
                return one | {"state": {"waiting": dict(zip(("reason", "message"), stuck, strict=True))}}
            if not (ended := self.ending(pod, part)):
                return one | {"ready": not self.probed(pod, part, "readinessProbe"), "state": {"running": {"startedAt": stamp(self.now) if before else at}}}
            last = {"terminated": {"exitCode": ended[0], "reason": ended[1], "startedAt": at, "finishedAt": at}}
            if (policy := spec.get("restartPolicy", "Always")) == "Never" or policy == "OnFailure" and not ended[0]:
                return one | {"state": last}
            return one | {"restartCount": max(again, before), "lastState": last, "state": {"waiting": {"reason": "CrashLoopBackOff", "message": f"Back-off restarting failed container {part['name']} in pod {meta['name']}_{meta['namespace']}"}}}
        parts = [status(part) for part in spec["containers"]]
        codes = [dig(one, "state", "terminated", "exitCode") for one in parts]
        phase = ("Failed" if any(codes) else "Succeeded") if None not in codes else "Running" if any({"running", "terminated"} & set(one["state"]) or "lastState" in one for one in parts) else "Pending"
        up = phase == "Running" and all(one["ready"] for one in parts)
        pod["status"] |= {"phase": phase, "conditions": [{"type": "PodScheduled", "status": "True"}, {"type": "Ready", "status": str(up)}], "containerStatuses": parts}

    def events(self, space: str | None) -> list[dict]:
        """What the cluster, as it is, would have said in the last hour."""
        found, hour = [], self.now - timedelta(hours=1)
        def say(one: dict, kind: str, reason: str, message: str, lasting: bool = True) -> None:
            meta, first = one["metadata"], max(moment(one["metadata"]["creationTimestamp"]), hour)
            if lasting or moment(meta["creationTimestamp"]) >= hour:
                about = {"kind": one["kind"], "name": meta["name"], "namespace": meta["namespace"]}
                found.append({"apiVersion": "v1", "kind": "Event", "metadata": {"name": f"{meta['name']}.{digest([meta['uid'], reason, message], 16)}", "namespace": meta["namespace"], "creationTimestamp": stamp(first)}, "involvedObject": about,
                              "type": kind, "reason": reason, "message": message, "firstTimestamp": stamp(first), "lastTimestamp": stamp(self.now if lasting else first), "count": 1})
        for one in [*self.of("Deployment", space), *self.of("Job", space)]:
            for had in (had for had in self.owned(one, "ReplicaSet") if had["spec"]["replicas"]):
                say(one, "Normal", "ScalingReplicaSet", f"Scaled up replica set {had['metadata']['name']} to {had['spec']['replicas']}", moment(had["metadata"]["creationTimestamp"]) >= hour)
            if self.status(one) == "Failed":
                say(one, "Warning", "BackoffLimitExceeded", "Job has reached the specified backoff limit", False)
        for pod in self.of("Pod", space):
            if why := dig(pod, "status", "conditions", 0, "message"):
                say(pod, "Warning", "FailedScheduling", why)
                continue
            say(pod, "Normal", "Scheduled", f"Successfully assigned {pod['metadata']['namespace']}/{pod['metadata']['name']} to {pod['spec']['nodeName']}", False)
            for part, one in zip(pod["spec"]["containers"], pod["status"].get("containerStatuses", []), strict=False):
                why, message = dig(one, "state", "waiting", "reason"), dig(one, "state", "waiting", "message")
                kind, reason, said = {"ImagePullBackOff": ("Normal", "BackOff", message), "CrashLoopBackOff": ("Warning", "BackOff", message), "ContainerCreating": ("Warning", "FailedMount", message),
                                      "CreateContainerConfigError": ("Warning", "Failed", f"Error: {message}")}.get(why, ("Normal", "Started", f"Started container {part['name']}"))
                say(pod, kind, reason, said, bool(why))
                if why == "ImagePullBackOff":
                    say(pod, "Warning", "Failed", f'Failed to pull image "{part["image"]}": rpc error: code = NotFound desc = failed to pull and unpack image: {part["image"]}: not found')
                probes = [self.probed(pod, part, name) for name in ("livenessProbe", "readinessProbe")] if why in (None, "CrashLoopBackOff") and not one["ready"] and pod["status"]["phase"] == "Running" else []
                [say(pod, "Warning", "Unhealthy", failed) for failed in probes if failed]
        return found

    @staticmethod
    def shown(one: dict) -> dict:
        """An object as the connector shows it, the values of a Secret masked."""
        if one["kind"] != "Secret":
            return one
        one = one | {"data": dict.fromkeys(one.get("data", {}), "***")}
        if text := dig(one, "metadata", "annotations", APPLIED):
            last = {key: dict.fromkeys(value, "***") if key in ("data", "stringData") else value for key, value in json.loads(text).items()}
            one["metadata"] = one["metadata"] | {"annotations": one["metadata"]["annotations"] | {APPLIED: json.dumps(last)}}
        return one

    @staticmethod
    def status(one: dict) -> str:
        """The status the connector gives in a list, for a pod the one kubectl prints."""
        kind, state = one["kind"], one.get("status", {})
        if kind == "Pod":
            whys = [dig(had, "state", how, "reason") for had in state.get("containerStatuses", []) for how in ("waiting", "terminated")]
            return next(filter(None, whys), state["phase"])
        if "readyReplicas" in state:
            return f"{state['readyReplicas']}/{state['replicas']} ready"
        if kind == "Node":
            return next(("Ready" if had["status"] == "True" else "NotReady" for had in state.get("conditions", []) if had["type"] == "Ready"), "Ready")
        return dig(one, "spec", "type") or (dig(state, "conditions", 0, "type", default="Running") if kind == "Job" else state.get("phase", "Active"))

    def age(self, text: str) -> str:
        """How long ago, as kubectl writes it."""
        seconds = int((self.now - moment(text)).total_seconds())
        for size, unit, small, other, both, most in ((1, "s", 1, "", 0, 120), (60, "m", 1, "s", 600, 10800), (3600, "h", 60, "m", 28800, 172800), (86400, "d", 3600, "h", 691200, 63072000), (31536000, "y", 86400, "d", 10**11, 10**12)):
            if seconds < most:
                rest = seconds % size // small if seconds < both else 0
                return f"{seconds // size}{unit}" + (f"{rest}{other}" if rest else "")

    def row(self, one: dict) -> dict:
        """What kubectl get -o wide says of an object after its name."""
        kind, meta, spec, state, end = one["kind"], one["metadata"], one.get("spec", {}), one.get("status", {}), {"AGE": self.age(one["metadata"]["creationTimestamp"])}
        parts, had = dig(template_of(one), "spec", "containers", default=[]), state.get("containerStatuses", [])
        made, up = end | {"CONTAINERS": ",".join(part["name"] for part in parts), "IMAGES": ",".join(part["image"] for part in parts)}, state.get("readyReplicas", 0)
        ports = ",".join(f"{port['port']}{':' + str(port['nodePort']) if 'nodePort' in port else ''}/{port['protocol']}" for port in spec.get("ports", [])) if kind == "Service" else ""
        return {
            "Pod": lambda: {"READY": f"{sum(part['ready'] for part in had)}/{len(parts)}", "STATUS": self.status(one), "RESTARTS": sum(part["restartCount"] for part in had), **end, "IP": state.get("podIP"), "NODE": spec.get("nodeName")},
            "Deployment": lambda: {"READY": f"{up}/{spec['replicas']}", "UP-TO-DATE": state.get("updatedReplicas", 0), "AVAILABLE": up, **made},
            "ReplicaSet": lambda: {"DESIRED": spec["replicas"], "CURRENT": state["replicas"], "READY": up, **made},
            "StatefulSet": lambda: {"READY": f"{up}/{spec['replicas']}", **made},
            "Job": lambda: {"STATUS": self.status(one), "COMPLETIONS": f"{state.get('succeeded', 0)}/1", **made},
            "CronJob": lambda: {"SCHEDULE": spec["schedule"], "SUSPEND": spec.get("suspend", False), **made},
            "Service": lambda: {"TYPE": spec["type"], "CLUSTER-IP": spec.get("clusterIP"), "EXTERNAL-IP": spec.get("externalName", "<pending>" if spec["type"] == "LoadBalancer" else None), "PORT(S)": ports, **end, "SELECTOR": ",".join(f"{key}={value}" for key, value in spec.get("selector", {}).items())},
            "ConfigMap": lambda: {"DATA": len(one.get("data", {})), **end},
            "Secret": lambda: {"TYPE": one["type"], "DATA": len(one.get("data", {})), **end},
            "PersistentVolumeClaim": lambda: {"STATUS": "Terminating" if "deletionTimestamp" in meta else state["phase"], "CAPACITY": dig(spec, "resources", "requests", "storage"), "STORAGECLASS": spec.get("storageClassName"), **end},
            "Namespace": lambda: {"STATUS": "Active", **end},
            "Node": lambda: {"STATUS": self.status(one) + (",SchedulingDisabled" if dig(spec, "unschedulable") else ""), **end},
            "Event": lambda: {"LAST SEEN": self.age(one["lastTimestamp"]), "TYPE": one["type"], "REASON": one["reason"], "OBJECT": f"{one['involvedObject']['kind'].lower()}/{one['involvedObject']['name']}", "MESSAGE": one["message"]},
        }.get(kind, lambda: end)()

    @staticmethod
    def table(rows: list[dict]) -> str:
        """Rows of the same columns as kubectl prints them."""
        texts = [list(rows[0]), *([str(value) if value not in (None, "") else "<none>" for value in row.values()] for row in rows)]
        widths = [max(map(len, column)) for column in zip(*texts, strict=True)]
        return "\n".join("   ".join(text.ljust(width) for text, width in zip(row, widths, strict=True)).rstrip() for row in texts)

    def tree(self, value: dict, pad: str = "", named: bool = False) -> list[str]:
        """An object as kubectl describe writes one it has no form of its own for; ``named``: its keys are a person's."""
        lines = []
        for key, one in value.items():
            name = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", key[:1].upper() + key[1:]) if key.isalpha() and not named else key
            name = {"Api Version": "API Version", "Uid": "UID"}.get(name, name)
            if not isinstance(one, (dict, list)) or not one:
                lines.append(f"{pad}{name}:  " + ("<none>" if one in (None, "", {}, []) else str(one)).replace("\n", f"\n{pad}  "))
                continue
            lines.append(f"{pad}{name}:")
            for item in one if isinstance(one, list) else [one]:
                lines += self.tree(item, pad + "  ", key in ("labels", "matchLabels", "annotations", "selector", "nodeSelector", "data")) if isinstance(item, dict) else [f"{pad}  {item}"]
        return lines

    def kinds(self, text: str, context: str = "") -> list[str]:
        """The kinds a resource type names: pods, deploy, deployments.apps, all, or several with commas."""
        need(context in ("", self.state["context"]), f'error: context "{context}" does not exist; the only one is {json.dumps(self.state["context"])}')
        found = []
        for name in (name.strip().partition(".")[0] for name in text.lower().split(",")):
            kinds = list(KINDS)[:7] if name == "all" else [kind for kind, (_, names, _) in KINDS.items() if name in names]
            need(kinds, f"error: the simulation has no resource type {json.dumps(name)}; it has {', '.join(names[0] for _, names, _ in KINDS.values())}")
            found += kinds
        return found

    def one(self, resourceType: str, name: str, namespace: str, context: str) -> dict:
        kind, *more = self.kinds(resourceType, context)
        need(not more, f"error: with a name there must be one resource type, not {json.dumps(resourceType)}")
        found = self.find(kind, namespace if KINDS[kind][2] else None, name)
        need(found, json.dumps({"error": f"Resource {resourceType.lower()}/{name} not found" + (f" in namespace {namespace}" if KINDS[kind][2] else ""), "status": "not_found"}, indent=2))
        return found

    def chosen(self, resourceType: str, namespace: str, allNamespaces: bool, selector: str, context: str) -> list[dict]:
        found = [one for kind in dict.fromkeys(self.kinds(resourceType, context)) for one in self.of(kind, None if allNamespaces or not KINDS[kind][2] else namespace)]
        return [one for one in found if selects(selector, one["metadata"].get("labels", {}))] if selector.strip() else found

    @staticmethod
    def manifest(manifest: str | None, filename: str | None) -> list[dict]:
        """The objects of a manifest."""
        need(not filename, "The 'filename' parameter reads a file from the MCP server's filesystem, where yours are not. Pass the file contents via 'manifest' instead.")
        found = [one for had in Yaml(manifest or "").documents if had is not None for one in (dig(had, "items", default=[]) if dig(had, "kind") == "List" else [had])]
        need(found, "Either manifest or filename must be provided, and the manifest must hold an object")
        for one in found:
            kind, version = dig(one, "kind"), dig(one, "apiVersion")
            need(isinstance(kind, str) and version and isinstance(dig(one, "metadata", "name"), str), f"error: error validating data: a manifest is a map with apiVersion, kind and metadata.name, not {json.dumps(one)[:80]}")
            known = f"{kind} is in {KINDS[kind][0]}, and Nodes and Events are not made by a manifest" if kind in KINDS else f"the simulation has {', '.join(KINDS)}"
            need(version == dig(KINDS, kind, 0) and kind not in ("Event", "Node"), f"error: resource mapping not found: no matches for kind {json.dumps(kind)} in version {json.dumps(version)}: {known}")
        return found

    # The tools.

    def kubectl_get(self, resourceType, namespace, output, allNamespaces, context, name="", labelSelector="", fieldSelector="", sortBy=""):
        need(not name or not (labelSelector or fieldSelector) and (not allNamespaces or resourceType in KINDS["Event"][1]), "error: a resource cannot be retrieved by name across all namespaces, or with a selector")
        found = [self.one(resourceType, name, namespace, context)] if name else self.chosen(resourceType, namespace, allNamespaces, labelSelector, context)
        for part in filter(None, map(str.strip, fieldSelector.split(","))):
            asked = re.fullmatch(r"(metadata\.(?:name|namespace)|status\.phase|spec\.nodeName|type|reason|involvedObject\.(?:kind|name|namespace))(==?|!=)(.*)", part)
            need(asked, f"Error from server (BadRequest): field label not supported: {part!r}; use metadata.name, metadata.namespace, status.phase, spec.nodeName, or for events type, reason and involvedObject.name, with = or !=")
            found = [one for one in found if (str(dig(one, *asked[1].split("."), default="")) == asked[3]) != (asked[2] == "!=")]
        kinds = self.kinds(resourceType)
        if events := kinds == ["Event"]:
            found.sort(key=lambda one: str(dig(one, *(sortBy or "lastTimestamp").strip(".{}").split("."), default="")))
        shown = [self.shown(one) for one in found]
        whole = shown[0] if name else {"apiVersion": "v1", "kind": "List", "items": shown}
        if output == "yaml" or output == "json" and name:
            return written(whole) if output == "yaml" else json.dumps(whole, indent=4, ensure_ascii=False)
        if output == "json" and events:
            return {"events": [{key: one.get(key, 0) for key in ("type", "reason", "message", "involvedObject", "firstTimestamp", "lastTimestamp", "count")} for one in shown]}
        if output == "json":
            return {"items": [{"name": one["metadata"]["name"], "namespace": one["metadata"].get("namespace", ""), "kind": one["kind"], "status": self.status(one), "createdAt": one["metadata"]["creationTimestamp"]} for one in shown]}
        if not found:
            return "No resources found" + ("" if allNamespaces or not KINDS[kinds[0]][2] else f" in {namespace} namespace.")
        if output == "name":
            return "\n".join(map(ref, found))
        return "\n\n".join(self.table([({"NAMESPACE": one["metadata"].get("namespace")} if allNamespaces else {}) | ({} if kind == "Event" else {"NAME": ref(one) if len(kinds) > 1 else one["metadata"]["name"]}) | self.row(one)
                                       for one in found if one["kind"] == kind]) for kind in dict.fromkeys(one["kind"] for one in found))

    def kubectl_describe(self, resourceType, name, namespace, context, allNamespaces):
        need(not allNamespaces, "error: a resource cannot be retrieved by name across all namespaces")
        near, texts = [one for one in self.chosen(resourceType, namespace, False, "", context) if one["metadata"]["name"].startswith(name)], []
        for one in [had for had in near if had["metadata"]["name"] == name] or near or [self.one(resourceType, name, namespace, context)]:
            meta, rest = dict(self.shown(one)["metadata"]), {key: value for key, value in self.shown(one).items() if key not in ("apiVersion", "kind", "metadata")}
            head = {"name": meta.pop("name"), "namespace": meta.pop("namespace", None), "labels": meta.pop("labels", None), "annotations": {key: value for key, value in meta.pop("annotations", {}).items() if key != APPLIED}}
            lines = self.tree(head | {"apiVersion": one["apiVersion"], "kind": one["kind"], "metadata": meta} | rest)
            if one["kind"] == "Service" and (chosen := one["spec"].get("selector")):
                pods = [pod for pod in self.of("Pod", namespace) if chosen.items() <= pod["metadata"].get("labels", {}).items() and ready(pod)]
                ends = [f"{pod['status']['podIP']}:{port_of(pod['spec']['containers'], port['targetPort'])}" for port in one["spec"].get("ports", []) for pod in pods]
                lines.append(f"Endpoints:  {','.join(ends) or '<none>'}")
            said = [{"Type": had["type"], "Reason": had["reason"], "Age": self.age(had["lastTimestamp"]), "Message": had["message"]} for had in self.of("Event", head["namespace"])
                    if (had["involvedObject"]["kind"], had["involvedObject"]["name"]) == (one["kind"], head["name"])]
            texts.append("\n".join([*lines, "Events:" if said else "Events:  <none>", *(self.table(said).split("\n") if said else [])]))
        return "\n\n\n".join(texts)

    def kubectl_logs(self, resourceType, name, namespace, timestamps, previous, follow, context, container="", tail=None, since="", sinceTime="", labelSelector=""):
        need(not follow, "follow is not supported: it never exits and would block the server. Use tail or since instead")
        back = re.fullmatch(r"(?:(\d{1,5})h)?(?:(\d{1,7})m)?(?:(\d{1,9})s)?", since)
        need(back, f"Failed to get logs: error: invalid argument {json.dumps(since)} for --since: use a duration such as 5s, 2m, or 3h")
        need(re.fullmatch(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ)?", sinceTime), f"Failed to get logs: error: {sinceTime!r} is not a time such as 2026-02-01T09:00:00Z")
        start = sinceTime or stamp(self.now - timedelta(hours=int(back[1] or 0), minutes=int(back[2] or 0), seconds=int(back[3] or 0))) if since or sinceTime else ""
        def lines(pod: dict) -> str:
            """What kubectl logs gives of a pod, its first container unless one is named."""
            called, parts = pod["metadata"]["name"], pod["spec"]["containers"]
            part = next((one for one in parts if container in ("", one["name"])), None)
            need(part, f"error: container {container} is not valid for pod {called}; it has {', '.join(one['name'] for one in parts)}")
            one = next((had for had in pod["status"].get("containerStatuses", []) if had["name"] == part["name"]), None)
            if not one:
                return ""
            need(not previous or "lastState" in one, f'Error from server (BadRequest): previous terminated container "{part["name"]}" in pod "{called}" not found')
            why = dig(one, "state", "waiting", "reason")
            need(not why or "lastState" in one, f'Error from server (BadRequest): container "{part["name"]}" in pod "{called}" is waiting to start: {"trying and failing to pull image" if why == "ImagePullBackOff" else why}')
            image, ended = self.state["images"].get(image_name(part["image"]), {}), None if "running" in one["state"] else self.ending(pod, part)
            said = self.state["logs"].get(f"{namespace}/{called}/{part['name']}") or [{"at": pod["metadata"]["creationTimestamp"], "text": text} for text in [*image.get("log", []), *(ended[2] if ended else [])]]
            said = [one for one in said if stamp(moment(one["at"])) >= start]
            return "".join(f"{one['at'] + ' ' if timestamps else ''}{one['text']}\n" for one in said[0 if tail is None or not 0 <= tail < len(said) else len(said) - int(tail):])
        def several(selector: str) -> dict:
            found = {}
            for pod in self.chosen("pods", namespace, False, selector, ""):
                try:
                    found[pod["metadata"]["name"]] = lines(pod)
                except ToolError as error:
                    found[pod["metadata"]["name"]] = f"Error: {error}"
            return {"selector": selector, "namespace": namespace, "logs": found} if found else {"message": f'No pods found with label selector "{selector}" in namespace {namespace}'}
        one = self.one(resourceType, name, namespace, context)
        if resourceType == "cronjob":
            jobs = {job["metadata"]["name"]: several(f"job-name={job['metadata']['name']}").get("logs", {}) for job in self.owned(one, "Job")}
            return {"cronjob": name, "namespace": namespace, "jobs": jobs} if jobs else {"message": f"No jobs found for cronjob {name} in namespace {namespace}"}
        return {"name": name, "logs": lines(one)} if resourceType == "pod" else several(f"job-name={name}" if resourceType == "job" else ",".join(f"{key}={value}" for key, value in one["spec"]["selector"]["matchLabels"].items()))

    def kubectl_apply(self, namespace, dryRun, force, context, manifest=None, filename=None):
        self.kinds("all", context)
        said, before = [], copy.deepcopy(self.state["objects"])
        for one in self.manifest(manifest, filename):
            spaced, given = KINDS[one["kind"]][2], one["metadata"].get("namespace")
            need(not spaced or given in (None, namespace), f'Failed to apply manifest: error: the namespace from the provided object "{given}" does not match the namespace "{namespace}". You must pass \'--namespace={given}\' to perform this operation.')
            one = {key: value for key, value in one.items() if key != "status"} | {"metadata": {key: value for key, value in one["metadata"].items() if key not in SERVERS} | ({"namespace": namespace} if spaced else {})}
            self.sound(full(one))
            old = self.find(one["kind"], namespace if spaced else None, one["metadata"]["name"])
            new = merged(old, change(json.loads(dig(old, "metadata", "annotations", APPLIED, default="{}")), one), True)
            new["metadata"] = new["metadata"] | {"annotations": new["metadata"].get("annotations", {}) | {APPLIED: json.dumps(one, sort_keys=True, ensure_ascii=False)}}
            said.append(f"{ref(one)} {('configured' if old else 'created') if self.put(new, old, force) else 'unchanged'}{' (dry run)' if dryRun else ''}")
        self.state["objects"] = before if dryRun else self.state["objects"]
        self.settle()
        return "\n".join(said)

    def kubectl_delete(self, namespace, allNamespaces, force, context, resourceType="", name="", labelSelector="", manifest=None, filename=None, gracePeriodSeconds=None):
        need(not resourceType or name or labelSelector.strip(), "When using resourceType, either name or labelSelector must be provided")
        need(not (resourceType and name) or not labelSelector and not allNamespaces, "error: name cannot be provided when a selector is specified, or across all namespaces")
        found = ([self.one(one["kind"], one["metadata"]["name"], one["metadata"].get("namespace") or "default", context) for one in self.manifest(manifest, filename)] if manifest or filename or not resourceType
                 else [self.one(resourceType, name, namespace, context)] if name else self.chosen(resourceType, namespace, allNamespaces, labelSelector, context))
        for one in found:
            kind, called = one["kind"], one["metadata"]["name"]
            need(kind != "Event" and (kind != "Namespace" or called not in ("default", "kube-system", "kube-public", "kube-node-lease")) and (kind != "Node" or len(self.of("Node")) > 1),
                 f'Error from server (Forbidden): {KINDS[kind][1][0]} "{called}" is forbidden: this {kind.lower()} may not be deleted')
            if kind == "PersistentVolumeClaim":
                one["metadata"]["deletionTimestamp"] = stamp(self.now)
            elif one in self.state["objects"]:
                self.state["objects"].remove(one)
        self.settle()
        return "\n".join(f'{ref(one).partition("/")[0]} "{one["metadata"]["name"]}" {"force deleted" if force else "deleted"}' for one in found) or "No resources found"

    def kubectl_scale(self, name, replicas, namespace, resourceType, context):
        try:
            one = self.one(resourceType, name, namespace, context)
            need(one["kind"] in ("Deployment", "ReplicaSet", "StatefulSet") and 0 <= replicas <= MOST and replicas == int(replicas),
                 f"Failed to scale {resourceType}: error: it takes a deployment, replicaset or statefulset, and here a whole number of replicas from 0 to {MOST}")
        except ToolError as error:
            raise ToolError(json.dumps({"success": False, "message": str(error)}), flagged=False) from error
        one["spec"]["replicas"] = int(replicas)
        self.settle()
        return {"success": True, "message": f"Scaled {resourceType} {name} to {int(replicas)} replicas"}

    def kubectl_patch(self, resourceType, name, namespace, patchType, dryRun, context, patchData=None, patchFile=None):
        need(not patchFile and patchData is not None, "Pass the patch in 'patchData': 'patchFile' reads a file from the MCP server's filesystem, where yours are not.")
        need(patchType != "json" and isinstance(patchData, dict), "Failed to patch resource: the simulation has no JSON patch: pass an object, with patchType 'strategic' or 'merge'")
        old, before = self.one(resourceType, name, namespace, context), copy.deepcopy(self.state["objects"])
        new = merged(old, patchData, patchType == "strategic")
        need(old["kind"] != "Event" and all(dig(new, *path) == dig(old, *path) for path in (["apiVersion"], ["kind"], ["metadata", "name"], ["metadata", "namespace"])),
             "Failed to patch resource: Error from server (BadRequest): an event, and the apiVersion, kind, name and namespace of an object, cannot be changed")
        said = f"{ref(old)} patched{' (dry run)' if dryRun else ''}{'' if self.put(new, old) else ' (no change)'}"
        self.state["objects"] = before if dryRun else self.state["objects"]
        self.settle()
        return said

    def kubectl_rollout(self, subCommand, resourceType, name, namespace, watch, context, revision=None, toRevision=None, timeout=None):
        one = self.one(resourceType, name, namespace, context)
        spec, state, failed = one["spec"], one["status"], "Failed to execute rollout command: "
        if subCommand == "restart":
            notes = spec["template"].setdefault("metadata", {}).setdefault("annotations", {})
            notes[RESTARTED] = stamp(self.now + timedelta(seconds=notes.get(RESTARTED) == stamp(self.now)))  # another time than the last, though time stands still
            self.settle()
            return f"{ref(one)} restarted"
        if subCommand == "status":
            want, new, up = spec["replicas"], state.get("updatedReplicas", 0), state.get("readyReplicas", 0)
            need(dig(state, "conditions", 1, "reason") != "ProgressDeadlineExceeded", f'{failed}error: deployment "{name}" exceeded its progress deadline')
            left = f"{new} out of {want} new replicas have been updated" if new < want else f"{state['replicas'] - new} old replicas are pending termination" if state["replicas"] > new else f"{up} of {new} updated replicas are available"
            need(new == state["replicas"] == up == want, f'{failed}Waiting for {resourceType} "{name}" rollout to finish: {left}...\nerror: timed out waiting for the condition')
            return f'{resourceType} "{name}" successfully rolled out'
        need(resourceType == "deployment" and subCommand in ("history", "undo"), f"{failed}the simulation has status and restart, and for deployments history and undo, not {subCommand} for a {resourceType}")
        sets = {int(had["metadata"]["annotations"][REVISION]): had for had in self.owned(one, "ReplicaSet")}
        asked = revision if subCommand == "undo" else toRevision
        need(asked in sets if asked else subCommand == "history" or len(sets) > 1, f"{failed}error: unable to find {f'specified revision {asked}' if asked else 'an earlier revision'} in history; there are {', '.join(map(str, sorted(sets)))}")
        if subCommand == "history":
            return f"{ref(one)} with revision #{int(asked)}\n" + "\n".join(self.tree({"podTemplate": sets[asked]["spec"]["template"]})) if asked else f"{ref(one)}\n" + self.table([{"REVISION": number, "CHANGE-CAUSE": dig(sets[number], "metadata", "annotations", CAUSE)} for number in sorted(sets)])
        number = int(asked or sorted(sets)[-2])
        if number == max(sets):
            return f"{ref(one)} skipped rollback (current template already matches revision {number})"
        spec["template"] = copy.deepcopy(sets[number]["spec"]["template"])
        spec["template"]["metadata"]["labels"].pop(HASH, None)
        self.settle()
        return f"{ref(one)} rolled back"
