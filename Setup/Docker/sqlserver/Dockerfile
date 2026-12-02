FROM jupyter/base-notebook:x86_64-ubuntu-22.04

USER root

# install FreeTDS and dependencies
RUN apt-get update \
 && apt-get install unixodbc -y \
 && apt-get install unixodbc-dev -y \
 && apt-get install freetds-dev -y \
 && apt-get install freetds-bin -y \
 && apt-get install tdsodbc -y \
 && apt-get install --reinstall build-essential -y

RUN pip3 install --trusted-host pypi.python.org pyodbc==4.0.26 sqlalchemy==1.4.4

RUN pip3 install pandas==1.5.3 psycopg2-binary==2.9.5

RUN pip3 install ipython-sql==0.4.1

COPY odbcinst.ini /etc/odbcinst.ini
