"""Write the Cloud Batch job spec of a hunt H-0029 pass: one task per sky region (see vsx_extract_job.py, vsx_audit_job.py).

    python3 infra/gcp/make_vsx_job.py NAME SCRIPT REGIONS_FILE N_REGIONS PARALLELISM CODE_DIR -- [task arguments]

REGIONS_FILE and CODE_DIR are relative to gs://oddsky-sky-br3c3-data/code/; the task arguments may use {root}.
Environment: H0029_MACHINE (default n2d-standard-4), H0029_LOCATION (default us-west1), H0029_CPU_MILLI (default 2000).
"""
import json
import os
import sys

name, script, regions, n, parallelism, code = sys.argv[1:7]
extra = " ".join(a for a in sys.argv[8:])
root = "/mnt/disks/oddsky"
cmd = ("set -euo pipefail; PIP_DISABLE_PIP_VERSION_CHECK=1 pip install -q --root-user-action=ignore --no-cache-dir "
       "numpy==2.* pandas==2.* pyarrow==21.* scipy==1.* astropy==7.* nifty-ls==1.* && export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 && "
       f"python -u {root}/code/{code}/{script} --regions-file {root}/code/{regions} --code-version {code} "
       + extra.replace("{root}", root)).strip()
job = {
  "taskGroups": [{
    "taskCount": int(n), "parallelism": int(parallelism),
    "taskSpec": {
      "runnables": [{"container": {"imageUri": "python:3.12-slim", "entrypoint": "/bin/bash", "commands": ["-c", cmd],
                                   "volumes": [f"{root}:{root}:rw"]}}],
      "volumes": [{"gcs": {"remotePath": "oddsky-sky-br3c3-data"}, "mountPath": root}],
      "computeResource": {"cpuMilli": int(os.environ.get("H0029_CPU_MILLI", 2000)), "memoryMib": 7168},
      "maxRetryCount": 3, "maxRunDuration": "43200s"}}],
  "allocationPolicy": {
    "instances": [{"policy": {"machineType": os.environ.get("H0029_MACHINE", "n2d-standard-4"), "provisioningModel": "SPOT",
                              "bootDisk": {"sizeGb": 50}}}],
    "location": {"allowedLocations": [f"regions/{os.environ.get('H0029_LOCATION', 'us-west1')}"]},
    "serviceAccount": {"email": "oddsky-batch@oddsky-sky-br3c3.iam.gserviceaccount.com"}},
  "logsPolicy": {"destination": "CLOUD_LOGGING"},
  "labels": {"app": "oddsky", "hunt": "h-0029"}}
json.dump(job, open(f"infra/gcp/{name}.json", "w"), indent=1)
print(name, "tasks", n, "parallelism", parallelism)
