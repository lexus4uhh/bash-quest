'use strict';

// Exercise the student UI without requiring a browser or a running server.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

class Element {
  constructor() { this.childNodes = []; this.handlers = {}; this.value = ''; this.textContent = ''; }
  addEventListener(name, handler) { this.handlers[name] = handler; }
  append(node) { this.childNodes.push(node); }
  replaceChildren(...nodes) { this.childNodes = nodes; }
  focus() {}
  setAttribute() {}
  cloneNode() { return this; }
}

async function main() {
  const elements = Object.fromEntries(['#output', '#terminal-form', '#command', '#prompt', '#terminal-scroll'].map(id => [id, new Element()]));
  const storage = new Map();
  const responses = [];
  let heartbeat;
  const context = {
    document: {
      body: {dataset: {page: 'student'}},
      querySelector: id => elements[id],
      createTextNode: value => ({textContent: value, cloneNode() { return this; }}),
      createDocumentFragment: () => new Element(),
      createElement: () => Object.assign(new Element(), {classList: {add() {}}}),
    },
    TerminalKeys: {History: class { add() {} }},
    sessionStorage: {
      getItem: key => storage.get(key),
      setItem: (key, value) => storage.set(key, value),
      removeItem: key => storage.delete(key),
    },
    fetch: async () => responses.shift(),
    setInterval: fn => { heartbeat = fn; },
    window: {},
  };
  vm.runInNewContext(fs.readFileSync('web/app.js', 'utf8'), context);
  const reply = (status, data) => ({ok: status === 200, status, json: async () => data});
  const submit = async value => {
    elements['#command'].value = value;
    await elements['#terminal-form'].handlers.submit({preventDefault() {}});
  };

  responses.push(reply(200, {token: 'secret'}), reply(200, {text: 'task', prompt: '$'}));
  await submit('masha');
  assert.equal(storage.get('bashquest:masha'), 'secret');

  responses.push(reply(403, {error: 'expired'}));
  await heartbeat();
  assert.equal(storage.has('bashquest:masha'), false);
  assert.equal(elements['#prompt'].textContent, 'ник $');

  responses.push(reply(200, {token: 'new'}), reply(200, {text: 'new task', prompt: '$'}));
  await submit('masha');
  assert.equal(storage.get('bashquest:masha'), 'new');
  responses.push(reply(403, {error: 'expired'}));
  await submit('pwd');
  assert.equal(elements['#prompt'].textContent, 'ник $');
  assert.equal(storage.has('bashquest:masha'), false);
}

async function teacherControls() {
  const ids = ['#teacher-login', '#dashboard', '#rows', '#password', '#empty', '#board-error', '#error', '#delete-data', '#delete-nick', '#manage-message'];
  const elements = Object.fromEntries(ids.map(id => [id, new Element()]));
  const requests = [];
  let confirmed = false;
  const context = {
    document: {body: {dataset: {page: 'teacher'}}, querySelector: id => elements[id], createElement: () => new Element()},
    window: {confirm: () => confirmed},
    setInterval() {},
    fetch: async (path, options) => {
      requests.push({path, payload: JSON.parse(options.body)});
      const body = path === '/api/teacher' ? {token: 'teacher-token'}
        : path === '/api/board' ? {rows: [{nick: 'masha', task: 't1', atom: 'NAV.K', solved: 0, attempts: 0, hints: 0, online: true}]}
        : {ended: true, deleted_rows: 2};
      return {ok: true, status: 200, json: async () => body};
    },
  };
  vm.runInNewContext(fs.readFileSync('web/app.js', 'utf8'), context);
  await elements['#teacher-login'].handlers.submit({preventDefault() {}});
  const button = elements['#rows'].childNodes[0].childNodes[7].childNodes[0];
  await button.handlers.click();
  assert.equal(requests.filter(request => request.path === '/api/manage-student').length, 0);
  confirmed = true;
  await button.handlers.click();
  assert.equal(requests.find(request => request.path === '/api/manage-student').payload.action, 'end');
  elements['#delete-nick'].value = 'masha';
  await elements['#delete-data'].handlers.submit({preventDefault() {}});
  assert.equal(requests.filter(request => request.path === '/api/manage-student')[1].payload.action, 'delete');
  assert.match(elements['#manage-message'].textContent, /2/);
}

main().then(teacherControls).catch(error => { console.error(error); process.exitCode = 1; });
