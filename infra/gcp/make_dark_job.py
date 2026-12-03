"""Write the Cloud Batch job spec of a Gaia DR4 "dark" pass (hunt H-0028): one task per sky region.

    python3 infra/gcp/make_dark_job.py NAME REGIONS_FILE N_REGIONS PARALLELISM RUN CODE_DIR [extra task arguments]

REGIONS_FILE and CODE_DIR are relative to gs://oddsky-sky-br3c3-data/code/. A task streams its region's files from
ESA's CDN to the boot disk one at a time, so the disk only has to hold two files. Parallelism is the number of
regions read at once, and with one file in flight per task it is also the number of connections open to ESA.
"""
import json
import sys

name, regions, n, parallelism, run, code = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5], sys.argv[6]
extra = " ".join(sys.argv[7:])
root = "/mnt/disks/oddsky"
cmd = ("set -euo pipefail; PIP_DISABLE_PIP_VERSION_CHECK=1 pip install -q --root-user-action=ignore --no-cache-dir "
       "numpy==2.* pandas==2.* pyarrow==21.* && "
       f"python -u {root}/code/{code}/gaia_dark_job.py --out {root}/runs/{run} --manifests {root}/code/{code} "
       f"--regions-file {root}/code/{regions} --code-version {code} {extra}").strip()
job = {
  "taskGroups": [{
    "taskCount": n, "parallelism": parallelism,
    "taskSpec": {
      "runnables": [{"container": {"imageUri": "python:3.12-slim", "entrypoint": "/bin/bash", "commands": ["-c", cmd],
                                   "volumes": [f"{root}:{root}:rw"]}}],
      "volumes": [{"gcs": {"remotePath": "oddsky-sky-br3c3-data"}, "mountPath": root}],
      "computeResource": {"cpuMilli": 2000, "memoryMib": 7168},
      "maxRetryCount": 3, "maxRunDuration": "43200s"}}],
  "allocationPolicy": {
    "instances": [{"policy": {"machineType": "n2d-standard-4", "provisioningModel": "SPOT",
                              "bootDisk": {"sizeGb": 30}}}],
    "location": {"allowedLocations": ["regions/us-west1"]},
    "serviceAccount": {"email": "oddsky-batch@oddsky-sky-br3c3.iam.gserviceaccount.com"}},
  "logsPolicy": {"destination": "CLOUD_LOGGING"},
  "labels": {"app": "oddsky", "hunt": "h-0028"}}
json.dump(job, open(f"infra/gcp/{name}.json", "w"), indent=1)
print(name, "tasks", n, "parallelism", parallelism)
