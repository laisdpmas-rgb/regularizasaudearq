class Html { constructor(s) { this.s = s; } toString() { return this.s; } }
const esc = (v) => String(v).replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
const parte = (v) => (v == null || v === false ? '' : Array.isArray(v) ? v.map(parte).join('') : v instanceof Html ? v.s : esc(v));

// html`<p>${valor}</p>`: tudo que entra é escapado, menos o que já saiu de outro html``.
export const html = (textos, ...valores) => new Html(textos.reduce((r, t, i) => r + parte(valores[i - 1]) + t));
