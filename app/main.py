from fastapi import FastAPI

app = FastAPI(
    title="Verdicta",
    description="Indian legal research assistant with citation verification",
    version="0.1.0",
)


@app.get("/")
def root():
    return {
        "name": "Verdicta",
        "version": "0.1.0",
        "message": "Every answer. Every source. Traceable.",
    }


@app.get("/health")
def health():
    return {"status": "ok"}
