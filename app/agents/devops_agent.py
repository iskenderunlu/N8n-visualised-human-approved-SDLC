def run() -> dict:
    return {"pipeline":["Lint","Unit tests","Dependency/security scan","Build container","Deploy to staging after approval"],
            "environments":["local","staging","production"],"rollback":"Re-deploy the last known-good image.",
            "production_deployment_enabled":False,"human_approval_required":True}
