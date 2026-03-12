import React from 'react'
import { Menu } from '@headlessui/react'
import { EyeIcon, EyeSlashIcon, ChevronDownIcon } from '@heroicons/react/24/solid'
import { DragDropContext, Droppable, Draggable } from '@hello-pangea/dnd'

export default function ColumnsMenu({ columns, visible, setVisible, setColumns, defaultColumns }) {
  const toggle = (col) => {
    const next = new Set(visible)
    if (next.has(col)) next.delete(col)
    else next.add(col)
    setVisible(next)
  }

  const onDragEnd = (result) => {
    if (!result.destination) return
    const copy = Array.from(columns)
    const [moved] = copy.splice(result.source.index, 1)
    copy.splice(result.destination.index, 0, moved)
    setColumns(copy)
  }

  return (
    <Menu as='div' className='relative inline-block text-left'>
      <Menu.Button className='flex items-center px-3 py-2 bg-white border rounded-md shadow-sm hover:bg-gray-50'>
        Show Columns <ChevronDownIcon className='w-4 h-4 ml-2' />
      </Menu.Button>
      <Menu.Items className='absolute right-0 mt-2 w-72 bg-white border rounded-md shadow-lg max-h-72 overflow-y-auto z-50 p-2'>
        <div className='flex space-x-2 mb-2'>
          <button onClick={() => setVisible(new Set(columns))} className='px-2 py-1 bg-blue-500 text-white rounded text-sm'>Show All</button>
          <button onClick={() => setVisible(new Set())} className='px-2 py-1 bg-gray-300 rounded text-sm'>Hide All</button>
          <button onClick={() => setVisible(new Set(defaultColumns || []))} className='px-2 py-1 bg-yellow-400 text-white rounded text-sm'>Reset</button>
        </div>
        <DragDropContext onDragEnd={onDragEnd}>
          <Droppable droppableId='cols'>
            {(provided) => (
              <div ref={provided.innerRef} {...provided.droppableProps}>
                {columns.map((col, i) => (
                  <Draggable key={col} draggableId={String(col)} index={i}>
                    {(prov) => (
                      <div ref={prov.innerRef} {...prov.draggableProps} className='flex justify-between px-2 py-1 text-sm hover:bg-gray-50'>
                        <div className='flex items-center space-x-2'>
                          <span {...prov.dragHandleProps} className='cursor-grab text-gray-400'>≡</span>
                          <span className='truncate'>{col}</span>
                        </div>
                        <button onClick={() => toggle(col)}>
                          {visible.has(col) ? <EyeIcon className='w-4 h-4 text-green-500' /> : <EyeSlashIcon className='w-4 h-4 text-gray-400' />}
                        </button>
                      </div>
                    )}
                  </Draggable>
                ))}
                {provided.placeholder}
              </div>
            )}
          </Droppable>
        </DragDropContext>
      </Menu.Items>
    </Menu>
  )
}
