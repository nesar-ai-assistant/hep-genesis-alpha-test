#!/bin/bash
# Wrapper: launch spectra-mcp-server with its own venv
cd "$HOME/github-integration/spectra-mcp-server" || exit 1
export MPLBACKEND=Agg
exec .venv/bin/python -m mcp_server "$@"
