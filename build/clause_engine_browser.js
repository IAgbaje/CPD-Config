// =====================================================================
// CLAUSE ENGINE — token-stream parse + render with automatic numbering
// Designed to run in browser (real DOM) and under jsdom for testing.
// Exposes: parseClauseTokens, renderClauseFromTokens, tokensText
// `document` must be available in scope.
// =====================================================================

// (escHtml + textToSafeHtml are defined earlier in the page)

const CELL_NUM_RE  = /^\s*\d+(?:\.\d+)+\.?\s*$/;
const PARA_NUM_RE  = /^\s*(\d+(?:\.\d+)+)\s+([\s\S]*)$/;

function directText(el) {
  let t = '';
  el.childNodes.forEach(n => {
    if (n.nodeType === 3) t += n.textContent;
    else if (n.nodeType === 1 && n.tagName !== 'TABLE') t += n.textContent;
  });
  return t.replace(/\s+/g, ' ').trim();
}
function fullText(el) { return el.textContent.replace(/\s+/g, ' ').trim(); }

function directRows(table) {
  // <tr> that belong to THIS table (not nested tables)
  const rows = [];
  table.querySelectorAll('tr').forEach(tr => {
    if (tr.closest('table') === table) rows.push(tr);
  });
  return rows;
}
function directCells(tr) {
  return Array.from(tr.children).filter(c => c.tagName === 'TD' || c.tagName === 'TH');
}

// Parse a child table (inside a sub-clause cell, or following a para sub-clause)
// into a list of child tokens: {type:'sub',text} | {type:'def',term,text} | {type:'rawrow',html}
function parseChildTable(table) {
  const out = [];
  directRows(table).forEach(tr => {
    const tds = directCells(tr);
    if (tds.length >= 2) {
      const first = tds[0];
      if (CELL_NUM_RE.test(first.textContent)) {
        out.push({ type: 'sub', text: directText(tds[1]) });
        return;
      }
      const style = (first.getAttribute('style') || '');
      if (/font-weight:\s*bold/i.test(style) || first.querySelector('b')) {
        out.push({ type: 'def', term: fullText(first), text: fullText(tds[1]) });
        return;
      }
    }
    out.push({ type: 'rawrow', html: tr.outerHTML });
  });
  return out;
}

// Parse a sub-clause-text cell into {text (before nested table), children, tail (after)}
function parseSubCell(cell) {
  let text = '', tail = '', children = [];
  let seenTable = false;
  cell.childNodes.forEach(n => {
    if (n.nodeType === 1 && n.tagName === 'TABLE') {
      if (!seenTable) { children = parseChildTable(n); seenTable = true; }
      else { // second nested table — fold into children to avoid loss
        children = children.concat(parseChildTable(n));
      }
    } else {
      const t = (n.nodeType === 3 ? n.textContent : n.textContent);
      if (!seenTable) text += t; else tail += t;
    }
  });
  return {
    text: text.replace(/\s+/g, ' ').trim(),
    tail: tail.replace(/\s+/g, ' ').trim(),
    children,
  };
}

// Classify a top-level table
function classifyTable(table) {
  const rows = directRows(table);
  let hasNumCell = false, hasDefRow = false, hasOther = false;
  rows.forEach(tr => {
    const tds = directCells(tr);
    if (tds.length >= 2 && CELL_NUM_RE.test(tds[0].textContent)) { hasNumCell = true; return; }
    if (tds.length >= 2) {
      const style = tds[0].getAttribute('style') || '';
      if (/font-weight:\s*bold/i.test(style) || tds[0].querySelector('b')) { hasDefRow = true; return; }
    }
    hasOther = true;
  });
  if (hasNumCell && !hasOther) return 'sub';
  if (hasDefRow && !hasNumCell && !hasOther) return 'def';
  return 'raw';
}

