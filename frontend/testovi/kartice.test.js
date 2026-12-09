// Kartice panela (D3): tastatura po obrascu WAI-ARIA za tabs
import { test } from 'node:test'
import assert from 'node:assert/strict'
import { indeksPoTipki } from '../src/tastaturaKartica.js'

test('strelice idu na susjednu karticu, u krug', () => {
  assert.equal(indeksPoTipki(0, 'ArrowRight', 4), 1)
  assert.equal(indeksPoTipki(3, 'ArrowRight', 4), 0)
  assert.equal(indeksPoTipki(0, 'ArrowLeft', 4), 3)
})

test('Home i End idu na prvu i posljednju; ostale tipke ništa ne mijenjaju', () => {
  assert.equal(indeksPoTipki(2, 'Home', 4), 0)
  assert.equal(indeksPoTipki(1, 'End', 4), 3)
  assert.equal(indeksPoTipki(1, 'Enter', 4), null)
  assert.equal(indeksPoTipki(0, 'ArrowRight', 0), null)
})
