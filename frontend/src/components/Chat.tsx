import { useState, useRef, useEffect } from 'react'
import type { Book, ChatMessage } from '../api'
import { sendChat } from '../api'
import styles from './Chat.module.css'

interface Props {
  book: Book
  model: string
}

function formatContent(text: string) {
  return text.replace(/\*\*(.+?)\*\*/g, '<b>$1</b>')
}

export default function Chat({ book, model }: Props) {
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [started, setStarted] = useState(false)
  const bottomRef = useRef<HTMLDivElement>(null)
  const textareaRef = useRef<HTMLTextAreaElement>(null)

  useEffect(() => {
    setMessages([])
    setStarted(false)
    setInput('')
  }, [book.id])

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, loading])

  const handleStart = async () => {
    setStarted(true)
    setLoading(true)
    try {
      const initMsg: ChatMessage = { role: 'user', content: '안녕! 오늘 단어 공부 시작할게요. 대화 시작해줘!' }
      const { reply } = await sendChat(book.id, [initMsg], model)
      setMessages([{ role: 'assistant', content: reply }])
    } catch (e) {
      setMessages([{ role: 'assistant', content: `❌ ${(e as Error).message}` }])
    } finally {
      setLoading(false)
    }
  }

  const handleSend = async () => {
    const text = input.trim()
    if (!text || loading) return
    setInput('')
    if (textareaRef.current) textareaRef.current.style.height = 'auto'

    const userMsg: ChatMessage = { role: 'user', content: text }
    const next = [...messages, userMsg]
    setMessages(next)
    setLoading(true)

    try {
      const apiMessages = next.map((m) => ({
        role: m.role,
        content: m.content.replace(/<b>(.*?)<\/b>/g, '**$1**'),
      }))
      const { reply } = await sendChat(book.id, apiMessages, model)
      setMessages([...next, { role: 'assistant', content: reply }])
    } catch (e) {
      setMessages([...next, { role: 'assistant', content: `❌ ${(e as Error).message}` }])
    } finally {
      setLoading(false)
    }
  }

  const handleKey = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); handleSend() }
  }

  const autoResize = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    setInput(e.target.value)
    e.target.style.height = 'auto'
    e.target.style.height = Math.min(e.target.scrollHeight, 120) + 'px'
  }

  if (!started) {
    return (
      <div className={styles.emptyState}>
        <div className={styles.emptyIcon}>💬</div>
        <h3 className={styles.emptyTitle}>{book.name}</h3>
        <p className={styles.emptyDesc}>
          단어장의 단어들을 활용해서 AI와 대화하며 학습해요.<br />
          AI가 예문을 섞어 자연스럽게 대화를 이끌어줍니다.
        </p>
        <button className={styles.startBtn} onClick={handleStart}>
          학습 시작하기 →
        </button>
      </div>
    )
  }

  return (
    <div className={styles.container}>
      <div className={styles.messages}>
        {messages.map((m, i) => (
          <div key={i} className={`${styles.msg} ${m.role === 'user' ? styles.user : styles.ai}`}>
            <div className={`${styles.avatar} ${m.role === 'user' ? styles.userAv : styles.aiAv}`}>
              {m.role === 'user' ? '나' : 'AI'}
            </div>
            <div
              className={styles.bubble}
              dangerouslySetInnerHTML={{ __html: formatContent(m.content) }}
            />
          </div>
        ))}
        {loading && (
          <div className={`${styles.msg} ${styles.ai}`}>
            <div className={`${styles.avatar} ${styles.aiAv}`}>AI</div>
            <div className={styles.bubble}>
              <div className={styles.typing}><span /><span /><span /></div>
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      <div className={styles.footer}>
        <textarea
          ref={textareaRef}
          className={styles.textarea}
          placeholder="메시지를 입력하세요... (Enter 전송, Shift+Enter 줄바꿈)"
          value={input}
          onChange={autoResize}
          onKeyDown={handleKey}
          rows={1}
        />
        <button
          className={styles.sendBtn}
          onClick={handleSend}
          disabled={loading || !input.trim()}
        >전송</button>
      </div>
    </div>
  )
}
