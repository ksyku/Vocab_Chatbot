import { useState, useEffect, useCallback } from 'react'
import styles from './ModelBar.module.css'

interface Props {
  model: string
  onChange: (model: string) => void
}

const MODELS = [
  "Qwen/Qwen2.5-7B-Instruct",
  "meta-llama/Llama-3.1-8B-Instruct",
  "mistralai/Mistral-7B-Instruct-v0.2",
  "microsoft/Phi-3.5-mini-instruct",
]

export default function ModelBar({ model, onChange }: Props) {
  const [status, setStatus] = useState<'checking' | 'ok' | 'error'>('checking')

  const check = useCallback(() => {
    setStatus('checking')
    fetch('/api/health')
      .then((r) => r.json())
      .then((d) => setStatus(d.hf_token_set ? 'ok' : 'error'))
      .catch(() => setStatus('error'))
  }, [])

  useEffect(() => { check() }, [check])

  return (
    <div className={styles.bar}>
      <div className={`${styles.dot} ${styles[status]}`} />
      <span className={styles.label}>Hugging Face</span>

      <select
        className={styles.select}
        value={model}
        onChange={(e) => onChange(e.target.value)}
      >
        {MODELS.map((m) => (
          <option key={m} value={m}>{m.split('/')[1]}</option>
        ))}
      </select>

      <span className={styles.statusText}>
        {status === 'ok' && '✓ API 토큰 확인됨'}
        {status === 'error' && '✗ backend/.env 에 HF_TOKEN을 설정하세요'}
        {status === 'checking' && '확인 중...'}
      </span>

      {status !== 'ok' && (
        <button className={styles.retryBtn} onClick={check}>다시 확인</button>
      )}
    </div>
  )
}
