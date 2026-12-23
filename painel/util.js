// "2.900", "2900", "R$ 2.900,50" → centavos. Vazio → null. Texto que não é valor → NaN.
export function lerValor(texto) {
  const t = texto.replace(/R\$|\s/g, '');
  if (!t) return null;
  if (/^(\d{1,3}(\.\d{3})+|\d+)(,\d{1,2})?$/.test(t)) return Math.round(Number(t.replace(/\./g, '').replace(',', '.')) * 100);
  if (/^\d+\.\d{1,2}$/.test(t)) return Math.round(Number(t) * 100);
  return NaN;
}
export const mostrarValor = (centavos) =>
  centavos == null ? '' : (centavos / 100).toLocaleString('pt-BR', { minimumFractionDigits: centavos % 100 ? 2 : 0, maximumFractionDigits: 2 });
