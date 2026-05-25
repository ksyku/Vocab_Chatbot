import { useState } from 'react'
import { useBooks } from './hooks/useBooks'
import Sidebar from './components/Sidebar'
import WordList from './components/WordList'
import Chat from './components/Chat'
import ModelBar from './components/ModelBar'
import './index.css'

type Tab = 'words' | 'chat'

export default function App() {
  const { books, loading, error, addBook, removeBook, addWord, removeWord } = useBooks()
  const [currentId, setCurrentId] = useState<number | null>(null)
  const [tab, setTab] = useState<Tab>('words')
  const [model, setModel] = useState('mistralai/Mistral-7B-Instruct-v0.2')

  const currentBook = books.find((b) => b.id === (currentId ?? books[0]?.id))

  const handleSelectBook = (id: number) => setCurrentId(id)

  const handleAddBook = async (name: string) => {
    const book = await addBook(name)
    setCurrentId(book.id)
  }

  const handleDeleteBook = async (id: number) => {
    if (!confirm('이 단어장을 삭제할까요?')) return
    await removeBook(id)
    if (currentId === id) setCurrentId(books.find((b) => b.id !== id)?.id ?? null)
  }

  if (loading) return <div className="loading">불러오는 중...</div>
  if (error) return (
    <div className="error">
      ⚠️ 백엔드에 연결할 수 없습니다.<br />
      <small>FastAPI 서버가 실행 중인지 확인하세요:<br /><code>uvicorn main:app --reload</code></small>
    </div>
  )

  return (
    <div className="appShell">
      <header className="topbar">
        <div className="topbar-brand">📖 단어장 학습앱</div>
      </header>

      <ModelBar model={model} onChange={setModel} />

      <div className="layout">
        <Sidebar
          books={books}
          currentId={currentBook?.id ?? null}
          onSelect={handleSelectBook}
          onAdd={handleAddBook}
          onDelete={handleDeleteBook}
        />

        <div className="mainArea">
          {currentBook ? (
            <>
              <div className="tabs">
                <button
                  className={`tab ${tab === 'words' ? 'active' : ''}`}
                  onClick={() => setTab('words')}
                >단어 목록</button>
                <button
                  className={`tab ${tab === 'chat' ? 'active' : ''}`}
                  onClick={() => setTab('chat')}
                >AI 대화 학습</button>
              </div>

              <div style={{ display: tab === 'words' ? 'flex' : 'none', flex: 1, flexDirection: 'column', overflow: 'hidden' }}>
                <WordList
                  book={currentBook}
                  onAddWord={(en, ko) => addWord(currentBook.id, en, ko)}
                  onDeleteWord={(i) => removeWord(currentBook.id, i)}
                />
              </div>
              <div style={{ display: tab === 'chat' ? 'flex' : 'none', flex: 1, flexDirection: 'column', overflow: 'hidden' }}>
                <Chat book={currentBook} model={model} />
              </div>
            </>
          ) : (
            <div className="noBook">
              <p>단어장을 선택하거나 새로 만들어보세요 👈</p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
