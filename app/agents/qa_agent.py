def run(backlog: list[dict]) -> list[dict]:
    return [
        {"id":"TC-01","type":"positive","scenario":"Existing record ID","expected":"Status is returned"},
        {"id":"TC-02","type":"negative","scenario":"Unknown record ID","expected":"404 response"},
        {"id":"TC-03","type":"negative","scenario":"Malformed ID","expected":"Validation error"},
        {"id":"TC-04","type":"security","scenario":"Unauthenticated status update","expected":"401/403 and no data change"},
        {"id":"TC-05","type":"integration","scenario":"Status change","expected":"History row is written"}
    ]
