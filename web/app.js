'use strict';
async function post(path, payload) {
  const response = await fetch(path, {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(payload)});
  const data = await response.json();
  if (!response.ok) {
    const error = new Error(data.error || 'Ошибка соединения');
    error.status = response.status;
    throw error;
  }
  return data;
}
if (document.body.dataset.page === 'student') {
  const output = document.querySelector('#output');
  const form = document.querySelector('#terminal-form');
  const input = document.querySelector('#command');
  const prompt = document.querySelector('#prompt');
  const terminal = document.querySelector('#terminal-scroll');
  const history = new TerminalKeys.History();
  let nick = '', token = '', busy = false, waiting = false;

  // Only render SGR colours and bold. All text is inserted as text nodes;
  // other terminal control sequences are discarded, never interpreted as HTML.
  function ansiFragment(text) {
    const fragment = document.createDocumentFragment();
    const controls = /\x1b\[[0-?]*[ -/]*[@-~]|\x1b\](?:[^\x07\x1b]|\x1b(?!\\))*(?:\x07|\x1b\\)|\x1b[@-_]/g;
    let last = 0, colour = '', bold = false, match;
    function append(value) {
      if (!value) return;
      if (!colour && !bold) { fragment.append(document.createTextNode(value)); return; }
      const span = document.createElement('span');
      if (colour) span.classList.add('ansi-' + colour);
      if (bold) span.classList.add('ansi-bold');
      span.textContent = value;
      fragment.append(span);
    }
    while ((match = controls.exec(text)) !== null) {
      append(text.slice(last, match.index));
      const sgr = /^\x1b\[([\d;]*)m$/.exec(match[0]);
      if (sgr) {
        for (const code of (sgr[1] || '0').split(';').map(Number)) {
          if (code === 0) { colour = ''; bold = false; }
          else if (code === 1) bold = true;
          else if (code === 22) bold = false;
          else if (code === 39) colour = '';
          else if ((code >= 30 && code <= 37) || (code >= 90 && code <= 97)) colour = code;
        }
      }
      last = controls.lastIndex;
    }
    append(text.slice(last));
    return fragment;
  }
  function write(text) {
    if (text) {
      output.append(document.createTextNode('\n'));
      output.append(ansiFragment(text));
      output.append(document.createTextNode('\n'));
    }
    terminal.scrollTop = terminal.scrollHeight;
  }
  async function send(action, line = '') {
    return post('/api/student', {nick, token, action, line});
  }
  function sessionError(error, requestNick, requestToken) {
    if (error.status !== 403 || nick !== requestNick || token !== requestToken) return false;
    sessionStorage.removeItem('bashquest:' + nick);
    nick = ''; token = ''; waiting = false;
    prompt.textContent = 'ник $';
    write('\x1b[31mСессия больше недоступна. Возможно, она истекла или сервер перезапущен; прогресс мог быть потерян. Введите ник для входа.\x1b[0m');
    return true;
  }
  function render(data) {
    write(data.text);
    waiting = data.next;
    prompt.replaceChildren(ansiFragment(data.next ? 'Enter — следующее задание' : (data.prompt || '$')));
    if (data.quit) { nick = ''; token = ''; prompt.textContent = 'ник $'; }
    input.focus();
  }
  form.addEventListener('submit', async event => {
    event.preventDefault();
    if (busy) return;
    const line = input.value;
    input.value = '';
    if (line && nick && !waiting) history.add(line);
    busy = true;
    input.disabled = true;
    let requestNick = nick, requestToken = token;
    try {
      if (!nick) {
        const candidate = line.trim().toLowerCase();
        const saved = sessionStorage.getItem('bashquest:' + candidate) || '';
        const data = await post('/api/login', {nick: candidate, token: saved});
        nick = candidate; token = data.token;
        requestNick = nick; requestToken = token;
        sessionStorage.setItem('bashquest:' + nick, token);
        write('Вход: ' + nick);
        prompt.textContent = 'student@bash:~$';
        render(await send('open'));
      } else {
        if (!waiting) {
          output.append(document.createTextNode('\n'));
          for (const node of prompt.childNodes) output.append(node.cloneNode(true));
          output.append(document.createTextNode(' ' + line + '\n'));
        }
        render(await send('line', line));
      }
    } catch (error) {
      if (!requestNick || !sessionError(error, requestNick, requestToken)) write('\x1b[31mОшибка: ' + error.message + '\x1b[0m');
    }
    finally { busy = false; input.disabled = false; input.focus(); }
  });
  input.addEventListener('keydown', event => {
    if (event.isComposing) return;
    if (!event.ctrlKey && !event.altKey && !event.metaKey && !event.shiftKey &&
        (event.key === 'ArrowUp' || event.key === 'ArrowDown')) {
      event.preventDefault();
      input.value = event.key === 'ArrowUp' ? history.up(input.value) : history.down(input.value);
      input.setSelectionRange(input.value.length, input.value.length);
      return;
    }
    if (event.ctrlKey && !event.altKey && !event.metaKey && !event.shiftKey) {
      const result = TerminalKeys.edit(input.value, input.selectionStart, input.selectionEnd, event.key);
      if (result) {
        event.preventDefault();
        input.value = result.text;
        input.setSelectionRange(result.position, result.position);
      } else if (event.key.toLowerCase() === 'l') {
        event.preventDefault();
        output.replaceChildren();
      }
    }
  });
  terminal.addEventListener('click', () => {
    if (window.getSelection().isCollapsed && !busy) input.focus();
  });
  setInterval(async () => {
    if (!nick || busy) return;
    const requestNick = nick, requestToken = token;
    try { await send('heartbeat'); } catch (error) { sessionError(error, requestNick, requestToken); }
  }, 15000);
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
        const action = document.createElement('td');
        const button = document.createElement('button');
        button.textContent = 'Завершить';
        button.className = 'session-end';
        button.setAttribute('aria-label', 'Завершить сессию ' + row.nick);
        button.addEventListener('click', () => manage(row.nick, 'end'));
        action.append(button); tr.append(action);
        rows.append(tr);
      }
      document.querySelector('#empty').hidden = data.rows.length > 0;
      document.querySelector('#board-error').textContent = '';
    } catch (error) { document.querySelector('#board-error').textContent = error.message; }
  }
  async function manage(nick, action) {
    const question = action === 'delete'
      ? `Удалить все записи журнала для «${nick}» и завершить текущую сессию? Это нельзя отменить.`
      : `Завершить сессию «${nick}»? Прогресс сессии будет потерян, записи журнала сохранятся.`;
    if (!window.confirm(question)) return;
    const message = document.querySelector('#manage-message');
    try {
      const result = await post('/api/manage-student', {token, nick, action});
      message.textContent = action === 'delete'
        ? `Удалено записей: ${result.deleted_rows}. Сессия ${result.ended ? 'завершена' : 'не найдена'}.`
        : 'Сессия завершена. Записи журнала сохранены.';
      await refresh();
    } catch (error) { message.textContent = 'Ошибка: ' + error.message; }
  }
  document.querySelector('#delete-data').addEventListener('submit', async event => {
    event.preventDefault();
    await manage(document.querySelector('#delete-nick').value.trim(), 'delete');
  });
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
