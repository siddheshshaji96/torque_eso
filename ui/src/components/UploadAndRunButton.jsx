import { useState, useRef, useEffect } from "react";
import { API_URL } from '../constants/defaults'
import Logs from './Logs'

export default function UploadAndRunButton({ file, selectedIds, selectedLangs }) {
  const [isRunning, setIsRunning] = useState(false);
  const [logs, setLogs] = useState("");
  const wsRef = useRef(null);
  const [isOpen, setIsOpen] = useState(false);

  const handleLogs = async () => {
    if (!file) {
      setLogs(l => l + "No file selected\n");
      return;
    }
    if (isRunning) return; // safety check

    setIsRunning(true);

    try {
      const fd = new FormData();
      const selectedIdList = [...selectedIds].filter(v => {
        const n = (v || "").trim().toLowerCase();
        return n && n !== "master template";
      });
      const selectedLanguageList = [...selectedLangs].filter(v => {
        const n = (v || "").trim().toLowerCase();
        return n && n !== "language" && n !== "language tag";
      });

      if (selectedIdList.length === 0 || selectedLanguageList.length === 0) {
        setLogs(l => l + "Please select at least one campaign and one language\n");
        setIsRunning(false);
        return;
      }

      fd.append("file", file);
      fd.append('ids', JSON.stringify(selectedIdList))
      fd.append('languages', JSON.stringify(selectedLanguageList))

      const res = await fetch(`${API_URL}/upload`, { method: "POST", body: fd });

      if (!res.ok) {
        let details = "";
        try {
          details = await res.text();
        } catch (_) {
          details = "";
        }
        const message = details ? `Upload failed (${res.status}): ${details}\n` : `Upload failed (${res.status})\n`;
        setLogs(l => l + message);
        setIsRunning(false);
        return;
      }

      const j = await res.json();
      setLogs(l => l + `Started job ${j.job_id}\n`);

      // Open WebSocket for logs
      wsRef.current = new WebSocket(`${API_URL.replace("http", "ws")}/ws/${j.job_id}`);

      wsRef.current.onmessage = (e) => {
        setLogs(l => l + e.data);
      };

      wsRef.current.onerror = (err) => {
        console.error("WebSocket error:", err);
        wsRef.current.close();
        setIsRunning(false);
      };

      wsRef.current.onclose = () => {
        setIsRunning(false);
      };

    } catch (err) {
      console.error(err);
      setLogs(l => l + `Error: ${err.message}\n`);
      setIsRunning(false);
    }
  };

  // Cleanup WebSocket if component unmounts
  useEffect(() => {
    return () => {
      if (wsRef.current) wsRef.current.close();
    };
  }, []);

  return (
    <div>
      <div className="flex justify-end">
        <button
          onClick={handleLogs}
          disabled={isRunning}
          className={`bg-bmwBlue text-white font-semibold py-3 px-6 rounded-lg hover:shadow-lg ${isRunning ? "opacity-50 cursor-not-allowed" : ""
            }`}
        >
          {isRunning ? "Running..." : "Upload & Run"}
        </button>
      </div>
      <div>
        <button
          onClick={() => setIsOpen(!isOpen)}
          style={{
            marginBottom: '8px',
            padding: '6px 12px',
            cursor: 'pointer',
          }}
        >
          <label className='block mb-2 font-semibold'>   {isOpen ? 'Hide Logs' : 'Show Logs'}</label>

        </button>

        {isOpen && <Logs logs={logs} />}
      </div>
    </div>
  );
}
