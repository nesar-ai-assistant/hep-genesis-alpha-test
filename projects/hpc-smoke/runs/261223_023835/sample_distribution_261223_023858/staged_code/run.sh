#!/bin/bash
source /etc/profile
# cray-python, not conda: every conda/* module in /soft/modulefiles currently
# fails to load on Polaris compute nodes (Lmod cannot resolve
# cray-hdf5-parallel/1.14.3.5 and gcc-native/14.2), leaving no python on PATH
# and killing the job with exit 127. cray-python/3.12.12 is in the default
# Cray PE module tree and takes the same wheels. Override with ALCF_PYTHON_MODULE.
module load cray-python
# Facility MPI BEFORE the pack env is activated (its conda cc/mpiexec would
# shadow the Cray ones); the PALS launcher is resolved now for the same reason.
module load cray-mpich 2>/dev/null || true
LAUNCHER=$(which -a mpiexec 2>/dev/null | grep -m1 -E "pals|/opt/cray" || command -v mpiexec || true)
HG_MPI=0

# Polaris compute nodes have no direct outbound route; pip must go through the
# ALCF proxy or every install fails with "Network is unreachable".
export http_proxy=http://proxy.alcf.anl.gov:3128
export https_proxy=http://proxy.alcf.anl.gov:3128
export no_proxy=localhost,127.0.0.1,.alcf.anl.gov

WORKDIR=/eagle/AuroraGPT/nramachandra/IRI_LCF_Trial/hep-genesis/jobs/sample_distribution_261223_023858
cd "$WORKDIR"

echo "=== hep-genesis-agent: sample_distribution_261223_023858 ==="
echo "Host: $(hostname)"
echo "Date: $(date)"
echo "PBS job: ${PBS_JOBID:-(none)}"

echo "No pip deps requested — using the module python as-is."

echo "Running runner.py..."
python runner.py
EXIT_CODE=$?

echo "Exit code: $EXIT_CODE"
echo "=== Done at $(date) ==="
exit $EXIT_CODE
