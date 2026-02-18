console.log("App started");

// --------------------
// Chart setup (STEP 3)
// --------------------
const btcCtx = document.getElementById("btcChart").getContext("2d");
const ethCtx = document.getElementById("ethChart").getContext("2d");

const btcData = {
  labels: [],
  datasets: [
    {
      label: "BTC Actual",
      data: [],
      borderWidth: 2,
      tension: 0.3
    },
    {
      label: "BTC Predicted",
      data: [],
      borderDash: [6, 6],
      borderWidth: 2,
      tension: 0.3,
      spanGaps: true   // ✅ important
    }
  ]
};

const ethData = {
  labels: [],
  datasets: [
    {
      label: "ETH Actual",
      data: [],
      borderWidth: 2,
      tension: 0.3
    },
    {
      label: "ETH Predicted",
      data: [],
      borderDash: [6, 6],
      borderWidth: 2,
      tension: 0.3,
      spanGaps: true   // ✅ important
    }
  ]
};

const chartOptions = {
  responsive: true,
  maintainAspectRatio: false, // ✅ prevents layout shift
  animation: false
};

const btcChart = new Chart(btcCtx, {
  type: "line",
  data: btcData,
  options: {
    responsive: true,
    maintainAspectRatio: false, // 🔥 REQUIRED
    animation: false
  }
});

const ethChart = new Chart(ethCtx, {
  type: "line",
  data: ethData,
  options: {
    responsive: true,
    maintainAspectRatio: false, // 🔥 REQUIRED
    animation: false
  }
});

// --------------------
// WebSocket logic (STEP 4)
// --------------------
let socket;

function startWebSocket() {
  socket = new WebSocket("ws://127.0.0.1:8000/ws/crypto");

  socket.onopen = () => {
    console.log("WebSocket connected");
  };

  socket.onmessage = (event) => {
    const data = JSON.parse(event.data);
    const time = new Date(data.timestamp).toLocaleTimeString();

    // Update cards
    document.getElementById("btcPrice").innerText = `$${data.bitcoin}`;
    document.getElementById("ethPrice").innerText = `$${data.ethereum}`;

    document.getElementById("btcPred").innerText =
      data.btc_prediction ? `$${data.btc_prediction}` : "Training...";

    document.getElementById("ethPred").innerText =
      data.eth_prediction ? `$${data.eth_prediction}` : "Training...";

    // BTC chart
    btcData.labels.push(time);
    btcData.datasets[0].data.push(data.bitcoin);
    btcData.datasets[1].data.push(data.btc_prediction ?? null);

    // ETH chart
    ethData.labels.push(time);
    ethData.datasets[0].data.push(data.ethereum);
    ethData.datasets[1].data.push(data.eth_prediction ?? null);

    // Limit points
    if (btcData.labels.length > 20) {
      btcData.labels.shift();
      btcData.datasets.forEach(ds => ds.data.shift());

      ethData.labels.shift();
      ethData.datasets.forEach(ds => ds.data.shift());
    }

    btcChart.update("none");
    ethChart.update("none");
  };

  socket.onclose = () => {
    console.warn("WebSocket closed. Reconnecting...");
    setTimeout(startWebSocket, 3000);
  };

  socket.onerror = (err) => {
    console.error("WebSocket error", err);
    socket.close();
  };
}

startWebSocket();
