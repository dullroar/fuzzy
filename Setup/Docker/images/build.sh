#!/bin/bash -v
set -e # stop on first error

docker build -t kastl/fuzzy-postgres:latest -f ./Dockerfile.postgres ../postgres
docker push kastl/fuzzy-postgres:latest

docker build -t kastl/fuzzy-sqlserver:latest -f ./Dockerfile.sqlserver ../sqlserver
docker push kastl/fuzzy-sqlserver:latest

docker build -t kastl/fuzzy-jupyter-postgres:latest -f ./Dockerfile.jupyter-postgres ../postgres
docker push kastl/fuzzy-jupyter-postgres:latest

docker build -t kastl/fuzzy-jupyter-sqlserver:latest -f ./Dockerfile.jupyter-sqlserver ../sqlserver
docker push kastl/fuzzy-jupyter-sqlserver:latest
