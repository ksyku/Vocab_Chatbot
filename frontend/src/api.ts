const BASE = '/api'

export interface Word {
  en: string
  ko: string
}

export interface Book {
  id: number
  name: string
  words: Word[]
}

export interface ChatMessage {
  role: 'user' | 'assistant'
  content: string
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(err.detail || 'Request failed')
  }
  if (res.status === 204) return undefined as T
  return res.json()
}

// Books
export const getBooks = () => request<Book[]>('/books')
export const createBook = (name: string) =>
  request<Book>('/books', { method: 'POST', body: JSON.stringify({ name }) })
export const deleteBook = (id: number) =>
  request<void>(`/books/${id}`, { method: 'DELETE' })

// Words
export const addWord = (bookId: number, word: Word) =>
  request<Word>(`/books/${bookId}/words`, {
    method: 'POST',
    body: JSON.stringify(word),
  })
export const deleteWord = (bookId: number, index: number) =>
  request<void>(`/books/${bookId}/words/${index}`, { method: 'DELETE' })

// Chat
export const sendChat = (bookId: number, messages: ChatMessage[], model: string) =>
  request<{ reply: string }>('/chat', {
    method: 'POST',
    body: JSON.stringify({
      book_id: bookId,
      messages: messages.map((m) => ({ role: m.role, content: m.content })),
      model,
    }),
  })
