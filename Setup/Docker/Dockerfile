FROM jupyter/scipy-notebook:latest

USER root

RUN apt-get update

RUN apt-get install --yes curl gnupg

RUN curl https://packages.microsoft.com/keys/microsoft.asc | apt-key add -

RUN curl https://packages.microsoft.com/config/debian/11/prod.list > /etc/apt/sources.list.d/mssql-release.list

RUN apt-get install --yes postgresql-client-common unixodbc-dev

RUN conda install pandas psycopg2-binary ipython-sql pyodbc sqlalchemy

#RUN ACCEPT_EULA=Y apt-get install -y msodbcsql18 mssql-tools18

#RUN echo 'export PATH="$PATH:/opt/mssql-tools18/bin"' >> ~/.bashrc

#RUN source ~/.bashrc

USER $NB_UID

