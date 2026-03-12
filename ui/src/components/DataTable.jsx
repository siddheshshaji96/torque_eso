import React, { useState, useEffect, useRef } from 'react';
import { ROWS_PER_PAGE, API_URL } from '../constants/defaults';
import EventDetails from "./EventDetails";
import { RefreshCw } from "lucide-react";

export default function DataTable({ rows, columns, visible, page, setPage }) {
  const mappingRow = rows.find(
    r => (r["language tag"] || "").trim().toLowerCase() === "language"
  );
  const filtered = mappingRow ? rows.filter(r => r !== mappingRow) : rows;
  const total = Math.ceil(filtered.length / ROWS_PER_PAGE);
  const idxLast = page * ROWS_PER_PAGE;
  const idxFirst = idxLast - ROWS_PER_PAGE;
  const current = filtered.slice(idxFirst, idxLast);


  const [eventsData, setEventsData] = useState({});
  const [loadingRows, setLoadingRows] = useState({});
  const [errorRows, setErrorRows] = useState({});
  const intervalRef = useRef(null);

  // --- Core fetch logic ---
  const fetchEvents = async () => {
    const newLoading = {};
    const newError = {};
    current.forEach(row => {
      // Only show loading if data not present or not already loading
      if (!eventsData[row["delivery_id"]] && !loadingRows[row["delivery_id"]]) {
        newLoading[row["delivery_id"]] = true;
      }
      newError[row["delivery_id"]] = null; // reset error
    });

    if (Object.keys(newLoading).length > 0) {
      setLoadingRows(prev => ({ ...prev, ...newLoading }));
    }
    setErrorRows(prev => ({ ...prev, ...newError }));

    await Promise.all(current.map(async row => {
      try {
        const res = await fetch(`${API_URL}/events/${row["delivery_id"]}`);
        if (!res.ok) throw new Error(`Failed: ${res.status}`);
        const data = await res.json();
        setEventsData(prev => ({ ...prev, [row["delivery_id"]]: Array.isArray(data) ? data : [data] }));
      } catch (err) {
        setErrorRows(prev => ({ ...prev, [row["delivery_id"]]: err.message }));
      } finally {
        setLoadingRows(prev => ({ ...prev, [row["delivery_id"]]: false }));
      }
    }));
  };

  // --- Automatic interval refresh ---
  useEffect(() => {
    // Clear any existing interval
    if (intervalRef.current) clearInterval(intervalRef.current);

    intervalRef.current = setInterval(fetchEvents, 10000); // 10s

    return () => clearInterval(intervalRef.current);
  }, [page, current]); // re-run interval if page changes

  return (
    <div className='overflow-auto border rounded-lg mt-4'>
      <div className="flex justify-end p-2">
        <button onClick={fetchEvents} className="flex items-center space-x-1 px-2 py-1 bg-gray-300 rounded hover:bg-gray-400">
          <RefreshCw size={16} />
          <span className="text-sm">Refresh</span>
        </button>
      </div>

      <table className='min-w-full divide-y divide-bmwGray-200'>
        <thead className='bg-bmwGray'>
          <tr>
            {columns.filter(c => visible.has(c)).map(c => (
              <th key={c} className='bg-bmwGray px-3 py-2 text-left text-sm font-semibold text-bmwDark'>{c}</th>
            ))}
            <th className='bg-bmwGray px-3 py-2 text-left text-sm font-semibold text-Dark italic font-bold'>Status</th>
          </tr>
        </thead>
        <tbody className="bg-white divide-y divide-bmwGray">
          {mappingRow && (
            <tr className="bg-yellow-50 border-b">
              {columns.filter(c => visible.has(c)).map(c => (
                <td key={c} className="px-3 py-1 text-sm font-semibold text-blue-700">
                  {mappingRow[c] || ""}
                </td>
              ))}
              <td className="px-3 py-1 text-sm font-semibold text-blue-700">
                {/* optional placeholder or component */}
                
              </td>
            </tr>
          )}
          {current.map((row, r) => (
            <tr key={r} className='hover:bg-gray-50'>
              {columns.filter(c => visible.has(c)).map(c => {
                const v = row[c] || '';
                const w = v.split(' ');
                const short = w.slice(0, 5).join(' ');
                return <td key={c} className='px-3 py-1 text-sm' title={v}>{short}{w.length > 5 ? '…' : ''}</td>;
              })}
              <td>
                {errorRows[row["delivery_id"]] ? (
                  <p className="text-sm text-red-500">{errorRows[row["delivery_id"]]}</p>
                ) : (
                  <EventDetails
                    events={eventsData[row["delivery_id"]]}
                    loading={loadingRows[row["delivery_id"]]}
                  />
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>

      <div className='flex justify-between items-center mt-2 px-2 py-1 bg-bmwGray'>
        <button onClick={() => setPage(p => Math.max(p - 1, 1))} className='px-2 py-1 bg-gray-300 rounded' >Prev</button>
        <span className='text-sm'>Page {page} of {total || 1}</span>
        <button onClick={() => setPage(p => Math.min(p + 1, total || 1))} className='px-2 py-1 bg-gray-300 rounded' >Next</button>
      </div>
    </div>
  );
}
