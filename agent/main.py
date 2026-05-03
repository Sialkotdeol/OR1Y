import uvicorn
from api.server import app

if __name__ == "__main__":
    print("Starting or1y backend server...")
    uvicorn.run(app, host="127.0.0.1", port=8000)
