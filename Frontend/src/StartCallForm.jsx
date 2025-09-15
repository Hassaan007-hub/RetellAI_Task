import React, { useState } from "react";

function StartCallForm({ onCallStarted }) {
  const [driverName, setDriverName] = useState("");
  const [loadNumber, setLoadNumber] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [message, setMessage] = useState(null);

  async function handleStart(e) {
    e.preventDefault();
    setMessage(null);

    if (!driverName.trim()) {
      setMessage({ type: "error", text: "Driver Name is required." });
      return;
    }
    if (!loadNumber.trim()) {
      setMessage({ type: "error", text: "Load Number is required." });
      return;
    }

    const apiBase = import.meta.env.VITE_API_BASE || 'http://localhost:8000';
    if (!apiBase) {
      setMessage({ type: "error", text: "API base URL not configured. Please set VITE_API_BASE environment variable." });
      return;
    }

    setSubmitting(true);
    try {
      const resp = await fetch(`${apiBase}/start_call`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          driver_name: driverName,
          load_number: loadNumber
        })
      });
      const body = await resp.json();
      if (!resp.ok) {
        console.error("Error starting call:", body);
        const errorMessage = body.detail || body.message || JSON.stringify(body);
        setMessage({ type: "error", text: "Error starting call: " + errorMessage });
      } else {
        setMessage({ type: "success", text: "Call started successfully (ID: " + body.call_id + ")" });
        onCallStarted(body.call_id);
        // clear form fields
        setDriverName("");
        setLoadNumber("");
      }
    } catch (err) {
      console.error("Network error:", err);
      setMessage({ type: "error", text: `Network error starting call. Please check if the backend server is running at ${apiBase}` });
    }
    setSubmitting(false);
  }

  return (
    <div style={{ border: "1px solid #aaa", padding: "1rem", marginBottom: "1.5rem" }}>
      <h3>Start Test Call</h3>
      {message && (
        <div style={{ marginBottom: "0.5rem", color: message.type === "error" ? "red" : "green" }}>
          {message.text}
        </div>
      )}
      <form onSubmit={handleStart}>
        <div style={{ marginBottom: "0.5rem" }}>
          <label>Driver Name:</label><br />
          <input
            type="text"
            required
            value={driverName}
            onChange={e => setDriverName(e.target.value)}
            placeholder="Enter driver name"
            style={{ width: "100%", padding: "0.5rem", marginTop: "0.25rem" }}
          />
        </div>
        <div style={{ marginBottom: "1rem" }}>
          <label>Load Number:</label><br />
          <input
            type="text"
            required
            value={loadNumber}
            onChange={e => setLoadNumber(e.target.value)}
            placeholder="Enter load number"
            style={{ width: "100%", padding: "0.5rem", marginTop: "0.25rem" }}
          />
        </div>
        <button 
          type="submit" 
          disabled={submitting || !driverName.trim() || !loadNumber.trim()}
          style={{ 
            padding: "0.75rem 1.5rem", 
            fontSize: "1rem", 
            backgroundColor: submitting ? "#ccc" : "#007bff",
            color: "white",
            border: "none",
            borderRadius: "4px",
            cursor: submitting ? "not-allowed" : "pointer"
          }}
        >
          {submitting ? "Starting Call..." : "Start Call"}
        </button>
      </form>
    </div>
  );
}

export default StartCallForm;
