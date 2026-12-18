
function updateSensors() {

    let temperature = (25 + Math.random() * 10).toFixed(1);
    let humidity = (50 + Math.random() * 30).toFixed(1);

    document.getElementById("temperature").innerText =
        temperature + " °C";

    document.getElementById("humidity").innerText =
        humidity + " %";
}

// Update every 3 seconds
setInterval(updateSensors, 3000);
