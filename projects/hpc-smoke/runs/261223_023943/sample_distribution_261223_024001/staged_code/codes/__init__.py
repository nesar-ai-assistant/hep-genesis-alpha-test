"""Namespace stub used for remote dispatch.

Replaces the pack's __init__.py, whose eager re-exports may pull in heavy or
plotting-only dependencies. Remote jobs import submodules directly
(``<pack>.<module>``), so no re-exports are needed here and the compute node
stays free of deps the computation does not use.
"""