function parseClauseTokens(html) {
  const wrap = document.createElement('div');
  wrap.innerHTML = html;
  const nodes = Array.from(wrap.childNodes);
  const tokens = [];
  let i = 0;

  function nextElement(from) {
    for (let k = from; k < nodes.length; k++) {
      if (nodes[k].nodeType === 1) return k;
      if (nodes[k].nodeType === 3 && nodes[k].textContent.trim()) return -1; // real text blocks lookahead
    }
    return -1;
  }

  while (i < nodes.length) {
    const node = nodes[i];
    if (node.nodeType === 3) {
      if (node.textContent.trim()) tokens.push({ type: 'raw', html: escHtml(node.textContent) });
      i++; continue;
    }
    if (node.nodeType !== 1) { i++; continue; }

    const tag = node.tagName;
    const cls = node.getAttribute('class') || '';

    if (tag === 'P' && /legal-text/.test(cls)) {
      const m = node.textContent.match(PARA_NUM_RE);
      if (m) {
        const sub = { type: 'sub', style: 'para', text: m[2].replace(/\s+/g, ' ').trim(), children: [] };
        // consume the following table (children) if present
        const k = nextElement(i + 1);
        if (k !== -1 && nodes[k].tagName === 'TABLE') {
          sub.children = parseChildTable(nodes[k]);
          // mark consumed nodes between i+1..k as skipped
          for (let z = i + 1; z <= k; z++) nodes[z] = { nodeType: 9 }; // sentinel: ignore
        }
        tokens.push(sub);
        i++; continue;
      }
      tokens.push({ type: 'raw', html: node.outerHTML });
      i++; continue;
    }

    if (tag === 'TABLE') {
      const kind = classifyTable(node);
      if (kind === 'sub') {
        directRows(node).forEach(tr => {
          const tds = directCells(tr);
          const parsed = parseSubCell(tds[1]);
          tokens.push({ type: 'sub', style: 'row', text: parsed.text, tail: parsed.tail, children: parsed.children });
        });
      } else if (kind === 'def') {
        directRows(node).forEach(tr => {
          const tds = directCells(tr);
          tokens.push({ type: 'def', term: fullText(tds[0]), text: fullText(tds[1]) });
        });
      } else {
        tokens.push({ type: 'raw', html: node.outerHTML });
      }
      i++; continue;
    }

    tokens.push({ type: 'raw', html: node.outerHTML });
    i++;
  }

  return tokens;
}

// ---- RENDER ----
function renderChildTable(children, parentNum) {
  if (!children || !children.length) return '';
  // numbered children
  const numbered = children.filter(c => c.type === 'sub');
  const defs = children.filter(c => c.type === 'def');
  const rawrows = children.filter(c => c.type === 'rawrow');
  let html = '';
  if (numbered.length) {
    html += '<table border="0" cellpadding="0" cellspacing="0" style="width: 100%; margin-top: 5px;">';
    let j = 0;
    children.forEach(c => {
      if (c.type === 'sub') {
        j++;
        html += '<tr><td style="width: 35px; vertical-align: top;">' + parentNum + '.' + j +
                '</td><td style="vertical-align: top; padding-bottom: 5px;">' + textToSafeHtml(c.text) + '</td></tr>';
      } else if (c.type === 'rawrow') {
        html += c.html;
      }
    });
    html += '</table>';
  }
  if (defs.length) {
    html += '<table border="0" cellpadding="0" cellspacing="0" style="width: 100%; border-spacing: 0 10px; margin-top: 8px;" class="legal-text">';
    defs.forEach(d => {
      html += '<tr><td style="width: 160px; font-weight: bold; vertical-align: top;">' + textToSafeHtml(d.term) +
              '</td><td>' + textToSafeHtml(d.text) + '</td></tr>';
    });
    html += '</table>';
  }
  return html;
}

// state.C is clause render number. Returns {html, subCount}
function renderClauseFromTokens(tokens, clauseNum) {
  const C = clauseNum;
  let sub = 0;
  let html = '';
  let i = 0;
  while (i < tokens.length) {
    const tok = tokens[i];
    if (tok.type === 'raw') { html += tok.html; i++; continue; }
    if (tok.type === 'def') {
      // group consecutive top-level defs
      const group = [];
      while (i < tokens.length && tokens[i].type === 'def') { group.push(tokens[i]); i++; }
      html += '<table border="0" cellpadding="0" cellspacing="0" style="width: 100%; border-spacing: 0 10px;" class="legal-text">';
      group.forEach(d => {
        html += '<tr><td style="width: 160px; font-weight: bold; vertical-align: top;">' + textToSafeHtml(d.term) +
                '</td><td>' + textToSafeHtml(d.text) + '</td></tr>';
      });
      html += '</table>';
      continue;
    }
    if (tok.type === 'sub') {
      if (tok.style === 'para') {
        sub++;
        const num = C + '.' + sub;
        html += '<p class="legal-text" style="margin-top: 10px; margin-bottom: 10px;">' + num + ' ' + textToSafeHtml(tok.text) + '</p>';
        html += renderChildTable(tok.children, num);
        i++; continue;
      }
      // group consecutive row subs into one table
      const group = [];
      while (i < tokens.length && tokens[i].type === 'sub' && tokens[i].style === 'row') { group.push(tokens[i]); i++; }
      html += '<table border="0" cellpadding="0" cellspacing="0" style="width: 100%;" class="legal-text">';
      group.forEach(s => {
        sub++;
        const num = C + '.' + sub;
        const tailHtml = s.tail ? ' ' + textToSafeHtml(s.tail) : '';
        html += '<tr><td class="sub-clause-num">' + num + '</td><td class="sub-clause-text">' +
                textToSafeHtml(s.text) + renderChildTable(s.children, num) + tailHtml + '</td></tr>';
      });
      html += '</table>';
      continue;
    }
    i++;
  }
  return html;
}

// Normalized text for round-trip verification
function tokensText(tokens) {
  return renderClauseFromTokens(tokens, 'X').replace(/<[^>]+>/g, ' ')
    .replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"')
    .replace(/\s+/g, ' ').trim();
}

