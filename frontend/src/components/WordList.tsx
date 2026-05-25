import { useState, useRef } from 'react'
import type { Book } from '../api'
import styles from './WordList.module.css'

interface Props {
  book: Book
  onAddWord: (en: string, ko: string) => Promise<void>
  onDeleteWord: (index: number) => Promise<void>
}

export default function WordList({ book, onAddWord, onDeleteWord }: Props) {
  const [en, setEn] = useState('')
  const [ko, setKo] = useState('')
  const [loading, setLoading] = useState(false)
  const koRef = useRef<HTMLInputElement>(null)

  const handleAdd = async () => {
    if (!en.trim() || !ko.trim()) return
    setLoading(true)
    try {
      await onAddWord(en.trim(), ko.trim())
      setEn('')
      setKo('')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className={styles.container}>
      <div className={styles.header}>
        <h2 className={styles.title}>{book.name}</h2>
        <span className={styles.badge}>{book.words.length} 단어</span>
      </div>

      <div className={styles.list}>
        {book.words.length === 0 && (
          <div className={styles.empty}>단어를 추가해보세요 👇</div>
        )}
        {book.words.map((w, i) => (
          <div key={i} className={styles.wordRow}>
            <span className={styles.wordEn}>{w.en}</span>
            <span className={styles.divider} />
            <span className={styles.wordKo}>{w.ko}</span>
            <button
              className={styles.delBtn}
              onClick={() => onDeleteWord(i)}
              title="삭제"
            >✕</button>
          </div>
        ))}
      </div>

      <div className={styles.addSection}>
        <p className={styles.addLabel}>새 단어 추가</p>
        <div className={styles.addRow}>
          <input
            className={styles.input}
            placeholder="영어 단어 (예: eloquent)"
            value={en}
            onChange={(e) => setEn(e.target.value)}
            onKeyDown={(e) => { if (e.key === 'Enter') koRef.current?.focus() }}
          />
          <input
            ref={koRef}
            className={styles.input}
            placeholder="뜻 (예: 유창한, 웅변적인)"
            value={ko}
            onChange={(e) => setKo(e.target.value)}
            onKeyDown={(e) => { if (e.key === 'Enter') handleAdd() }}
          />
          <button
            className={styles.addBtn}
            onClick={handleAdd}
            disabled={loading || !en.trim() || !ko.trim()}
          >
            {loading ? '추가 중...' : '추가'}
          </button>
        </div>
      </div>
    </div>
  )
}
