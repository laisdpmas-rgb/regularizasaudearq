import { html } from './html.mjs';

// Sem EMAIL_REMETENTE vale o endereço de teste da Resend, que só entrega ao e-mail dono da conta.
export async function enviarEmail({ para, assunto, paragrafos, botao, responder }) {
  const chave = process.env.RESEND_API_KEY;
  if (!chave) throw new Error('RESEND_API_KEY não configurada');
  const r = await fetch('https://api.resend.com/emails', {
    method: 'POST',
    signal: AbortSignal.timeout(10_000),
    headers: { Authorization: `Bearer ${chave}`, 'Content-Type': 'application/json', 'User-Agent': 'propostas/1.0' },
    body: JSON.stringify({
      from: process.env.EMAIL_REMETENTE || 'Regulariza Saúde <onboarding@resend.dev>',
      to: [para],
      subject: assunto,
      ...(responder ? { reply_to: responder } : {}),
      text: [...paragrafos, ...(botao ? [`${botao.texto}: ${botao.url}`] : [])].join('\n\n'),
      html: String(html`<!doctype html><html lang="pt-BR"><body style="margin:0;background:#F3F0E8;padding:32px 16px;font-family:Arial,sans-serif;font-size:16px;line-height:1.6;color:#1F221C"><div style="max-width:560px;margin:0 auto">
<p style="font-size:18px;color:#2F3B2E;font-weight:bold;margin:0 0 24px">Regulariza Saúde</p>
${paragrafos.map((p) => html`<p style="margin:0 0 16px">${p}</p>`)}
${botao && html`<p style="margin:28px 0"><a href="${botao.url}" style="background:#A9482A;color:#FBF8F2;padding:14px 26px;border-radius:999px;text-decoration:none;display:inline-block">${botao.texto}</a></p>`}
</div></body></html>`),
    }),
  });
  if (!r.ok) throw new Error(`Resend ${r.status}: ${(await r.text()).slice(0, 300)}`);
}
