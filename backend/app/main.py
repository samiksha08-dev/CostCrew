from fastapi import FastAPI

# Create our FastAPI application
app = FastAPI(
    title="CostCrew API",
    description="Backend for the CostCrew expense-sharing application",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to CostCrew API!"
    }