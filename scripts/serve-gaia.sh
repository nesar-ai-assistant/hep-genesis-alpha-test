#!/bin/bash
# Wrapper: launch gaia-mcp-server with its own venv
cd "$HOME/github-integration/gaia-mcp-server" || exit 1
export MPLBACKEND=Agg
exec .venv/bin/python -m mcp_server "$@"
