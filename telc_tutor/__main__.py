"""Run the API: python -m telc_tutor"""
import uvicorn
from telc_tutor.api.main import app

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
