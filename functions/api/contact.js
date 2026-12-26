// Example Cloudflare Pages Function: POST /api/contact
//
// Demonstrates validating a small form submission. It does not send email or
// store anything. To deliver messages, call your email provider's API using a
// key stored as a Pages environment variable (for example env.EMAIL_API_KEY).
// Never hard-code secrets in this file.

const MAX_LENGTH = 2000;

export async function onRequestPost({ request }) {
  let data;
  try {
    data = await request.json();
  } catch {
    return json({ ok: false, error: "Expected a JSON body." }, 400);
  }

  const name = String(data.name || "").trim();
  const email = String(data.email || "").trim();
  const message = String(data.message || "").trim();

  if (!name || !email || !message) {
    return json({ ok: false, error: "Name, email, and message are required." }, 400);
  }
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
    return json({ ok: false, error: "Please enter a valid email address." }, 400);
  }
  if (message.length > MAX_LENGTH) {
    return json({ ok: false, error: "Message is too long." }, 400);
  }

  // TODO: deliver the message using env.EMAIL_API_KEY or another provider.
  return json({ ok: true });
}

function json(body, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "content-type": "application/json; charset=utf-8" },
  });
}
