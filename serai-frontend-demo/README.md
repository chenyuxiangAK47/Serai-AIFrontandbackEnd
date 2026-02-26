# Serai AI – Frontend & Backend Integration Test

## Overview

This repository is provided for backend integration testing purposes.

The objective of this task is to implement a backend service that connects to the existing frontend demo and enables end-to-end functionality.

This test focuses on:

- API design
- System structure
- Code clarity
- Error handling
- Integration capability

It is not intended to evaluate advanced AI research or model optimization.

---

## Task Objective

Implement a backend service that exposes the required API endpoints and enables the frontend demo to function correctly.

The frontend will send structured input and expects structured JSON output.

---

## Required API Endpoints

### 1. Health Check


## How to use
- cd into project, create a python environment and activate
```
python3 -m venv venv
source venv/bin/activate 
```

- Download dependencies by 
```
pip install -r requirements.txt
```

- Create a .env file and add your API Key
```
touch .env

//Open .env and add
OPENROUTER_API_KEY=xxx 
```

- Local Testing
```
python application.py  

You should see
 * Serving Flask app 'app'
 * Debug mode: on
WARNING: This is a development server. Do not use it in a production deployment. Use a production WSGI server instead.
 * Running on http://127.0.0.1:5000
Press CTRL+C to quit
 * Restarting with stat
 * Debugger is active!
 * Debugger PIN: 130-866-602
```

- Deploy Your Change
You should do this after you update the code, even after you update API Key or model
```
git add .
git commit -m "Your commit Info"
eb deploy
```

- Validate your deployment on AWS account, in ElasticBeanstalk tool

- Some tech details:
```
Main tech: Flask + AWS ElasticBeanstalk + ChatGPT API
generator.py -> the py to call openAI API. You can change the model type here if needed. Now it's 4o-mini
prompt_regular.py -> the prompt library we use to call ChatGPT, if you are not satisfied with the current report, update this
prompt.py -> legacy prompt library, you can ignore
