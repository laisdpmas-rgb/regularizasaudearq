const PESOS_CNPJ = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2];
const digito = (soma) => (soma % 11 < 2 ? 0 : 11 - (soma % 11));

// Aceita CPF, CNPJ numérico e o CNPJ alfanumérico em vigor desde julho de 2026 (cada caractere vale código ASCII - 48).
export function documentoValido(texto) {
  const d = texto.toUpperCase().replace(/[.\-/\s]/g, '');
  if (/^(.)\1+$/.test(d)) return false;
  if (/^\d{11}$/.test(d)) {
    return [9, 10].every((n) => {
      let soma = 0;
      for (let i = 0; i < n; i++) soma += Number(d[i]) * (n + 1 - i);
      return digito(soma) === Number(d[n]);
    });
  }
  if (/^[0-9A-Z]{12}\d{2}$/.test(d)) {
    return [12, 13].every((n) => {
      let soma = 0;
      for (let i = 0; i < n; i++) soma += (d.charCodeAt(i) - 48) * PESOS_CNPJ[i + 13 - n];
      return digito(soma) === Number(d[n]);
    });
  }
  return false;
}
