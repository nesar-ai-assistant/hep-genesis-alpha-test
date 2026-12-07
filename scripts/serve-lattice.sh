#!/bin/bash
# Wrapper: launch lattice-mcp-server with its own venv
cd "$HOME/github-integration/lattice-mcp-server" || exit 1
export MPLBACKEND=Agg
exec .venv/bin/python -m mcp_server "$@"
