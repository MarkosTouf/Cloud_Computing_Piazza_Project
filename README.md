
**PIAZZA PROJECT README:**

The Piazza Project application is an application where an API takes posts as well as reactions and comments on those posts by users. Posts can have title and body. And posts are segregated by topic.


**Folder and File Structure:**

```text
Cloud_Computing_Piazza_Project/
├── README.md
├── requirements.txt
├── .gitignore
├── development-log.md
├── app_piazza/
│   ├── main.py
│   ├── endpoints/
│   │   ├── router_auth.py
│   │   ├── router_posts.py
│   │   ├── router_topics.py
│   │   └── router_health.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── security.py
│   └── business_rules.py
└── tests/
    ├── unit/
    └── api/

```

The repository with the name Cloud_Computing_Piazza_Project has:

- a **readme** file: It is this current file which provides user information related to project.
- a **development log** file: Provides information on development process followed through project. 

- **requirements.txt**: File which holds the pre-requisite required python packages to run the application.

- **.gitignore**: File in reposiory which ensures that files that should not be pushed to the repository are not added on git. Such files are ones that we dont want data of any developer to be on git:
    the venv virtual environment folder ( .venv/ )
    *.db database files holding data -- this is for when we create them

- **"app_piazza" folder**: Holds the folders and files related to the running of the actual application.

    Within this folder are created different files for different functionalities of the application:

    - **main.py**: 
        This is the file calling fastapi and calling uvicorn web server to run the fastapi object.
        It calls the root endpoint.
        It will also integrate the various routers api endpoint calls and other application components together.

    - **endpoints subfolder**: organizes 4 router endpoint files corresponding to different types of endpoints:

        - router_auth: api endpoints related to authentication.
        - router_posts: api endpoints related to requests on posts.
        - router_topics: api endpoints related to topics of posts.
        - router_health: api endpoints related to server health check.


    - **schemas.py**: File holds the pydantic schema validations of api requests.

    - **security.py**: File holds code related to registration, login, password validation and hashing and JWT authorisation.

    - **business_rules.py**: File includes code related to business application logic, expected behaviour, and constraints.

    - **database.py**: File includes logic on connection to SQLite database 

    - **models.py**: File which includes logic on data table schemas and data organisation in database via SQLAlchemy.

- **"tests" folder**:
    - **"unit" subfolder**: Holds unit-tests on the application.
        Unit tests
    - **"api" subfolder**: Holds API-tests on the application.
        API tests














