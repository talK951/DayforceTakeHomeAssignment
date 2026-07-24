import sqlite3

class DatabaseManager:

    def __init__(self) -> None:
        self.connection = sqlite3.connect("incidents.db", check_same_thread=False)
        self.cursor = self.connection.cursor()

    def create_table(self) -> None:
        self.cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS incidents (
                id INTEGER PRIMARY KEY,
                created_at TEXT,
                environment TEXT CHECK(environment IN ("dev", "qa", "stage", "prod")),
                service TEXT,
                severity TEXT CHECK(severity IN ("low", "medium", "high", "critical")),
                title TEXT,
                description TEXT,
                resolution_summary TEXT,
                tags TEXT
            )
            """
        )
        self.connection.commit()

    def insert_incidents(self, incidents: list) -> dict:
        skipped_incidents = 0
        for incident in incidents:
            is_skipped = self._insert_incident(incident)

            if is_skipped: 
                skipped_incidents += 1

        return {
            "skipped_incidents": skipped_incidents, 
            "inserted_incidents": len(incidents) - skipped_incidents
        }

    def search_incidents(self, query: str, env_filters: list = None, service_filters: list = None, severity_filters: list = None, tags_filters: list = None) -> list:
        conditions = []
        params = []
        filters = {
            "environment": env_filters or [],
            "service": service_filters or [],
            "severity": severity_filters or [],
            "tags": tags_filters or []
        }

        if query:
            conditions.append(
                "(title LIKE ? OR description LIKE ? OR resolution_summary LIKE ?)"
            )
            params.extend([f"%{query}%", f"%{query}%", f"%{query}%"])

        for key, values in filters.items():
            if not values:
                continue

            or_conditions = []
            for value in values:
                or_conditions.append(f"{key} LIKE ?")
                params.append(f"%{value.strip()}%")

            combined_condition = " OR ".join(or_conditions)
            conditions.append(f"({combined_condition})")

        query = "SELECT * FROM incidents"
        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        self.cursor.execute(query, params)

        incidents = [self._convert_raw_incident_to_dict(row) for row in self.cursor.fetchall()]

        return {
            "count": len(incidents),
            "results": incidents,
        }

    def get_incident_by_id(self, incident_id: int) -> dict | None:
        self.cursor.execute(
            "SELECT * FROM incidents WHERE id = ?",
            (incident_id,),
        )
        row = self.cursor.fetchone()
        if row is None:
            return None

        return self._convert_raw_incident_to_dict(row)
   
    def _insert_incident(self, incident: dict) -> bool:
        self.cursor.execute(
            """
            INSERT OR IGNORE INTO incidents (
                id, created_at, environment, service, severity,
                title, description, resolution_summary, tags
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                incident["id"],
                incident["created_at"],
                incident["environment"],
                incident["service"],
                incident["severity"],
                incident["title"],
                incident["description"],
                incident["resolution_summary"],
                ",".join(incident["tags"]),
            ),
        )
        self.connection.commit()
        is_skipped = self.cursor.rowcount == 0
        return is_skipped

    def _convert_raw_incident_to_dict(self, raw_incident: tuple) -> dict:
        columns = [description[0] for description in self.cursor.description]
        return dict(zip(columns, raw_incident))