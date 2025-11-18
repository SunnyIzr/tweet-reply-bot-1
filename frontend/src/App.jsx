import { useState } from 'react'

function App() {
  const [tweet, setTweet] = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    
    if (!tweet.trim()) return
    
    setLoading(true)
    setResult(null)
    
    try {
      const res = await fetch('http://localhost:8000/reply', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ tweet }),
      })
      
      const data = await res.json()
      setResult(data)
    } catch (error) {
      setResult({
        classification: 'ERROR',
        response: 'Error: Could not connect to the server'
      })
      console.error('Error:', error)
    } finally {
      setLoading(false)
    }
  }

  const getClassificationColor = (classification) => {
    switch (classification) {
      case 'COMPLIMENT':
        return '#10b981' // green
      case 'SUPPORT':
        return '#3b82f6' // blue
      case 'TROLL':
        return '#ef4444' // red
      default:
        return '#6b7280' // gray
    }
  }

  const getClassificationEmoji = (classification) => {
    switch (classification) {
      case 'COMPLIMENT':
        return '💚'
      case 'SUPPORT':
        return '🛟'
      case 'TROLL':
        return '🛡️'
      default:
        return '❓'
    }
  }

  return (
    <div className="app">
      <div className="chat-container">
        <h1>🤖 Tweet Reply Bot</h1>
        <p className="subtitle">Multi-agent system for intelligent tweet responses</p>
        
        <form onSubmit={handleSubmit} className="chat-form">
          <textarea
            value={tweet}
            onChange={(e) => setTweet(e.target.value)}
            placeholder="Paste a tweet to generate a reply..."
            className="tweet-input"
            disabled={loading}
            rows={3}
          />
          <button 
            type="submit" 
            className="send-button"
            disabled={loading || !tweet.trim()}
          >
            {loading ? '🔄 Analyzing...' : '✨ Generate Reply'}
          </button>
        </form>
        
        {result && (
          <div className="result-container">
            <div className="classification-badge" style={{ backgroundColor: getClassificationColor(result.classification) }}>
              {getClassificationEmoji(result.classification)} {result.classification}
            </div>
            <div className="response-section">
              <h3>Generated Reply:</h3>
              <p className="response-text">{result.response}</p>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

export default App

