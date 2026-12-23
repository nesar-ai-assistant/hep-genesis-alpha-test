#!/bin/bash
set -eo pipefail

# NERSC's IRI launches this script as a Slurm step on EVERY node of a
# multi-node job (job 59687619: two copies, both wrote results.json and the
# shorter one left trailing bytes behind). Only task 0 runs the kernel; the
# kernel itself fans out with srun (--overlap: this step holds the nodes).
if [ "${SLURM_PROCID:-0}" != "0" ]; then exit 0; fi

module load python
# Facility MPI BEFORE the pack env is activated (its conda cc/mpiexec would
# shadow the Cray ones and its pkg-config breaks later module loads).
module load cray-mpich 2>/dev/null || true
HG_MPI=0

WORKDIR=/global/cfs/cdirs/m5240/nesar/IRI_NERSC_Trial/hep-genesis/jobs/sample_distribution_261223_024001
cd "$WORKDIR"

echo "=== hep-genesis-agent: sample_distribution_261223_024001 ==="
echo "Host: $(hostname)"
echo "Date: $(date)"
echo "Slurm job: ${SLURM_JOB_ID:-(none)}"

echo "No pip deps requested — using the module python as-is."

echo "Running runner.py..."
python runner.py
EXIT_CODE=$?

echo "Exit code: $EXIT_CODE"
echo "=== Done at $(date) ==="
exit $EXIT_CODE
