const $ = (id) => document.getElementById(id);
const form = $('chatForm'), input = $('messageInput'), send = $('sendButton');
const messages = $('messages'), welcome = $('welcome');
let sessionId = sessionStorage.getItem('ultron_session_id');
function newId() {
  return 'web-' + Date.now() + '-' + Math.random().toString(36).slice(2);
}
if (!sessionId) { sessionId = newId(); sessionStorage.setItem('ultron_session_id', sessionId); }
function addMessage(role, text, isError = false) {
  welcome.style.display = 'none';
  const row = document.createElement('div'); row.className = 'message ' + role + (isError ? ' error' : '');
  const avatar = document.createElement('div'); avatar.className = 'avatar'; avatar.textContent = role === 'user' ? 'Y' : 'U';
  const bubble = document.createElement('div'); bubble.className = 'bubble'; bubble.textContent = text;
  row.append(avatar, bubble); messages.append(row); row.scrollIntoView({ behavior: 'smooth', block: 'end' });
}
async function checkStatus() {
  try {
    const r = await fetch('/api/status'); const s = await r.json();
    const online = s.mode === 'ONLINE'; $('mode').textContent = 'SYSTEM ' + (s.mode || 'UNKNOWN');
    $('providerStatus').textContent = s.online_configured ? 'AI provider configured' : (s.offline_operational ? 'Offline model available' : 'AI provider needs configuration');
    $('pulse').style.background = online ? '#55d6a3' : '#e0ad58';
  } catch { $('mode').textContent = 'SYSTEM UNAVAILABLE'; $('providerStatus').textContent = 'Start the local server'; }
}
form.addEventListener('submit', async (e) => {
  e.preventDefault(); const message = input.value.trim(); if (!message || send.disabled) return;
  addMessage('user', message); input.value = ''; input.style.height = 'auto'; send.disabled = true;
  const typing = document.createElement('div'); typing.className = 'typing'; typing.textContent = 'ULTRON is thinking…'; messages.append(typing);
  try {
    const r = await fetch('/api/chat', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ message, session_id: sessionId }) });
    const data = await r.json(); typing.remove();
    if (!r.ok) throw new Error(data.detail || 'Request failed');
    addMessage('assistant', data.reply);
  } catch (err) { typing.remove(); addMessage('assistant', 'Error: ' + err.message, true); }
  finally { send.disabled = false; input.focus(); }
});
input.addEventListener('input', () => { input.style.height = 'auto'; input.style.height = Math.min(input.scrollHeight, 150) + 'px'; });
input.addEventListener('keydown', (e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); form.requestSubmit(); } });
$('newChat').addEventListener('click', async () => {
  try { await fetch('/api/session/' + encodeURIComponent(sessionId), { method: 'DELETE' }); } catch { }
  sessionId = newId(); sessionStorage.setItem('ultron_session_id', sessionId); messages.replaceChildren(); welcome.style.display = 'block'; input.focus();
});
document.querySelectorAll('.suggestion').forEach(b => b.addEventListener('click', () => { input.value = b.textContent; form.requestSubmit(); }));
checkStatus();
