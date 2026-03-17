import React, { useEffect, useState } from "react";
import ReactDOM from "react-dom/client";
import axios from "axios";

const API_BASE = import.meta.env.VITE_API_BASE || "http://localhost:8000";

function App() {
  const [jobs, setJobs] = useState([]);
  const [name, setName] = useState("");

  const loadJobs = async () => {
    const res = await axios.get(`${API_BASE}/jobs`);
    setJobs(res.data);
  };

  const submitJob = async () => {
    if (!name.trim()) return;
    await axios.post(`${API_BASE}/jobs`, { name });
    setName("");
    await loadJobs();
  };

  useEffect(() => {
    loadJobs();
  }, []);

  return (
    <div style={{ fontFamily: "Arial", maxWidth: 900, margin: "40px auto" }}>
      <h1>CloudOps Insight Platform</h1>
      <p>Submit a background job and track its status.</p>

      <div style={{ display: "flex", gap: 12, marginBottom: 24 }}>
        <input
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="Enter job name"
          style={{ flex: 1, padding: 10 }}
        />
        <button onClick={submitJob}>Submit Job</button>
        <button onClick={loadJobs}>Refresh</button>
      </div>

      <table border="1" cellPadding="10" cellSpacing="0" width="100%">
        <thead>
          <tr>
            <th>ID</th>
            <th>Name</th>
            <th>Status</th>
            <th>Result</th>
          </tr>
        </thead>
        <tbody>
          {jobs.map((job) => (
            <tr key={job.id}>
              <td>{job.id}</td>
              <td>{job.name}</td>
              <td>{job.status}</td>
              <td>{job.result || "-"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

ReactDOM.createRoot(document.getElementById("root")).render(<App />);