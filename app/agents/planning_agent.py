def run(requirements: dict, architecture: dict) -> list[dict]:
    return [
        {"id":"US-01","title":"Record lookup UI","acceptance_criteria":["User can enter a record ID","Current status is displayed"]},
        {"id":"US-02","title":"Lookup API","acceptance_criteria":["Existing ID returns 200","Unknown ID returns 404"]},
        {"id":"US-03","title":"Status history","acceptance_criteria":["Each status change is timestamped"]},
        {"id":"TECH-01","title":"Input validation and error handling","acceptance_criteria":["Invalid input returns 4xx","Unexpected errors do not expose secrets"]}
    ]
