# Kubernetes MCP Server (Python)

A lightweight Model Context Protocol (MCP) server that exposes read-only Kubernetes tools over `stdio`.

## Features

- List kubeconfig contexts
- List namespaces
- List pods in a namespace
- Fetch pod logs

## Requirements

- Python 3.10+
- Access to a Kubernetes cluster (`~/.kube/config` or in-cluster auth)

## Install

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Run

```bash
kubernetes-mcp-server
```

## Available MCP tools

- `list_contexts()`
- `list_namespaces(context: Optional[str])`
- `list_pods(namespace: str = "default", context: Optional[str] = None, label_selector: Optional[str] = None)`
- `get_pod_logs(pod_name: str, namespace: str = "default", context: Optional[str] = None, container: Optional[str] = None, tail_lines: int = 200)`

## Cursor MCP config example

Add a server entry in your Cursor MCP configuration that points to:

- Command: `kubernetes-mcp-server`

If you use a virtual environment, make sure Cursor resolves the same Python environment where this package is installed.
