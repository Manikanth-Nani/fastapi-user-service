const API_BASE = "http://localhost:8000";

/* ---------------- LOGIN ---------------- */
async function login() {
  const username = document.getElementById("username").value;
  const password = document.getElementById("password").value;

  const formData = new URLSearchParams();
  formData.append("username", username);   // 👈 MUST be username
  formData.append("password", password);

  const res = await fetch(`${API_BASE}/auth/login`, {
    method: "POST",
    headers: {
      "Content-Type": "application/x-www-form-urlencoded"
    },
    body: formData.toString()
  });

  const data = await res.json();

  if (!res.ok) {
    document.getElementById("status").innerText = "Login failed";
    return;
  }

  localStorage.setItem("access_token", data.access_token);
  window.location.href = "websocket_chat.html";
}
/* ---------------- WEBSOCKET ---------------- */
let socket = null;

function connectWebSocket() {
  const token = localStorage.getItem("access_token");

  if (!token) {
    alert("Please login first");
    window.location.href = "index.html";
    return;
  }

  socket = new WebSocket(
    `ws://localhost:8000/rag/ws/query?token=${token}`
  );

  socket.onopen = () => {
    log("🟢 WebSocket connected");
  };

  socket.onmessage = (event) => {
    log(event.data);
  };

  socket.onerror = (err) => {
    log("❌ WebSocket error");
    console.error(err);
  };

  socket.onclose = () => {
    log("🔴 WebSocket closed");
  };
}

function sendQuery() {
  if (!socket || socket.readyState !== WebSocket.OPEN) {
    connectWebSocket();
    setTimeout(sendQuery, 500);
    return;
  }

  const query = document.getElementById("query").value;
  socket.send(query);
}

/* ---------------- UI HELPERS ---------------- */
function log(message) {
  const output = document.getElementById("output");
  output.textContent += message + "\n";
}

/* Auto-connect on chat page */
if (window.location.pathname.includes("websocket_chat.html")) {
  connectWebSocket();
}
