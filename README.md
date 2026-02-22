# Simple RAG Question Answerer
Application that answers questions for you based on the documents you provided
## Setup
Create a .env file in your root directory with the following environment variables
```
SECRET_KEY={SECRET_KEY}
ALGORITHM={HASHING_ALGORITHM}
ACCESS_TOKEN_EXPIRE_MINUTES={AMOUNT_IN_MINUTES}
OPENAI_API_KEY={OPENAI_API_KEY}
MLFLOW_TRACKING_URI=http:{MLFLOW_TRACKING_URI}
```
### MLflow setup
This app is loading models from MLflow model repository. In order to set it up locally you will need to create a folder _mlruns_ in the root of the application and file called _mlflow.db_:
```
mkdir mlruns
touch mlflow.db
```
After that you should start the mlflow-server using docker-compose:
```
docker compose up mlflow-server --build
```
The last part is logging the models in your MLflow model repository using the following scripts:
```
.\store_model_scripts_to_mlflow\store_prompt.py
.\store_model_scripts_to_mlflow\store_embedding_model.py
.\store_model_scripts_to_mlflow\store_spacy_ner_model.py
```
To access mlflow UI you can go to http://127.0.0.1:5000/ where you can access model repository and see tracked experiments
### Fast API setup
Set up FastAPI venv. Create new venv and activate it and install the needed requirements
```
python -m venv {fast_api_venv_name}
source {fast_api_venv_name}/bin/activate
pip install -r requirements.txt
```
To run the FastAPI locally app use the following command:
```angular2html
uvicorn app.main:app
```
and you can access the API at the following url http://127.0.0.1:8000,

http://127.0.0.1:8000/docs# for swagger UI.

**Note** for local purposes MLFLOW_TRACKING_URI should be 'http://localhost:5000'
### Streamlit setup
To run streamlit APP. You should create a separate venv for streamlit and install streamlit requirements
```
python -m venv {streamlit_venv_name}
source {streamlit_venv_name}/bin/activate
pip install -r frontend_streamlit/requirements.txt
```
To run the streamlit app use the following command
```
streamlit run frontend_streamlit/streamlit_app.py
```
The app will be availabe on the following url http://localhost:8501/

### Running the app with Docker compose
Fastest way to start the three services together is to use docker compose command
```
docker compose up
```
if you need to shut it down use
```
docker compose down
```
**Note** you should provide .env file with MLFLOW_TRACKING_URI=http://mlflow-server:5000
you may consider to have two separate .env files for local and docker compose purposes

## Task requests and responses

In order to accomplish this task I found a synthetically generated dataset on the internet. The dataset is stored in the _sample_data_ folder and it contains fake invoices. This solution can also work on real data and it is not limited to this dataset.

The Fast API app has only 4 endpoints and they are the following

1. /register takes "username" and "password" and stores it in the InMemoryRepository it returns status 201 on success
2. /token takes "username" and "password" and returns JWT token on success

in order to access the following endpoints user needs to be authenticated

3. /documents/upload takes a pdf file as an input and chunks it and stores it in the VectorDB
4. /ask takes "question" and "top_k" and returns an answer based on the documents that user has uploaded. It also retuns the NamedEntities that the model has identified

I suggest trying out the streamlit app where this endpoints are abstracted.

## Solution overview

I have created a simple RAG application that uses ChromaDB(inMemory) as the vector store and where each user has separate collection this way the user cannot access other user's uploaded PDF documents. For the PDF to text extraction I use PyPDF2, I choose this model because it performed the best in the quick experiment that I did. OCR extraction seems to me like a overkill especially since I use short synthetically generated data.
After each text is extract it is splited in chunks using Langchain's Recursive Spliter. For the data that I use it is not relevant because there is no text structure in the text that I extract from the synthetic invoices but I tought that this solution can be more generic. For the generation part I use the OpenAI api for output generation since it is the API which I'm most familiar. The system takes a question constructs the context from the 5 most relevant documents and returns an output. I have also implemented a NER model where I label entities that are extracted. Both Embedding model and NER model are used pretrained.
For model management I use MLflow, model registry for storing and loading the models and experiments for tracking the models where I track model input, output, latency. For rate limiting I use pyratelimiter to limit the requests one user can make to avoid malicious requests. Regarding the input sanitization I added just question length limit which seems to be sufficient. 