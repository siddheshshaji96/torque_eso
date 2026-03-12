import { useState, useEffect } from 'react'
import FileUpload from './components/FileUpload'
import FilterMenu from './components/FilterMenu'
import ColumnsMenu from './components/ColumnsMenu'
import DataTable from './components/DataTable'
import Instructions from "./components/Instructions";

import { DEFAULT_VISIBLE_COLUMNS } from './constants/defaults'
import logo_bmw from './assets/Logo_BMW_Group_2021.svg'
import logo_ibmix from './assets/IBM-iX-Logo.png'
import BMWStripBar from "./components/BMWStripBar";
import UploadAndRunButton from "./components/UploadAndRunButton";

export default function App() {
  const [file, setFile] = useState(null)
  const [rows, setRows] = useState([])
  const [columns, setColumns] = useState([])
  const [visible, setVisible] = useState(new Set(DEFAULT_VISIBLE_COLUMNS))

  const [ids, setIds] = useState([])
  const [selectedIds, setSelectedIds] = useState(new Set())

  const [langs, setLangs] = useState([])
  const [selectedLangs, setSelectedLangs] = useState(new Set())

  const [logs, setLogs] = useState('')
  const [page, setPage] = useState(1)

  useEffect(() => setPage(1), [selectedIds, selectedLangs])

  const handleParsed = (data, headerFields, f) => {
    setRows(data)
    setColumns(headerFields)
    setFile(f)

    const uniqIds = [...new Set(
      data
        .map(r => (r["master template"] || "").trim())
        .filter(v => v && v.toLowerCase() !== "master template")
    )]
    const uniqLangs = [...new Set(
      data
        .map(r => (r["language tag"] || "").trim())
        .filter(v => v && !["language", "language tag"].includes(v.toLowerCase()))
    )]

    setIds(uniqIds); setSelectedIds(new Set(uniqIds))
    setLangs(uniqLangs); setSelectedLangs(new Set(uniqLangs))
    // set default visible to only those present
    setVisible(new Set(DEFAULT_VISIBLE_COLUMNS.filter(c => headerFields.includes(c))))
  }

  return (
    <div className='bg-gray-50 min-h-screen flex flex-col'>

      <header className="bg-black text-white py-6 px-4 sm:px-6 lg:px-8 shadow-md">
        <div className="max-w-0xl mx-auto flex items-center relative">
          <div class="w-12"></div>
          {/* Left: Logo */}
          <div className="flex-shrink-0">
            <img src={logo_bmw} alt="Logo" className="h-12 w-auto" />
          </div>
          <div className="flex-shrink-0">
            <img src={logo_ibmix} alt="Logo" className="h-12 w-auto" />
            <span class="px-2 py-2">IBM iX</span>
          </div>
          {/* Center: Text */}
          <div className="absolute left-1/2 transform -translate-x-1/2">
            <h1 className="text-2xl sm:text-3xl font-bold tracking-tight">ix Automation Tool</h1>
          </div>

          {/* Right spacer if needed */}
          <div className="flex-1"></div>

        </div>
      </header>

      <BMWStripBar height={12} />

      <div className='flex-1 p-6 flex justify-center'>
        <div className='bg-white rounded-xl shadow p-8 w-[95%]  mx-auto flex flex-col space-y-6'>
          <FileUpload file={file} setFile={setFile} onParsed={handleParsed} />

          {rows.length > 0 && (

            <div className='bg-bmwGray flex justify-end space-x-2 p-4 rounded-xl shadow'>
              <span className='px-3 py-2  text-bmwDark rounded-md font-semibold flex items-center'>
                Filters
              </span>
              <FilterMenu label='English Campaigns' items={ids} selected={selectedIds} setSelected={setSelectedIds} />
              <FilterMenu label='Languages' items={langs} selected={selectedLangs} setSelected={setSelectedLangs} />
              <ColumnsMenu columns={columns} visible={visible} setVisible={setVisible} setColumns={setColumns} defaultColumns={DEFAULT_VISIBLE_COLUMNS} />
            </div>
          )}

          {rows.length > 0 && (
            <DataTable rows={rows.filter(r => selectedIds.has(r["master template"]) && selectedLangs.has(r["language tag"]))} columns={columns} visible={visible} page={page} setPage={setPage} />
)}

          {rows.length > 0 && (
            <UploadAndRunButton file={file} selectedIds={selectedIds} selectedLangs={selectedLangs} />
          )}

          <Instructions />
        </div>
      </div>
    </div>
  )
}
