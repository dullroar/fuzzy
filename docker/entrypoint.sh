#!/bin/sh
# Container entry point. Run me when: never by hand; the image runs it at every container start.
#
# Copies /opt/fuzzy (the repository: baked in, or mounted read-only) to the writable folder
# /work/fuzzy when it is not there yet, then runs the command from /work/fuzzy.
set -eu
if [ ! -d /work/fuzzy ]; then
    fuzzy-reset --quiet
fi
cd /work/fuzzy
exec "$@"
