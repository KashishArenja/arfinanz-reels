// Netlify event function: runs automatically after every verified form submission.
// Creates/updates the contact in Brevo and opens a deal in the default pipeline ("Website-Anfragen", stage "Neu").
// Needs the environment variable BREVO_API_KEY (set in Netlify, never in code).

const API = 'https://api.brevo.com/v3';
const NEWSLETTER_LIST = 3; // Brevo list "Newsletter (Zins-Update & Tipps)"
const DOI_TEMPLATE = 1;    // Brevo template "Double Opt-in Newsletter" (tag optin)

const TOPIC = {
  health: 'Private Krankenversicherung', 'health-check': 'Private Krankenversicherung',
  basisrente: 'ETF + Steuer (Basisrente)', 'pension-check': 'ETF + Steuer (Basisrente)',
  avd: 'Altersvorsorgedepot', 'avd-check': 'Altersvorsorgedepot',
  'finance-check': 'Finanz-Check', 'finance-funnel': 'Baufinanzierung',
  'guide-download': 'PDF-Guide', 'rate-update': 'Zins-Update (Newsletter)', offer: 'Angebot'
};
const SKIP = new Set(['form-name', 'bot-field', 'ip', 'user_agent', 'referrer', 'name', 'email', 'phone', 'source', 'track', 'consent', 'meta', 'fbc', 'consent_text', 'marketing_text', 'consent_version', 'answers', 'page']);

// Meta Conversions API: tells Meta about a real lead, ONLY if the visitor ticked the optional "meta" box.
// Needs META_CAPI_TOKEN (set in Netlify, never in code). Dataset (pixel) ID of the business ad account.
const META_PIXEL = process.env.META_PIXEL_ID || '1946785459474646';
const LEAD_FORMS = /^(health-check|pension-check|avd-check|finance-check|finance-funnel)$/;
const crypto = require('crypto');
const sha = v => crypto.createHash('sha256').update(String(v).trim().toLowerCase()).digest('hex');
function normPhone(p) {
  let x = String(p || '').replace(/[^0-9+]/g, '');
  if (x.startsWith('+')) x = x.slice(1); else if (x.startsWith('00')) x = x.slice(2); else if (x.startsWith('0')) x = '49' + x.slice(1);
  return x.replace(/\D/g, '');
}
async function metaLead(payload, d, form, topic) {
  const token = process.env.META_CAPI_TOKEN;
  if (!token || String(d.meta || '').toLowerCase() !== 'yes' || !LEAD_FORMS.test(form)) return 'skip';
  const full = String(d.name || '').trim().split(/\s+/);
  const user = { em: [sha(d.email)] };
  const ph = normPhone(d.phone); if (ph.length >= 8) user.ph = [sha(ph)];
  if (full[0]) user.fn = [sha(full[0])];
  if (full.length > 1) user.ln = [sha(full[full.length - 1])];
  if (d.ip) user.client_ip_address = String(d.ip);
  if (d.user_agent) user.client_user_agent = String(d.user_agent);
  if (d.fbc) user.fbc = String(d.fbc);
  const body = { data: [{
    event_name: 'Lead', event_time: Math.floor(Date.now() / 1000), action_source: 'website',
    event_id: String(payload.id || ''), event_source_url: d.page || 'https://arfinanz.de/',
    user_data: user, custom_data: { content_category: topic, content_name: form }
  }] };
  if (process.env.META_TEST_CODE) body.test_event_code = process.env.META_TEST_CODE;
  const r = await fetch('https://graph.facebook.com/v21.0/' + META_PIXEL + '/events?access_token=' + encodeURIComponent(token), {
    method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body)
  });
  return r.status + ' ' + (await r.text()).slice(0, 200);
}

