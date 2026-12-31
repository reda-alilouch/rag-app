rag application

# Requirements
- Python 3.12+

# Installation
1. Clone the repository:
   ```bash
   git clone <repository_url>
   cd rag-app
   ```
2. Create a virtual environment:
   ```bash
   miniconda create -n rag-app python=3.12
   conda activate rag-app
   ```
3. Install the required packages:
   ```bash
   pip install -r requirements.txt
   ```
4. Set up environment variables:
   - Create a `.env` file in the root directory and add the following:
     ```bash
     cp .env.example .env
     ```
5. Run the application:
   ```bash
   uvicorn main:app --reload
   ```
6. Run Docker file:
   ```bash
   docker compose up --build
   ```
7. Execute MongoDB:
rag application

# Requirements
- Python 3.12+

# Installation
1. Clone the repository:
   ```bash
   git clone <repository_url>
   cd rag-app
   ```
2. Create a virtual environment:
   ```bash
   miniconda create -n rag-app python=3.12
   conda activate rag-app
   ```
3. Install the required packages:
   ```bash
   pip install -r requirements.txt
   ```
4. Set up environment variables:
   - Create a `.env` file in the root directory and add the following:
     ```bash
     cp .env.example .env
     ```
5. Run the application:
   ```bash
   uvicorn main:app --reload --reload-dir src
   ```
6. Run Docker file:
   ```bash
   docker exec -it mongodb mongosh -u reda -p --authenticationDatabase admin
   ```
7. Run Alembic Migrations
   ```bash
   alembic init alembic
   cp alembic.ini.example alembic.ini 
   alembic revision --autogenerate -m "initiale commit"
   alembic upgrade head
   ```