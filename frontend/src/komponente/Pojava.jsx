// Sadržaj se blago pojavi i podigne kad prvi put uđe u ekran; `red` daje malo kašnjenje (jedno za drugim)
import { useEffect, useRef, useState } from 'react'

export default function Pojava({ red = 0, kao: Element = 'div', className = '', children, ...ostalo }) {
  const ref = useRef(null)
  // Bez IntersectionObserver-a (stari pregledač) sadržaj je odmah vidljiv
  const [vidljivo, setVidljivo] = useState(typeof IntersectionObserver === 'undefined')

  useEffect(() => {
    const el = ref.current
    if (!el || vidljivo) return
    const posmatrac = new IntersectionObserver(
      (unosi) => {
        if (unosi.some((u) => u.isIntersecting)) {
          setVidljivo(true)
          posmatrac.disconnect()
        }
      },
      { threshold: 0.05 },
    )
    posmatrac.observe(el)
    return () => posmatrac.disconnect()
  }, [vidljivo])

  return (
    <Element
      ref={ref}
      className={`pojava ${vidljivo ? 'vidljivo' : ''} ${className}`}
      style={{ '--red': red }}
      {...ostalo}
    >
      {children}
    </Element>
  )
}
