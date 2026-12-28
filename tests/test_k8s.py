"""The Kubernetes example keeps its promises on paper. Only a test in a real cluster shows that they are enforced."""
import pathlib

import yaml

FILE = pathlib.Path(__file__).resolve().parent.parent / "agents/k8s/job.yaml"
DOCS = {(d["kind"], d["metadata"]["name"]): d for d in yaml.safe_load_all(FILE.read_text())}
PODS = [DOCS["Deployment", "gate"]["spec"]["template"]["spec"], DOCS["Pod", "worker"]["spec"]]


def test_everything_is_denied_first():
    assert DOCS["NetworkPolicy", "deny-everything"]["spec"] == {"podSelector": {}, "policyTypes": ["Ingress", "Egress"]}


def test_worker_reaches_only_the_gate():
    ways_out = [rule for (kind, _), d in DOCS.items() if kind == "NetworkPolicy"
                and d["spec"]["podSelector"].get("matchLabels") in (None, {"app": "worker"}) for rule in d["spec"].get("egress", [])]
    assert ways_out == [{"to": [{"podSelector": {"matchLabels": {"app": "gate"}}}], "ports": [{"protocol": "TCP", "port": 8899}]}]


def test_gate_cannot_reach_private_networks():
    blocks = [t["ipBlock"] for r in DOCS["NetworkPolicy", "gate"]["spec"]["egress"] for t in r["to"] if "ipBlock" in t]
    assert len(blocks) == 1 and {"10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "169.254.0.0/16"} <= set(blocks[0]["except"])


def test_pods_have_no_token_and_few_rights():
    assert DOCS["Namespace", "job-example"]["metadata"]["labels"]["pod-security.kubernetes.io/enforce"] == "restricted"
    for pod in PODS:
        assert pod["automountServiceAccountToken"] is False
        assert pod["securityContext"]["runAsNonRoot"] is True
        assert pod["securityContext"]["seccompProfile"] == {"type": "RuntimeDefault"}
        for c in pod["containers"]:
            assert c["securityContext"] == {"allowPrivilegeEscalation": False, "readOnlyRootFilesystem": True,
                                            "capabilities": {"drop": ["ALL"]}}
            assert not any("hostPath" in v for v in pod["volumes"])
