import { useState, useEffect, useCallback } from 'react'
import * as api from '../api'
import type { Book } from '../api'

export function useBooks() {
  const [books, setBooks] = useState<Book[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const fetchBooks = useCallback(async () => {
    try {
      setLoading(true)
      const data = await api.getBooks()
      setBooks(data)
    } catch (e) {
      setError((e as Error).message)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { fetchBooks() }, [fetchBooks])

  const addBook = async (name: string) => {
    const book = await api.createBook(name)
    setBooks((prev) => [...prev, book])
    return book
  }

  const removeBook = async (id: number) => {
    await api.deleteBook(id)
    setBooks((prev) => prev.filter((b) => b.id !== id))
  }

  const addWord = async (bookId: number, en: string, ko: string) => {
    const word = await api.addWord(bookId, { en, ko })
    setBooks((prev) =>
      prev.map((b) => b.id === bookId ? { ...b, words: [...b.words, word] } : b)
    )
  }

  const removeWord = async (bookId: number, index: number) => {
    await api.deleteWord(bookId, index)
    setBooks((prev) =>
      prev.map((b) =>
        b.id === bookId
          ? { ...b, words: b.words.filter((_, i) => i !== index) }
          : b
      )
    )
  }

  return { books, loading, error, addBook, removeBook, addWord, removeWord, refetch: fetchBooks }
}
