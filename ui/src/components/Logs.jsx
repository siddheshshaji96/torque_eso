import React from 'react'

export default function Logs({ logs }) {
  return (
    <div>
      <textarea value={logs} readOnly className='w-full h-64 bg-black text-green-400 font-mono text-sm p-3 rounded-lg resize-none' />
    </div>
  )
}