async function brevo(path, method, body, key) {
  const r = await fetch(API + path, {
    method,
    headers: { 'api-key': key, 'content-type': 'application/json', accept: 'application/json' },
    body: body ? JSON.stringify(body) : undefined
  });
  const text = await r.text();
  let json = null; try { json = text ? JSON.parse(text) : null; } catch (e) {}
  if (!r.ok) throw new Error(method + ' ' + path + ' -> ' + r.status + ' ' + text.slice(0, 300));
  return json;
}

exports.handler = async (event) => {
  const key = process.env.BREVO_API_KEY;
  if (!key) { console.log('BREVO_API_KEY missing'); return { statusCode: 200, body: 'no key' }; }

  const payload = (JSON.parse(event.body || '{}').payload) || {};
  const d = payload.data || {};
  const form = payload.form_name || d['form-name'] || '';
  const email = String(d.email || '').trim().toLowerCase();
  if (!email) return { statusCode: 200, body: 'no email' };

  const isChoice = /-choice$/.test(form);
  const isNewsletter = form === 'rate-update';
  const topic = TOPIC[d.track] || TOPIC[form.replace(/-choice$/, '')] || form;
  const full = String(d.name || '').trim();
  const [first, ...rest] = full.split(/\s+/);
  const details = Object.keys(d).filter(k => !SKIP.has(k) && d[k] !== '' && d[k] != null)
    .map(k => k + ': ' + (typeof d[k] === 'object' ? JSON.stringify(d[k]) : d[k])).join('\n');

  const attributes = { THEMA: topic };
  if (first) attributes.VORNAME = first;
  if (rest.length) attributes.NACHNAME = rest.join(' ');
  if (d.phone) attributes.TELEFON = String(d.phone);
  if (d.source) attributes.QUELLE = String(d.source).slice(0, 250);
  if (details && !isChoice) attributes.RECHNER_DETAILS = details.slice(0, 2000);

  if (!isChoice && !isNewsletter) {
    try { console.log('Meta CAPI', await metaLead(payload, d, form, topic)); } catch (e) { console.log('Meta CAPI error', String(e)); }
  }

  try {
    const created = await brevo('/contacts', 'POST', { email, attributes, updateEnabled: true }, key);
    let id = created && created.id;
    if (!id) id = (await brevo('/contacts/' + encodeURIComponent(email), 'GET', null, key)).id;

    if (isChoice) {
      // second step of a calculator: the visitor picked an offer -> note on the contact
      await brevo('/crm/notes', 'POST', { text: 'Auswahl im Rechner (' + topic + '):\n' + details, contactIds: [id] }, key);
    } else if (!isNewsletter) {
      const deal = await brevo('/crm/deals', 'POST', {
        name: (full || email) + ' – ' + topic,
        attributes: {},
        linkedContactsIds: [id]
      }, key);
      const text = ['Formular: ' + form + (d.page ? ' (' + d.page + ')' : ''), d.source ? 'Quelle: ' + d.source : '', d.phone ? 'Telefon: ' + d.phone : '', details].filter(Boolean).join('\n');
      if (deal && deal.id && text) await brevo('/crm/notes', 'POST', { text, contactIds: [id], dealIds: [deal.id] }, key);
    }
    // Newsletter: only with explicit consent, via double opt-in (confirmation email, then list "Newsletter")
    const wantsNews = isNewsletter || String(d.marketing || '').toLowerCase() === 'yes';
    if (wantsNews) {
      const c = await brevo('/contacts/' + encodeURIComponent(email), 'GET', null, key);
      if (!(c.listIds || []).includes(NEWSLETTER_LIST)) {
        await brevo('/contacts/doubleOptinConfirmation', 'POST', {
          email, includeListIds: [NEWSLETTER_LIST], templateId: DOI_TEMPLATE,
          redirectionUrl: 'https://arfinanz.de/?subscribed=1'
        }, key);
        console.log('DOI sent', form);
      }
    }
    console.log('Brevo ok', form, id);
  } catch (e) {
    // never fail the submission itself – the email notification still goes out
    console.log('Brevo error', String(e));
  }
  return { statusCode: 200, body: 'ok' };
};
