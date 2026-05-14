import { useState, useEffect } from 'react'
import ReactMarkdown from 'react-markdown'

const Typewriter = ({ text, speed = 5, onComplete }) => {
  const [displayedText, setDisplayedText] = useState('')
  const [index, setIndex] = useState(0)

  useEffect(() => {
    if (index < text.length) {
      const timeout = setTimeout(() => {
        setDisplayedText((prev) => prev + text.charAt(index))
        setIndex((prev) => prev + 1)
      }, speed)
      return () => clearTimeout(timeout)
    } else if (onComplete) {
      onComplete()
    }
  }, [index, text, speed, onComplete])

  return <ReactMarkdown>{displayedText}</ReactMarkdown>
}

export default Typewriter
