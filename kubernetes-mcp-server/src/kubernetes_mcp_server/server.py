from fastmcp import FastMCP
from kubernetes import client, config

# Load kubeconfig from the playground machine
config.load_kube_config()

mcp = FastMCP("K8s Manager")

# Kubernetes API clients
v1 = client.CoreV1Api()
apps_v1 = client.AppsV1Api()


@mcp.tool
def list_pods(namespace: str = "default") -> str:
    """List all pods in a namespace"""
    pods = v1.list_namespaced_pod(namespace)
    lines = []
    for pod in pods.items:
        status = pod.status.phase
        lines.append(f"{pod.metadata.name}  |  {status}")
    return "\n".join(lines) if lines else "No pods found."


@mcp.tool
def list_namespaces() -> str:
    """List all namespaces in the cluster"""
    ns_list = v1.list_namespace()
    return "\n".join(ns.metadata.name for ns in ns_list.items)


@mcp.tool
def list_deployments(namespace: str = "default") -> str:
    """List all deployments in a namespace"""
    deps = apps_v1.list_namespaced_deployment(namespace)
    lines = []
    for d in deps.items:
        ready = d.status.ready_replicas or 0
        desired = d.spec.replicas or 0
        lines.append(f"{d.metadata.name}  |  {ready}/{desired} ready")
    return "\n".join(lines) if lines else "No deployments found."


@mcp.tool
def get_pod_logs(pod_name: str, namespace: str = "default", tail_lines: int = 50) -> str:
    """Get recent logs from a pod"""
    try:
        logs = v1.read_namespaced_pod_log(
            name=pod_name,
            namespace=namespace,
            tail_lines=tail_lines
        )
        return logs if logs else "No logs available."
    except client.exceptions.ApiException as e:
        return f"Error: {e.reason}"


@mcp.tool
def describe_pod(pod_name: str, namespace: str = "default") -> str:
    """Get detailed info about a specific pod"""
    try:
        pod = v1.read_namespaced_pod(name=pod_name, namespace=namespace)
        containers = ", ".join(c.name for c in pod.spec.containers)
        return (
            f"Name: {pod.metadata.name}\n"
            f"Namespace: {pod.metadata.namespace}\n"
            f"Status: {pod.status.phase}\n"
            f"Node: {pod.spec.node_name}\n"
            f"IP: {pod.status.pod_ip}\n"
            f"Containers: {containers}\n"
            f"Created: {pod.metadata.creation_timestamp}"
        )
    except client.exceptions.ApiException as e:
        return f"Error: {e.reason}"


@mcp.tool
def list_services(namespace: str = "default") -> str:
    """List all services in a namespace"""
    svcs = v1.list_namespaced_service(namespace)
    lines = []
    for s in svcs.items:
        svc_type = s.spec.type
        ports = ", ".join(f"{p.port}/{p.protocol}" for p in (s.spec.ports or []))
        lines.append(f"{s.metadata.name}  |  {svc_type}  |  {ports}")
    return "\n".join(lines) if lines else "No services found."


@mcp.tool
def scale_deployment(name: str, replicas: int, namespace: str = "default") -> str:
    """Scale a deployment to a specific number of replicas"""
    try:
        body = {"spec": {"replicas": replicas}}
        apps_v1.patch_namespaced_deployment_scale(
            name=name, namespace=namespace, body=body
        )
        return f"Scaled {name} to {replicas} replicas."
    except client.exceptions.ApiException as e:
        return f"Error: {e.reason}"


@mcp.tool
def get_events(namespace: str = "default") -> str:
    """Get recent events in a namespace (useful for debugging)"""
    events = v1.list_namespaced_event(namespace)
    lines = []
    for e in sorted(events.items, key=lambda x: x.last_timestamp or x.event_time or "", reverse=True)[:20]:
        lines.append(f"{e.reason}  |  {e.involved_object.name}  |  {e.message}")
    return "\n".join(lines) if lines else "No events found."


/* necessary for my solution to run */
if __name__ == "__main__":
    mcp.run(transport="http", host="0.0.0.0", port=8000)