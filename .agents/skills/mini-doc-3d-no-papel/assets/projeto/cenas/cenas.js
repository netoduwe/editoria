// Carrega fontes, tempos da voz e fotos, e monta as cenas na ordem.
import { N, prepara } from './base.js'
import { filme } from './filme.js'
const FOTOS = {}                                                        // nome: 'fotos/arquivo.jpg'  ->  dados.nome
export async function monta() {
  const f = 'motor/fontes/'; await N.carrega({ fontes: [['Inter', f + 'inter-400.ttf'], ['Anton', f + 'Anton-Regular.ttf'], ['Kaushan', f + 'script.ttf']], palavras: 'som/palavras.json', imagens: Object.entries(FOTOS) })
  for (const p of [600, 800]) { const x = new FontFace('Inter', `url(${f}inter-${p}.ttf)`, { weight: '' + p }); await x.load(); document.fonts.add(x) }
  prepara(); await filme()
}
