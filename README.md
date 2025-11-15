# airflow-fakestore-etl# 🛠️ Airflow ETL Pipeline: FakeStore API to Snowflake

This project demonstrates a production-grade ETL pipeline using **Apache Airflow**, **Docker**, and **Snowflake**. It extracts product data from the [FakeStore API](https://fakestoreapi.com/), transforms it using Python, and loads it into a Snowflake data warehouse.

## 🚀 Tech Stack

- **Apache Airflow** (orchestrator)
- **Docker Compose** (containerized deployment)
- **Python** (ETL logic)
- **Snowflake** (data warehouse)
- **PowerShell** (workflow automation)

## 📦 Project Structure
## 📈 DAG Overview

The DAG runs daily and performs the following steps:

1. **Extract**: Pulls product data from FakeStore API
2. **Transform**: Cleans and flattens JSON into tabular format
3. **Load**: Inserts data into Snowflake using Python connector

## 🧪 How to Run Locally

```bash
# Start Airflow
docker-compose up

# Access Airflow UI
http://localhost:8080

# Trigger the DAG manually or wait for schedule
