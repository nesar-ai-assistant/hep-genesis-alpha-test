#!/bin/bash
# Wrapper: launch bbn-mcp-server with its own venv
cd "$HOME/github-integration/bbn-mcp-server" || exit 1
export MPLBACKEND=Agg
exec .venv/bin/python -m mcp_server "$@"
