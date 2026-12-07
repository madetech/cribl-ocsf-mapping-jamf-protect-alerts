#!/usr/bin/env bash
# Runs inside the Cribl container as CRIBL_BEFORE_START_CMD_1 (see docker-compose.yml), before Cribl starts.
#
# Sets the number of worker processes to 2. The Cribl default (count -2) starts one worker per CPU
# minus 2, and every worker loads every pipeline of every installed pack, with one pipeline instance
# per Chain. On a 10-CPU computer the default starts 8 workers. With the Telemetry V2 pack (85 event
# pipelines) the 8 workers used 6.9 GiB of a 7.65 GiB Docker memory limit, and the kernel stopped a
# worker with SIGKILL during a pack install (POST /packs returned HTTP 500 "worker disconnected").
# The pack tests run each preview on one worker, so 2 workers are sufficient.
#
# The file is local configuration: Cribl merges it over default/cribl/cribl.yml. The container has
# no volume, so the file exists only in this container.
set -eu
mkdir -p /opt/cribl/local/cribl
cat > /opt/cribl/local/cribl/cribl.yml <<'YAML'
workers:
  count: 2
  minimum: 2
  memory: 2048
YAML
echo "cribl_before_start: worker processes set to 2"
