import React, { useState, useRef } from "react";
import Papa from 'papaparse'
import { PaperClipIcon, TrashIcon } from "@heroicons/react/24/solid";

export default function FileUpload({   onParsed }) {
  const [file, setFile] = useState(null);
  const [error, setError] = useState("");
  const inputRef = useRef(null); // ref for file input
  const handle = (e) => {
    const selectedFile = e.target.files[0];
    if (!selectedFile) return;
    if (!selectedFile.name.endsWith(".csv")) {
      setError("Only CSV files allowed!");
      return;
    }
    setError("");
    setFile(selectedFile);

    Papa.parse(selectedFile, {
      header: true,
      skipEmptyLines: true,
      complete: (results) => {
        onParsed(results.data || [], results.meta.fields || [], selectedFile)
      },
      error: (err) => setError(err.message),

    })

    // Reset input so same file can be re-uploaded
    e.target.value = null;
  }

  const resetFile = () => {
    setFile(null);
    setError("");
    onParsed([]);
    if (inputRef.current) {
      inputRef.current.value = ""; // ✅ Reset input so same file can be uploaded again
    }
  };

  return (
    <div className="p-4 border rounded-md border-bmwGray bg-white space-y-2">
      <label className="flex items-center space-x-2 cursor-pointer">
        <PaperClipIcon className="h-5 w-5 text-bmwBlue" />
        <span className="text-bmwDark font-medium">Upload CSV</span>
        <input
          type="file"
          accept=".csv"
          className="hidden"
          onChange={handle}
        />
      </label>
      {file && (
        <div className="flex items-center justify-between bg-bmwGray p-2 rounded">
          <span className="truncate">{file.name}</span>
          <button onClick={resetFile}>
            <TrashIcon className="h-5 w-5 text-bmwRed" />
          </button>
        </div>
      )}
      {error && <p className="text-bmwRed text-sm">{error}</p>}
    </div>
  )
}
