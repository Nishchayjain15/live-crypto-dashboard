import numpy as np
from sklearn.linear_model import LinearRegression

# store recent prices
btc_prices = []
eth_prices = []
WINDOW_SIZE = 10  # number of past points used

def predict_next(prices):
    if len(prices) < WINDOW_SIZE:
        return None

    y = np.array(prices[-WINDOW_SIZE:])
    X = np.arange(WINDOW_SIZE).reshape(-1, 1)

    model = LinearRegression()
    model.fit(X, y)

    next_step = np.array([[WINDOW_SIZE]])
    prediction = model.predict(next_step)[0]

    return round(float(prediction), 2)

def update_and_predict(btc, eth):
    btc_prices.append(btc)
    eth_prices.append(eth)

    btc_pred = predict_next(btc_prices)
    eth_pred = predict_next(eth_prices)

    return btc_pred, eth_pred
