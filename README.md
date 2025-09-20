# resume-refactor-mark3
The is a more comprehensive resume tool that uses templates throughout.

It uses python on the backend with fast api. It uses Svelte on the front end for simplicity.

The overall design architecture goes like this.  A user comes to a website and uploads their resume.  The system contains a comprehensive resume structured json object.  A call to the claude sonnet 3.7 interprets the user's resume into this standard structure.  The user should be able to store multiple resumes here. There needs to be a folder called json_structures that holds all of the templates that we will use. There needs to be a prompts folder that contains the prompts for the llm calls.  The system will use a Neo4j database on the backend.  There needs to be a config directory that holds the environment information like the hostnames and passwords etc in a json structure.

In the same way the user can upload a job description.  The system will also contain a comprehensive job description json object to provide a standard way to store this information in the system. 

There will be a prompt that tells the system how to compare the users currently selected resume to the currently selected job description.

We will need to create a new neo4j database instance in the a docker container on the local machine.  This needs to be community edition with apoc libraries enabled.  Setup the hostname and passwords needed and store them in the config.json file.
