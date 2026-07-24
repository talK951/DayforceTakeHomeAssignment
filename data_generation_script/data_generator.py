import json
import os
import random
from datetime import datetime, timezone

from dotenv import load_dotenv

load_dotenv()


def generate_ticket():
    random.seed(42)

    num_of_tickets = int(os.environ.get("NUM_OF_TICKETS_TO_GENERATE", 500))
    enviroments = ["dev", "qa", "stage", "prod"]
    services = ["service1", "service2", "service3", "service4", "service5", "service6", "service7", "service8", "service9", "service10"]
    severity_options = ["low", "medium", "high", "critical"]

    title_options = ["Issue with service", "Error in application", "Bug found in module", "Performance degradation", "Unexpected behavior observed"]

    description_options = [
        "Service is unresponsive to requests.",
        "Users unable to connect to the service.",
        "Application throws an unhandled exception.",
        "Error logs show repeated stack traces.",
        "Module crashes when processing input.",
        "Bug causes incorrect data to be saved.",
        "Response times have increased significantly.",
        "System slows down under moderate load.",
        "Feature behaves inconsistently across runs.",
        "Unexpected output returned for valid input.",
    ]
    resolution_options = ["Restarted the service", "Fixed the bug", "Updated the configuration", "Patched the application", "Escalated to higher support"]
    tags = [
        "database", "network", "memory-leak", "deployment", "third-party-outage",
        "auth", "payroll-api", "login-service",
        "data-loss", "performance-degradation", "outage", "security",
        "needs-followup", "flaky", "duplicate", "postmortem-required", "customer-reported",
        "team-payments", "oncall-escalation",
    ]

    tickets = []
    for i in range(num_of_tickets):
        ticket = {
            "id": i,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "environment": random.choice(enviroments),
            "service": random.choice(services),
            "severity": random.choice(severity_options),
            "title": random.choice(title_options),
            "description": random.choice(description_options),
            "resolution_summary": random.choice(resolution_options),
            "tags": random.sample(tags, k=random.randint(0, 3)),
        }
        tickets.append(ticket)

    with open("data.json", "w") as f:
        json.dump(tickets, f, indent=2)


if __name__ == "__main__":
    generate_ticket()
