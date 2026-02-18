from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from sklearn.linear_model import LinearRegression
import numpy as np
from datetime import datetime
from data_fetcher import fetch_crypto_prices
import asyncio

# -----------------------------
# Global storage (STEP 2)
# -----------------------------
btc_prices = []
eth_prices = []
MAX_POINTS = 30

app = FastAPI()

# -----------------------------
# ML Prediction Function (STEP 3)
# -----------------------------
def predict_next(prices):
    if len(prices) < 10:
        return None

    y = np.array(prices[-10:])
    X = np.arange(len(y)).reshape(-1, 1)

    model = LinearRegression()
    model.fit(X, y)

    next_index = np.array([[len(y)]])
    return float(model.predict(next_index)[0])

# -----------------------------
# WebSocket Stream (STEP 4)
# -----------------------------
@app.websocket("/ws/crypto")
async def crypto_stream(websocket: WebSocket):
    await websocket.accept()
    print("WebSocket connected")

    try:
        while True:
            data = fetch_crypto_prices()
            print("Fetched data:", data)


            if not data:
                await asyncio.sleep(5)
                continue

            bitcoin_price = data["bitcoin"]
            ethereum_price = data["ethereum"]

            # store prices
            btc_prices.append(bitcoin_price)
            eth_prices.append(ethereum_price)

            btc_prices[:] = btc_prices[-MAX_POINTS:]
            eth_prices[:] = eth_prices[-MAX_POINTS:]

            # predictions
            btc_prediction = predict_next(btc_prices)
            eth_prediction = predict_next(eth_prices)

            # send ONE clean payload
            await websocket.send_json({
                "bitcoin": bitcoin_price,
                "ethereum": ethereum_price,
                "btc_prediction": round(btc_prediction, 2) if btc_prediction else None,
                "eth_prediction": round(eth_prediction, 2) if eth_prediction else None,
                "timestamp": datetime.utcnow().isoformat()
            })

            await asyncio.sleep(5)

    except WebSocketDisconnect:
        print("Client disconnected")
