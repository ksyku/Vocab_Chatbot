import { useState } from 'react'
import type { Book } from '../api'
import styles from './Sidebar.module.css'

interface Props {
  books: Book[]
  currentId: number | null
  onSelect: (id: number) => void
  onAdd: (name: string) => void
  onDelete: (id: number) => void
}

export default function Sidebar({ books, currentId, onSelect, onAdd, onDelete }: Props) {
  const [adding, setAdding] = useState(false)
  const [newName, setNewName] = useState('')

  const handleAdd = () => {
    const name = newName.trim()
    if (!name) return
    onAdd(name)
    setNewName('')
    setAdding(false)
  }

  return (
    <aside className={styles.sidebar}>
      <div className={styles.header}>
        <span className={styles.label}>내 단어장</span>
        <button className={styles.plusBtn} onClick={() => setAdding(true)} title="새 단어장">＋</button>
      </div>

      <div className={styles.list}>
        {books.map((b) => (
          <div
            key={b.id}
            className={`${styles.item} ${b.id === currentId ? styles.active : ''}`}
            onClick={() => onSelect(b.id)}
          >
            <div className={styles.itemInner}>
              <span className={styles.name}>{b.name}</span>
              <span className={styles.count}>{b.words.length} 단어</span>
            </div>
            <button
              className={styles.deleteBtn}
              onClick={(e) => { e.stopPropagation(); onDelete(b.id) }}
              title="단어장 삭제"
            >✕</button>
          </div>
        ))}

        {adding && (
          <div className={styles.addForm}>
            <input
              autoFocus
              value={newName}
              onChange={(e) => setNewName(e.target.value)}
              onKeyDown={(e) => { if (e.key === 'Enter') handleAdd(); if (e.key === 'Escape') setAdding(false) }}
              placeholder="단어장 이름"
              className={styles.addInput}
            />
            <div className={styles.addActions}>
              <button className={styles.confirmBtn} onClick={handleAdd}>추가</button>
              <button className={styles.cancelBtn} onClick={() => setAdding(false)}>취소</button>
            </div>
          </div>
        )}
      </div>
    </aside>
  )
}
