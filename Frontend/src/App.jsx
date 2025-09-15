import React, { useEffect, useState } from "react";
import StartCallForm from "./StartCallForm";

function App() {
  const [calls, setCalls] = useState([]);
  const [refreshing, setRefreshing] = useState(false);

  async function fetchCalls() {
    setRefreshing(true);
    try {
      const apiBase = import.meta.env.VITE_API_BASE || 'http://localhost:8000';
      console.log("Fetching calls from:", `${apiBase}/calls`);
      const resp = await fetch(`${apiBase}/calls`);
      const body = await resp.json();
      console.log("Calls response:", body);
      if (resp.ok) {
        setCalls(body || []);
        console.log("Calls updated:", body);
      } else {
        console.error("Error fetching calls:", body.detail || body);
      }
    } catch (err) {
      console.error("Network error fetching calls:", err);
      console.error("API Base URL:", apiBase);
    }
    setRefreshing(false);
  }

  useEffect(() => {
    fetchCalls();
  }, []);

  function onCallStarted(newCallId) {
    console.log("Call started with ID:", newCallId);
    console.log("Refreshing calls...");
    fetchCalls();  // refresh
  }

  return (
    <div style={{ maxWidth: 800, margin: "2rem auto", fontFamily: "Arial, sans-serif" }}>
      <h1>Driver Voice Agent Admin</h1>
      <StartCallForm onCallStarted={onCallStarted} />
      <section>
        <h2>Past Calls</h2>
        {refreshing && <div>Refreshing...</div>}
        {calls.length === 0 && <div>No calls yet.</div>}
        {calls.map(call => (
          <div key={call.id} style={{ border: "1px solid #ddd", padding: "0.5rem", marginBottom: "0.5rem" }}>
            <div><strong>Driver:</strong> {call.driver_name || "(no name)"}, <strong>Phone:</strong> {call.driver_phone}</div>
            <div><strong>Load #:</strong> {call.load_number || "—"}</div>
            <div><strong>Status:</strong> {call.status}</div>
            <div><strong>Retell Call ID:</strong> {call.retell_call_id || "—"}</div>
            <div><strong>Created:</strong> {new Date(call.created_at).toLocaleString()}</div>
            {call.summary && (
              <div>
                <strong>Summary:</strong> <pre style={{ background: "#f9f9f9", padding: "0.5rem" }}>{JSON.stringify(call.summary, null, 2)}</pre>
              </div>
            )}
            {call.transcript && (
              <div>
                <strong>Transcript:</strong>
                <pre style={{ background: "#f9f9f9", padding: "0.5rem", whiteSpace: "pre-wrap" }}>
                  {call.transcript}
                </pre>
              </div>
            )}
          </div>
        ))}
      </section>
    </div>
  );
}

export default App;
