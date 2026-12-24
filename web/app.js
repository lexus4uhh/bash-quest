'use strict';
async function post(path, payload) {
  const response = await fetch(path, {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(payload)});
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || 'Ошибка соединения');
  return data;
}
if (document.body.dataset.page === 'student') {
  const output = document.querySelector('#output');
  const form = document.querySelector('#terminal-form');
  const input = document.querySelector('#command');
  const prompt = document.querySelector('#prompt');
  const history = [];
  let position = 0, nick = '', token = '', busy = false, waiting = false;
  output.textContent = output.textContent.replaceAll('\\n', '\n');
  function write(text) {
    if (text) output.textContent += '\n' + text + '\n';
    const body = document.querySelector('.terminal-body');
    body.scrollTop = body.scrollHeight;
  }
  async function send(action, line = '') {
    return post('/api/student', {nick, token, action, line});
  }
  function render(data) {
    write(data.text);
    waiting = data.next;
    prompt.textContent = data.next ? 'Enter — следующее задание' : (data.prompt || '$');
    if (data.quit) { nick = ''; token = ''; prompt.textContent = 'ник $'; }
    input.focus();
  }
  form.addEventListener('submit', async event => {
    event.preventDefault();
    if (busy) return;
    const line = input.value;
    input.value = '';
    if (line && nick) { history.push(line); position = history.length; }
    busy = true;
    input.disabled = true;
    try {
      if (!nick) {
        const candidate = line.trim().toLowerCase();
        const saved = sessionStorage.getItem('bashquest:' + candidate) || '';
        const data = await post('/api/login', {nick: candidate, token: saved});
        nick = candidate; token = data.token;
        sessionStorage.setItem('bashquest:' + nick, token);
        write('Вход: ' + nick);
        render(await send('open'));
      } else {
        if (!waiting) write(prompt.textContent + ' ' + line);
        render(await send('line', line));
      }
    } catch (error) { write('Ошибка: ' + error.message); }
    finally { busy = false; input.disabled = false; input.focus(); }
  });
  input.addEventListener('keydown', event => {
    if (event.key === 'ArrowUp' && history.length) { event.preventDefault(); position = Math.max(0, position - 1); input.value = history[position]; }
    if (event.key === 'ArrowDown' && history.length) { event.preventDefault(); position = Math.min(history.length, position + 1); input.value = history[position] || ''; }
  });
  setInterval(async () => { if (nick && !busy) { try { await send('heartbeat'); } catch (_) {} } }, 15000);
} else {
  const login = document.querySelector('#teacher-login');
  const dashboard = document.querySelector('#dashboard');
  const rows = document.querySelector('#rows');
  let token = '';
  async function refresh() {
    try {
      const data = await post('/api/board', {token});
      rows.replaceChildren();
      for (const row of data.rows) {
        const tr = document.createElement('tr');
        for (const value of [row.nick, row.task, row.atom, row.solved, row.attempts, row.hints, row.online ? 'В сети' : 'Нет связи']) {
          const td = document.createElement('td'); td.textContent = value; tr.append(td);
        }
        rows.append(tr);
      }
      document.querySelector('#empty').hidden = data.rows.length > 0;
      document.querySelector('#board-error').textContent = '';
    } catch (error) { document.querySelector('#board-error').textContent = error.message; }
  }
  login.addEventListener('submit', async event => {
    event.preventDefault();
    try {
      const data = await post('/api/teacher', {password: document.querySelector('#password').value});
      token = data.token; document.querySelector('#password').value = '';
      login.hidden = true; dashboard.hidden = false;
      await refresh(); setInterval(refresh, 5000);
    } catch (error) { document.querySelector('#error').textContent = error.message; }
  });
}
