import os
import uvicorn


from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query
from schemas import AssistRequest, Incident
from log_manager import LogManager
from incident_agent import IncidentAgent
from database_manager import DatabaseManager

load_dotenv()

app = FastAPI()
db_manager = DatabaseManager()
incident_agent = IncidentAgent(tools={"search": db_manager.search_incidents})
log_manager = LogManager()

db_manager.create_table()


@app.post("/ingest")
def ingest(body: list[Incident]):
    correlation_id = log_manager.get_correlation_id()
    incidents = [incident.model_dump() for incident in body]

    log_manager.log(correlation_id, f"ingest input: {len(incidents)} incidents received")

    result = db_manager.insert_incidents(incidents)
    result["correlation_id"] = correlation_id

    log_manager.log(correlation_id, f"ingest output: {result}")

    return result


@app.get("/search")
def search(
    q: str | None = None,
    environment: list[str] = Query([]),
    service: list[str] = Query([]),
    severity: list[str] = Query([]),
    tags: list[str] = Query([]),
):
    correlation_id = log_manager.get_correlation_id()

    log_manager.log(
        correlation_id,
        f"Received search query: {q}, environment filters: {environment}, "
        f"service filters: {service}, severity filters: {severity}, "
        f"tags filters: {tags}",
    )

    results = db_manager.search_incidents(
        q,
        env_filters=environment,
        service_filters=service,
        severity_filters=severity,
        tags_filters=tags,
    )

    results["correlation_id"] = correlation_id
    log_manager.log(correlation_id, f"Search results: {results}")

    return results


@app.get("/incidents/{id}")
def get_incident(id: int):
    correlation_id = log_manager.get_correlation_id()
    incident = db_manager.get_incident_by_id(id)

    if incident is None:
        result = {
            "error": f"Incident with ID {id} not found",
            "correlation_id": correlation_id,
        }
        log_manager.log(correlation_id, result)

        raise HTTPException(status_code=404, detail=result)

    incident["correlation_id"] = correlation_id

    log_manager.log(correlation_id, f"Retrieved incident: {incident}")

    return incident


@app.post("/assist")
def assist(
    body: AssistRequest,
    environment: list[str] = Query([]),
    service: list[str] = Query([]),
    severity: list[str] = Query([]),
    tags: list[str] = Query([]),
):
    results = incident_agent.assist(
        body.question,
        env_filters=environment,
        service_filters=service,
        severity_filters=severity,
        tags_filters=tags,
    )

    return results


@app.get("/debug/trace/{correlation_id}")
def get_trace(correlation_id: str):
    trace = log_manager.get_logs().get(correlation_id)
    if trace is None:
        raise HTTPException(status_code=404, detail="Trace not found")

    return trace


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
