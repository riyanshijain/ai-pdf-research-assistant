import { useState, useEffect } from 'react'
import ReactMarkdown from 'react-markdown'

function App() {
  // ===== STATES =====
  const [documents, setDocuments] = useState([])
  const [selectedDoc, setSelectedDoc] = useState('')
  const [uploading, setUploading] = useState(false)
  const [question, setQuestion] = useState('')
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(false)
  const [summary, setSummary] = useState('')
  const [summaryLoading, setSummaryLoading] = useState(false)
  const [mcqs, setMcqs] = useState([])              // backend se aayi MCQ list
  const [mcqLoading, setMcqLoading] = useState(false) // MCQ generate hone ka intezaar
  const [answers, setAnswers] = useState({})        // {questionIndex: chosenOptionIndex}

  // ===== PAGE LOAD: PDFs ki list =====
  useEffect(() => {
    fetch('http://localhost:8000/documents')
      .then((res) => res.json())
      .then((data) => setDocuments(data.documents))
  }, [])

  // ===== UPLOAD =====
  const handleUpload = async (e) => {
    const file = e.target.files[0]
    if (!file) return

    const formData = new FormData()
    formData.append('file', file)

    setUploading(true)
    try {
      const res = await fetch('http://localhost:8000/upload', {
        method: 'POST',
        body: formData,
      })
      if (!res.ok) throw new Error('Upload failed')

      const listRes = await fetch('http://localhost:8000/documents')
      const listData = await listRes.json()
      setDocuments(listData.documents)
      setSelectedDoc(file.name.replace('.pdf', ''))
    } catch (err) {
      alert(err.message)
    }
    setUploading(false)
  }

  // ===== CHAT =====
  const handleSend = async () => {
    if (!question.trim() || !selectedDoc) return

    const userMsg = { role: 'user', text: question }
    setMessages((prev) => [...prev, userMsg])
    setQuestion('')
    setLoading(true)

    try {
      const res = await fetch('http://localhost:8000/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question: userMsg.text, doc_name: selectedDoc }),
      })
      if (!res.ok) throw new Error('Chat failed')
      const data = await res.json()
      setMessages((prev) => [...prev, { role: 'bot', text: data.answer }])
    } catch (err) {
      setMessages((prev) => [...prev, { role: 'bot', text: 'Error: ' + err.message }])
    }
    setLoading(false)
  }

  // ===== SUMMARY =====
  const handleSummarize = async () => {
    if (!selectedDoc) return

    setSummary('')
    setSummaryLoading(true)

    try {
      const res = await fetch('http://localhost:8000/summarize', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ doc_name: selectedDoc }),
      })
      if (!res.ok) throw new Error('Summary failed')
      const data = await res.json()
      setSummary(data.summary)
    } catch (err) {
      setSummary('Error: ' + err.message)
    }
    setSummaryLoading(false)
  }

  // ===== MCQs: backend se questions mangna =====
  const handleMcqs = async () => {
    if (!selectedDoc) return

    setMcqs([])            // purane questions hatao
    setAnswers({})         // purane selections hatao
    setMcqLoading(true)

    try {
      const res = await fetch('http://localhost:8000/mcqs', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ doc_name: selectedDoc, count: 5 }),
      })
      if (!res.ok) throw new Error('MCQ failed')
      const data = await res.json()
      setMcqs(data.mcqs)
    } catch (err) {
      alert(err.message)
    }
    setMcqLoading(false)
  }

  // ===== MCQ: user ne option click kiya =====
  const handleAnswer = (qIndex, optIndex) => {
    if (answers[qIndex] !== undefined) return   // pehle jawab de diya to badalne mat do
    setAnswers((prev) => ({ ...prev, [qIndex]: optIndex }))
  }

  // ===== UI =====
  return (
    <div className="min-h-screen bg-gray-100 p-8">
      <h1 className="text-3xl font-bold text-blue-600">
        AI PDF Research Assistant
      </h1>

      {/* Upload */}
      <div className="mt-4">
        <input
          type="file"
          accept=".pdf"
          onChange={handleUpload}
          disabled={uploading}
        />
        {uploading && (
          <p className="mt-2 text-blue-600">
            Uploading... (5-10 seconds lag sakte hain)
          </p>
        )}
      </div>

      {/* Dropdown */}
      <select
        className="mt-4 p-2 border rounded"
        value={selectedDoc}
        onChange={(e) => setSelectedDoc(e.target.value)}
      >
        <option value="">Select a PDF</option>
        {documents.map((name) => (
          <option key={name} value={name}>{name}</option>
        ))}
      </select>

      <p className="mt-2 text-gray-600">Selected: {selectedDoc}</p>

      {/* Summary + MCQ buttons */}
      <button
        className="mt-4 px-4 py-2 bg-green-600 text-white rounded disabled:bg-gray-400"
        onClick={handleSummarize}
        disabled={summaryLoading || !selectedDoc}
      >
        {summaryLoading ? 'Summarizing...' : 'Summarize PDF'}
      </button>

      <button
        className="mt-4 ml-2 px-4 py-2 bg-purple-600 text-white rounded disabled:bg-gray-400"
        onClick={handleMcqs}
        disabled={mcqLoading || !selectedDoc}
      >
        {mcqLoading ? 'Generating...' : 'Generate MCQs'}
      </button>

      {/* Summary box */}
      {summary && (
        <div className="mt-4 bg-white rounded p-4">
          <h2 className="font-bold mb-2">Summary</h2>
          <ReactMarkdown>{summary}</ReactMarkdown>
        </div>
      )}

      {/* Quiz box */}
      {mcqs.length > 0 && (
        <div className="mt-4 bg-white rounded p-4">
          <h2 className="font-bold mb-3">Quiz</h2>
          {mcqs.map((mcq, qIndex) => (
            <div key={qIndex} className="mb-5">
              <p className="font-semibold">{qIndex + 1}. {mcq.question}</p>
              {mcq.options.map((opt, optIndex) => {
                const answered = answers[qIndex] !== undefined
                const isCorrect = optIndex === mcq.answer_index
                const isChosen = answers[qIndex] === optIndex

                let style = 'bg-gray-100 hover:bg-gray-200'
                if (answered && isCorrect) style = 'bg-green-200'
                else if (answered && isChosen) style = 'bg-red-200'

                return (
                  <button
                    key={optIndex}
                    className={'block w-full text-left p-2 mt-2 rounded ' + style}
                    onClick={() => handleAnswer(qIndex, optIndex)}
                  >
                    {opt}
                  </button>
                )
              })}
              {answers[qIndex] !== undefined && (
                <p className="text-sm text-gray-500 mt-1">Source: Page {mcq.page}</p>
              )}
            </div>
          ))}
        </div>
      )}

      {/* Chat window */}
      <div className="mt-6 bg-white rounded p-4 h-80 overflow-y-auto">
        {messages.map((m, i) => (
          <div
            key={i}
            className={m.role === 'user' ? 'text-right text-blue-700 mb-2' : 'text-left text-gray-800 mb-2'}
          >
            {m.role === 'bot' ? (
              <ReactMarkdown>{m.text}</ReactMarkdown>
            ) : (
              <p>{m.text}</p>
            )}
          </div>
        ))}
        {loading && <p className="text-gray-500">Thinking...</p>}
      </div>

      {/* Chat input */}
      <div className="mt-4 flex gap-2">
        <input
          type="text"
          className="flex-1 p-2 border rounded bg-white"
          placeholder="PDF ke baare mein sawal poochho..."
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && handleSend()}
          disabled={loading}
        />
        <button
          className="px-4 py-2 bg-blue-600 text-white rounded disabled:bg-gray-400"
          onClick={handleSend}
          disabled={loading || !selectedDoc}
        >
          Send
        </button>
      </div>
    </div>
  )
}

export default App                                      // App ko main.jsx mein use karne ke liye export