'use strict';

// Word editing is independent of the browser and operating system. Shell
// punctuation separates words; Shift-modified selections stay native.
const TerminalKeys = (() => {
  function isWord(character) {
    return character !== undefined && /[\p{L}\p{N}_]/u.test(character);
  }
  function previousWord(text, position) {
    while (position > 0 && !isWord(text[position - 1])) position--;
    while (position > 0 && isWord(text[position - 1])) position--;
    return position;
  }
  function nextWord(text, position) {
    while (position < text.length && !isWord(text[position])) position++;
    while (position < text.length && isWord(text[position])) position++;
    return position;
  }
  function edit(text, start, end, key) {
    if (key === 'ArrowLeft') {
      const position = previousWord(text, start);
      return {text, position};
    }
    if (key === 'ArrowRight') {
      const position = nextWord(text, end);
      return {text, position};
    }
    if (key === 'Backspace') {
      const from = start === end ? previousWord(text, start) : start;
      return {text: text.slice(0, from) + text.slice(end), position: from};
    }
    if (key === 'Delete') {
      const to = start === end ? nextWord(text, end) : end;
      return {text: text.slice(0, start) + text.slice(to), position: start};
    }
    return null;
  }
  class History {
    constructor() { this.items = []; this.position = 0; this.draft = ''; }
    add(line) {
      if (line) this.items.push(line);
      this.position = this.items.length;
      this.draft = '';
    }
    up(current) {
      if (!this.items.length) return current;
      if (this.position === this.items.length) this.draft = current;
      this.position = Math.max(0, this.position - 1);
      return this.items[this.position];
    }
    down(current) {
      if (!this.items.length) return current;
      this.position = Math.min(this.items.length, this.position + 1);
      return this.position === this.items.length ? this.draft : this.items[this.position];
    }
  }
  return {edit, History};
})();
