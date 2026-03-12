import React from 'react'
import { Menu } from '@headlessui/react'
import { EyeIcon, EyeSlashIcon, ChevronDownIcon } from '@heroicons/react/24/solid'

export default function FilterMenu({ label, items, selected, setSelected }) {
  const toggle = (v) => {
    const next = new Set(selected)
    if (next.has(v)) next.delete(v)
    else next.add(v)
    setSelected(next)
  }

  return (
    <Menu as='div' className='relative inline-block text-left'>
      <Menu.Button className='flex items-center px-3 py-2 bg-white border rounded-md shadow-sm hover:bg-gray-50'>
        {label} <ChevronDownIcon className='w-4 h-4 ml-2' />
      </Menu.Button>
      <Menu.Items className='absolute right-0 mt-2 w-64 bg-white border rounded-md shadow-lg max-h-72 overflow-y-auto z-50 p-2'>
        <div className='flex space-x-2 mb-2'>
          <button onClick={() => setSelected(new Set(items))} className='px-2 py-1 bg-blue-500 text-white rounded text-sm'>Select All</button>
          <button onClick={() => setSelected(new Set())} className='px-2 py-1 bg-gray-300 rounded text-sm'>Deselect All</button>
        </div>
        {items.map(it => (
          <div key={it} className='flex justify-between px-2 py-1 text-sm hover:bg-gray-50'>
            <span className='truncate'>{it}</span>
            <button onClick={() => toggle(it)}>
              {selected.has(it) ? <EyeIcon className='w-4 h-4 text-green-500' /> : <EyeSlashIcon className='w-4 h-4 text-gray-400' />}
            </button>
          </div>
        ))}
      </Menu.Items>
    </Menu>
  )
}
