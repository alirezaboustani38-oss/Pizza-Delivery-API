Pipeleine for service tessting 
service_testing:
  stage: acceptance
  image: 
    name: $CI_REGISTRY_IMAGE/$DEVELOPMENT_CONTAINER_NAME:$DEVELOPMENT_CONTAINER_TAG
    entrypoint: [""]
  needs:
    - migrate_database_in_staging
  variables:
    variables:
    API_SERVER: zinn-fr1-blue.se-ss26.users.h-da.cloud
    API_PORT: 30080              'NodPod'
    GIT_DEPTH: 1
  script:
    - PYTHONPATH=. pytest --verbose --color=yes --junitxml=report_service_tests.xml tests/service/
  allow_failure: false
  rules:
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
    - if: $CI_COMMIT_REF_NAME == $CI_DEFAULT_BRANCH    
    - if: $CI_PIPELINE_SOURCE == "schedule"         
      when: never

 


# Edit
# Tools used in the project
The following lists the tools and frameworks, that are used in the project. 
- [Docker](https://docs.docker.com/get-started/overview/)    
   Docker is an open platform for developing, shipping, and running applications. Docker enables you to separate your applications from your infrastructure so you can deliver software quickly. With Docker, you can manage your infrastructure in the same ways you manage your applications. By taking advantage of Docker's methodologies for shipping, testing, and deploying code, you can significantly reduce the delay between writing code and running it in production.
- ist eine offene Plattform, mit der Applications entwickelt, verpackt und ausgeführt werden können
es findet eine entkopplung von der Infrastruktur statt
Applications laufen dann in einem Container -> isolierte Umgebung
die Container sind unabhänig vo host system und funktionieren identisch
mehrere container können parallel auf einem system laufen 
supports SDLC 
CI/CD Prozesse 
basiert auf Client-Server-Architektur
Docker-client kommuniziert über eine API mit docker daemon der container erstellt und verwaltet 
docker objekte sind images werden über dockerfiles erstellt
- [Kubernetes](https://kubernetes.io/docs/concepts/overview/)
- verwaltung von containierisierten anwendungen 
automatisiert bereitstellung skallieren 
anwendungen laufen durch kubernetes stabil, weil es container automatisch neu startet ersetzt oder skaliert (self healing) hält den gewünschten zustand der anwenung am laufen 
Kubernetes verteilt Container intelligent auf verfügbare Rechner (Nodes), basierend auf Ressourcen wie CPU und RAM (sogenanntes „Bin Packing“), um Hardware optimal auszunutzen
Kubernetes ist kein vollständiges PaaS-System und stellt keine fertigen Anwendungen (z. B. Datenbanken) bereit. Stattdessen bietet es flexible Bausteine, um eigene skalierbare Plattformen für unterschiedlichste Workloads aufzubauen

- [FastAPI](https://fastapi.tiangolo.com/tutorial/)
- Webbasiertes Framework für python damit kann man API Schnittstellen erstellen 
zur erstellung von REST API 
- [SQLAlchemy](https://docs.sqlalchemy.org/en/20/orm/quickstart.html)
- in Python-Toolkit und ORM (Object Relational Mapper), mit dem man Datenbanken über Python-Code statt rohem SQL ansprechen kannst.
ORM-Funktion: man arbeitest mit Python-Klassen und Objekten, die Tabellen und Datensätze repräsentieren, statt direkt SQL-Queries zu schreiben.
Flexibilität: Unterstützt sowohl ORM (hoch abstrakt) als auch Core (direkte SQL-Abfragen), je nach Bedarf.

- [FastAPI with SQLAlchemy](https://fastapi.tiangolo.com/tutorial/sql-databases/)
- FastAPI stellt die REST API bereit
SQLAlchemy verwaltet Datenbank & Tabellen
Beim Start werden Tabellen erstellt
Endpunkte nutzen Sessions, um Daten zu verarbeiten
- [Alembic](https://alembic.sqlalchemy.org/en/latest/tutorial.html)
- Alembic provides for the creation, management, and invocation of change management scripts for a relational database, using SQLAlchemy as the underlying engine.
Usage of Alembic starts with creation of the Migration Environment. This is a directory of scripts that is specific to a particular application. The migration environment is created just once, and is then maintained along with the application’s source code itself. The environment is created using the init command of Alembic, and is then customizable to suit the specific needs of the application.

- [Swagger UI](https://swagger.io/tools/swagger-ui/)
- Write and visualize new API definitions or import your existing OAS definitions into Swagger Studio to generate an interactive UI, fully-hosted in the cloud. Swagger Studio has interactivity built-in, and let’s you securely provide access to your API documentation for internal developers or external consumers.
Eine grafische Oberfläche für REST APIs, die auf der OpenAPI-Spezifikation basiert.
- [Ruff](https://github.com/astral-sh/ruff)
An extremely fast Python linter and code formatter, written in Rust.
- Fromatiert und korrigiert automatisch
- COde-Konsistenz zu gewährleisten 
# GitLab CI/CD

The following is a collection of short hints on how to do the most essential things in a GitLab CI/CD pipeline:
 -test
- How to delay a job until another job is done: 
- keyword needs (and then name of the other job that has to be done first )

- How to change the image used in a task: 
- keyword image: python:latest
- his tells GitLab to run the job inside a Docker container with Python installed
    
- How do you start a task manually:
- keyword when: manual
- a play button will appear in the pipeline

- The Script part of the config file - what is it good for?
- The script: section contains the commands that the job should execute.
- GitLab executes these commands step by step inside the job environment.

- If I want a task to run for every branch I put it into the stage ??
No.
- 
A stage only defines the execution order of jobs.
To run a job for every branch, you normally do not restrict it with rules or conditions.

- If I want a task to run for every merge request I put it into the stage ??
- No.
You use rules: or only: for this.
- rules:
  - if: $CI_PIPELINE_SOURCE == "merge_request_event"

- If I want a task to run for every commit to the main branch I put it into the stage ??
- No.
Again, stages are only for ordering.
Use branch rules instead.

# Ruff

- What is the purpose of ruff?
- Ruff is a Python linting and code-checking tool.
It automatically analyzes Python code for problems and style issues.

- What types of problems does it detect
- Ruff can detect:

Syntax errors
Unused imports
Undefined variables
Formatting issues
Code style violations
Potential bugs
Bad programming practices

- Why should you use a tool like ruff in a serious project?
- Fewer bugs
Cleaner code
Consistent coding style
Faster code reviews
Better maintainability
Early detection of mistakes before runtime

## Run ruff on your local Computer

  It is very annoying (and takes a lot of time) to wait for the pipeline to check the syntax 
  of your code. To speed it up, you may run it locally like this:

### Configure PyCharm (only once)
- find out the name of your docker container containing ruff. Open the tab *services* in PyCharm and look at the container in the service called *web*. The the name should contain the string *1337_pizza_web_dev*.  
- select _Settings->Tools->External Tools_ 
- select the +-sign (new Tool)
- enter Name: *ruff-docker*
- enter Program: *docker*
- enter Arguments (replace the first parameter with the name of your container): 
    *exec -i NAMEOFYOURCONTAINER ruff check --exclude /opt/project/app/api/database/migrations/ /opt/project/app/api/ /opt/project/tests/*
- enter Working Directory: *\$ProjectFileDir\$*

If you like it convenient: Add a button for ruff to your toolbar!
- right click into the taskbar (e.g. on one of the git icons) and select *Customize ToolBar*
- select the +-sign and Add Action
- select External Tools->ruff-docker

### Run ruff on your project
  - Remember! You will always need to run the docker container called *1337_pizza_web_dev* of your project, to do this! 
    So start the docker container(s) locally by running your project
  - Now you may run ruff 
      - by clicking on the new icon in your toolbar or 
      - by selecting from the menu: Tools->External Tools->ruff-docker 

# GrayLog

- What is the purpose of GrayLog?
Graylog dient dazu, Logdaten aus vielen Systemen zentral zu sammeln, zu normalisieren, zu durchsuchen, auszuwerten und oft auch in Dashboards sichtbar zu machen. Es hilft vor allem bei Fehlersuche, Monitoring, Security-Analyse und beim Erkennen von Problemen in komplexen IT-Umgebungen

- What logging levels are available?
0 = Emergency
- System is unusable

1 = Alert
- Immediate action required

2 = Critical
- Critical condition

3 = Error
- Error occurred

4 = Warning
- Warning message

5 = Notice
- Normal but important event

6 = Informational
- General information

7 = Debug
- Detailed debugging information

- What is the default logging level?
Es gibt keins, dass ist Anwendungsabhängig

- Give 3-4 examples for logging commands in Python:
  ```python
import logging

logging.basicConfig(level=logging.WARNING)

logging.debug("Debug-Information für die Fehlersuche")
logging.info("Anwendung wurde erfolgreich gestartet")
logging.warning("Speicherplatz wird knapp")
logging.error("Datei konnte nicht geladen werden")
  ```

# SonarQube

link zur Sonarqube : http://zinn-fr1-blue.se-ss26.users.h-da.cloud:30184/
Sonarqube Username bUK2KaxCOxd8 + Sonarqube Password 8FofgqO_E9kv

sonarqube-check:
  stage: commit
  image: 
    name: sonarsource/sonar-scanner-cli:latest
    entrypoint: [""]
  variables:
    SONAR_USER_HOME: "${CI_PROJECT_DIR}/.sonar"
    GIT_DEPTH: "0"
  cache:
    key: "${CI_JOB_NAME}"
    paths:
      - .sonar/cache
  script: 
    - sonar-scanner
  allow_failure: true
  rules:
    - if: $CI_COMMIT_BRANCH
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
    - if: $CI_PIPELINE_SOURCE == "schedule"
      when: never

- What is the purpose of SonarQube?
SonarQube dient der statischen Codeanalyse und der Bewertung der technischen Qualität von Quellcode. Es hilft Teams dabei, Fehler, Sicherheitsprobleme, duplizierten Code, hohe Komplexität und Verstöße gegen Coding-Standards früh zu erkennen und zentral sichtbar zu machen.

- What is the purpose of the quality rules of SonarQube?
Die Quality Rules legen fest, wonach SonarQube im Code sucht. Sie definieren konkrete Prüfregeln, zum Beispiel zu Komplexität, potenziellen Fehlern, Sicherheitslücken, Code-Duplizierung, Testabdeckung oder zur Einhaltung von Coding-Richtlinien.

Ihr Zweck ist also, Qualitätsanforderungen in überprüfbare Einzelregeln zu übersetzen. So wird Code nicht nur allgemein bewertet, sondern gezielt auf bestimmte Schwachstellen und Standards geprüft.

- What is the purpose of the quality gates of SonarQube?
Quality Gates legen fest, ob ein Projekt die definierten Qualitätsanforderungen insgesamt erfüllt. Sie arbeiten mit Grenzwerten für Metriken wie zum Beispiel Code Coverage, Security Rating oder andere Qualitätskennzahlen.

Ihr Zweck ist es, eine klare Freigabe- oder Sperrlogik zu schaffen, etwa für Builds oder Deployments in einer CI/CD-Pipeline


## Run SonarLint on your local Computer

It is very annoying (and takes a lot of time) to wait for the pipeline to run SonarQube. 
To speed it up, you may first run the linting part of SonarQube (SonarLint) locally like this:

### Configure PyCharm for SonarLint (only once)

- Open *Settings->Plugins*
- Choose *MarketPlace*
- Search for *SonarLint* and install the PlugIn

### Run SonarLint

- In the project view (usually to the left) you can run the SonarLint analysis by a right click on a file or a folder. 
  You will find the entry at the very bottom of the menu.
- To run it on all source code of your project select the folder called *app*

# VPN

The servers providing Graylog, SonarQube and your APIs are hidden behind the firewall of Hochschule Darmstadt.
From outside the university it can only be accessed when using a VPN.
https://its.h-da.io/stvpn-docs/de/ 

