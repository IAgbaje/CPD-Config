#!/usr/bin/env python3
"""Build Zedvance Clause Editor v3 — plain-text sub-clause editors in left panel."""
import json, os

REPO_PATH = "/root/.claude/uploads/9fc73028-3c47-58b7-827d-fb12bd40b843/835d06f8-clause_repository.json"
MANIFEST_PATH = "/root/.claude/uploads/9fc73028-3c47-58b7-827d-fb12bd40b843/80f97f54-manifest.json"
OUT_PATH = "/home/user/CPD-Config/index.html"

with open(REPO_PATH, "r", encoding="utf-8") as f:
    repo_raw = f.read()
with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
    manifest_raw = f.read()

repo = json.loads(repo_raw)
manifest = json.loads(manifest_raw)
print(f"Repository: {len(repo['documents'])} variants")
print(f"Manifest:   {len(manifest['families'])} families")

repo_js = json.dumps(repo_raw)
manifest_js = json.dumps(manifest_raw)

# Clause token engine (parse + render with automatic numbering).
# Injected verbatim (its braces are literal, not f-string fields).
ENGINE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "clause_engine_browser.js")
with open(ENGINE_PATH, "r", encoding="utf-8") as f:
    engine_js = f.read()

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Zedvance Clause Editor — Phase 1</title>
<link href="https://fonts.googleapis.com/css2?family=Cormorant:ital,wght@0,300..700;1,300..700&family=Outfit:wght@100..900&display=swap" rel="stylesheet" />
<style>
/* ===== RESET & BASE ===== */
*, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}

body {{
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  background: #f0f2f5;
  color: #1a1a2e;
  height: 100vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}}

/* ===== ACTION BAR ===== */
#action-bar {{
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 20px;
  background: #1d202c;
  flex-shrink: 0;
  border-bottom: 2px solid #5a27a6;
}}
.brand {{ font-size: 14px; font-weight: 700; color: #fff; margin-right: 6px; }}
.brand span {{ color: #9b59f5; }}
.btn {{
  padding: 7px 14px; border: none; border-radius: 4px;
  cursor: pointer; font-size: 13px; font-weight: 600;
  transition: opacity 0.15s; font-family: inherit;
}}
.btn:hover {{ opacity: 0.85; }}
.btn:disabled {{ opacity: 0.4; cursor: not-allowed; }}
.btn-primary {{ background: #5a27a6; color: #fff; }}
.btn-secondary {{ background: #e8e0ff; color: #5a27a6; }}
.btn-outline {{ background: transparent; color: #aaa; border: 1px solid #444; }}
.info-note {{ font-size: 11px; color: #777; margin-left: auto; max-width: 360px; line-height: 1.45; }}

/* ===== LAYOUT ===== */
#main-layout {{ display: flex; flex: 1; overflow: hidden; }}

/* ===== PANEL A — left ===== */
#panel-a {{
  width: 320px; min-width: 260px;
  background: #fff;
  border-right: 1px solid #e0e0e0;
  display: flex; flex-direction: column;
  overflow: hidden; flex-shrink: 0;
}}

/* Selector zone — always visible */
#selector-zone {{
  padding: 14px 14px 12px;
  border-bottom: 1px solid #eee;
  flex-shrink: 0;
}}
#selector-zone label {{
  display: block; font-size: 10px; font-weight: 700;
  color: #888; text-transform: uppercase; letter-spacing: 0.7px; margin-bottom: 4px;
}}
#selector-zone select {{
  width: 100%; padding: 7px 9px; border: 1px solid #ddd; border-radius: 4px;
  font-size: 12px; background: #fafafa; color: #1a1a2e;
  margin-bottom: 9px; cursor: pointer; font-family: inherit;
}}
#selector-zone select:focus {{ outline: none; border-color: #5a27a6; }}
#btn-load {{
  width: 100%; padding: 9px; background: #5a27a6; color: #fff;
  border: none; border-radius: 4px; font-size: 13px; font-weight: 600;
  cursor: pointer; font-family: inherit;
}}
#btn-load:hover {{ background: #4a1e96; }}
#btn-load:disabled {{ opacity: 0.45; cursor: not-allowed; }}

/* ===== LIST MODE ===== */
#list-mode {{
  display: flex;
  flex-direction: column;
  flex: 1;
  overflow: hidden;
}}

/* Renumber warning */
#renumber-warning {{
  display: none;
  background: #fff8e1; border-left: 3px solid #ffc107;
  border-radius: 0 4px 4px 0;
  padding: 8px 28px 8px 10px; font-size: 11px; color: #7a5800;
  margin: 6px 14px; position: relative; line-height: 1.45; flex-shrink: 0;
}}
#renumber-warning .dismiss {{
  position: absolute; top: 5px; right: 7px;
  background: none; border: none; cursor: pointer; font-size: 14px; color: #7a5800;
}}

#no-doc-msg {{
  padding: 20px 14px; color: #bbb; font-size: 12px; text-align: center; flex-shrink: 0;
}}

/* Section navigator list */
#section-list {{
  flex: 1; overflow-y: auto; padding: 4px 0;
}}
.nav-item {{
  display: flex; align-items: center; gap: 6px;
  padding: 5px 10px; border-bottom: 1px solid #f5f5f5;
  cursor: default; transition: background 0.1s;
  user-select: none; min-height: 36px;
}}
.nav-item:hover {{ background: #f8f5ff; }}
.nav-item.excluded-row {{ opacity: 0.45; }}

.toggle-btn {{
  flex-shrink: 0; width: 30px; height: 17px;
  border-radius: 9px; border: none; cursor: pointer; position: relative;
  transition: background 0.2s;
}}
.toggle-btn.included {{ background: #5a27a6; }}
.toggle-btn.excluded {{ background: #ccc; }}
.toggle-btn::after {{
  content: ''; position: absolute; width: 13px; height: 13px;
  border-radius: 50%; background: #fff; top: 2px; transition: left 0.2s;
}}
.toggle-btn.included::after {{ left: 14px; }}
.toggle-btn.excluded::after {{ left: 2px; }}

.nav-num {{
  font-size: 10px; font-weight: 700; color: #9b59f5;
  min-width: 18px; flex-shrink: 0; text-align: center;
}}
.nav-num.dim {{ color: #bbb; }}

.nav-title {{ flex: 1; font-size: 12px; color: #333; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
.nav-title.italic {{ font-style: italic; color: #888; font-size: 11px; }}

.nav-edit-btn {{
  flex-shrink: 0; padding: 3px 8px; font-size: 11px; font-weight: 600;
  background: #f0ebff; color: #5a27a6; border: 1px solid #d4c0ff;
  border-radius: 3px; cursor: pointer; font-family: inherit;
  white-space: nowrap;
}}
.nav-edit-btn:hover {{ background: #e0d0ff; }}

/* Change log */
#changelog-zone {{
  padding: 12px 14px; border-top: 1px solid #eee;
  background: #fafafa; flex-shrink: 0;
}}
#changelog-zone h4 {{
  font-size: 10px; font-weight: 700; text-transform: uppercase;
  letter-spacing: 0.7px; color: #888; margin-bottom: 8px;
}}
#changelog-zone input, #changelog-zone textarea {{
  width: 100%; padding: 6px 8px; border: 1px solid #ddd; border-radius: 4px;
  font-size: 12px; font-family: inherit; margin-bottom: 7px;
  background: #fff; color: #333; resize: vertical;
}}
#changelog-zone input:focus, #changelog-zone textarea:focus {{
  outline: none; border-color: #9b59f5;
}}
#changelog-zone textarea {{ min-height: 50px; }}

/* ===== EDIT MODE ===== */
#edit-mode {{
  display: none;
  flex-direction: column;
  flex: 1;
  overflow: hidden;
}}

#edit-mode-header {{
  display: flex; align-items: center; gap: 8px;
  padding: 10px 12px;
  background: #f8f5ff; border-bottom: 1px solid #e0d8ff;
  flex-shrink: 0;
}}
#btn-back {{
  background: #fff; border: 1px solid #ddd; border-radius: 4px;
  padding: 4px 10px; font-size: 12px; cursor: pointer; color: #555;
  font-family: inherit; flex-shrink: 0;
}}
#btn-back:hover {{ background: #f0ebff; border-color: #9b59f5; color: #5a27a6; }}
#edit-mode-heading {{
  font-size: 12px; font-weight: 700; color: #5a27a6;
  flex: 1; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}}

#edit-mode-body {{ flex: 1; overflow-y: auto; padding: 12px 14px; }}

.edit-field-group {{ margin-bottom: 14px; }}
.edit-field-label {{
  font-size: 10px; font-weight: 700; color: #9b59f5;
  text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 4px;
  display: flex; align-items: center; justify-content: space-between;
}}
.edit-field-sublabel {{ font-size: 9px; color: #bbb; font-weight: 400; text-transform: none; letter-spacing: 0; }}
.edit-title-input {{
  width: 100%; padding: 7px 9px; border: 1px solid #ddd; border-radius: 4px;
  font-size: 13px; font-weight: 600; font-family: inherit;
  color: #1a1a2e; background: #fff;
}}
.edit-title-input:focus {{ outline: none; border-color: #9b59f5; }}
.edit-subclause-textarea {{
  width: 100%; padding: 7px 9px; border: 1px solid #ddd; border-radius: 4px;
  font-size: 12px; line-height: 1.55; font-family: inherit;
  color: #333; background: #fff; resize: vertical; min-height: 64px;
}}
.edit-subclause-textarea:focus {{ outline: none; border-color: #9b59f5; box-shadow: 0 0 0 2px rgba(155,89,245,0.12); }}
.edit-var-hint {{
  font-size: 10px; color: #aaa; margin-top: 3px; line-height: 1.4;
}}
.edit-no-units {{
  font-size: 12px; color: #bbb; padding: 8px 0; font-style: italic;
}}
.edit-section-sep {{
  border: none; border-top: 1px solid #eee; margin: 12px 0;
}}
.update-badge {{
  display: inline-block; font-size: 9px; color: #22c55e; margin-left: 6px;
  opacity: 0; transition: opacity 0.3s;
}}
.update-badge.show {{ opacity: 1; }}

/* ===== PANEL B — right, read-only preview ===== */
#panel-b {{
  flex: 1; overflow: hidden; display: flex; flex-direction: column; background: #e5e8ed;
}}
#preview-toolbar {{
  display: none; align-items: center; gap: 8px; padding: 6px 14px;
  background: #f0ebff; border-bottom: 1px solid #d4c0ff;
  font-size: 11px; color: #5a27a6; flex-shrink: 0;
}}
#preview-wrap {{ flex: 1; overflow-y: auto; padding: 24px; }}
#preview-pane {{
  background: #ffffff; max-width: 860px; margin: 0 auto;
  padding: 50px; box-shadow: 0 2px 16px rgba(0,0,0,0.12); min-height: 1100px;
  font-family: "Outfit", sans-serif; font-optical-sizing: auto;
  font-weight: 400; font-style: normal;
  font-variant-ligatures: none; -webkit-font-variant-ligatures: none;
  font-feature-settings: "liga" 0; text-rendering: geometricPrecision;
  color: #454448;
}}
#preview-pane table {{ border: 0; border-collapse: collapse; mso-table-lspace: 0pt; mso-table-rspace: 0pt; }}
#preview-pane table td {{ border-collapse: collapse; }}
#preview-pane .legal-text {{ font-size: 13px; line-height: 20px; }}
#preview-pane .section-header {{
  font-size: 14px; font-weight: bold; padding: 25px 0 10px 0;
  border-bottom: 1px solid #eeeeee; text-transform: uppercase;
  page-break-after: avoid; color: #454448;
}}
#preview-pane .sub-clause-num {{ width: 45px; font-weight: 600; vertical-align: top; padding-top: 5px; }}
#preview-pane .sub-clause-text {{ padding: 5px 0 10px 0; vertical-align: top; }}
#preview-pane .indent-list {{ padding-left: 20px; margin-top: 5px; margin-bottom: 5px; }}

/* Highlight the clause being edited */
.clause-block.editing-highlight {{
  border-left: 3px solid #9b59f5;
  padding-left: 8px;
  border-radius: 2px;
}}

/* Empty state */
#empty-state {{
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  min-height: 500px; color: #bbb; text-align: center;
}}
#empty-state h2 {{ font-size: 22px; margin-bottom: 8px; color: #ccc; font-weight: 400; }}
#empty-state p {{ font-size: 13px; }}

/* Print */
@media print {{
  body * {{ visibility: hidden; }}
  #preview-pane, #preview-pane * {{ visibility: visible; }}
  #preview-pane {{
    position: absolute; left: 0; top: 0;
    width: 100%; box-shadow: none; padding: 0; margin: 0; max-width: none;
  }}
  @page {{ margin: 50px; }}
  * {{ letter-spacing: 0.1px !important; font-variant-ligatures: none !important; -webkit-font-variant-ligatures: none !important; }}
  .no-print {{ display: none !important; }}
}}

::-webkit-scrollbar {{ width: 6px; height: 6px; }}
::-webkit-scrollbar-track {{ background: transparent; }}
::-webkit-scrollbar-thumb {{ background: #ccc; border-radius: 3px; }}
</style>
</head>
<body>

<!-- Action bar -->
<div id="action-bar" class="no-print">
  <span class="brand">Zedvance <span>Clause Editor</span></span>
  <button class="btn btn-secondary no-print" id="btn-export-html" disabled>Export HTML</button>
  <button class="btn btn-outline no-print" id="btn-download-pdf" disabled>Download PDF</button>
  <span class="info-note no-print">Click <strong>Edit</strong> on any clause to edit its text. Variables like <code>{{Business_Name}}</code> are preserved.</span>
</div>

<div id="main-layout">

  <!-- Panel A: Navigator -->
  <div id="panel-a" class="no-print">

    <!-- Selector always visible -->
    <div id="selector-zone">
      <label for="family-select">Document Family</label>
      <select id="family-select">
        <option value="">— Select family —</option>
        <option value="CFA">Credit Facility Agreement</option>
        <option value="Guarantor">Guarantor Agreement</option>
        <option value="Landed">Landed Collateral Agreement</option>
        <option value="NetWorth">Statement of Net Worth</option>
      </select>
      <label for="variant-select">Variant</label>
      <select id="variant-select" disabled>
        <option value="">— Select variant —</option>
      </select>
      <button id="btn-load" disabled>Load Document</button>
    </div>

    <!-- LIST MODE -->
    <div id="list-mode">
      <div id="renumber-warning">
        <strong>Numbering updated automatically.</strong> Clause and sub-clause numbers were recalculated. Cross-references written in the text (e.g. &ldquo;as specified in Clause 6&rdquo;) are NOT auto-updated — please review them.
        <button class="dismiss" id="btn-dismiss-warning">&#x2715;</button>
      </div>
      <div id="no-doc-msg">Select a family and variant above, then click <strong>Load Document</strong>.</div>
      <div id="section-list" style="display:none;"></div>
      <div id="changelog-zone" style="display:none;">
        <h4>Change Log (export only)</h4>
        <input type="text" id="editor-name" placeholder="Editor name" autocomplete="off" />
        <textarea id="change-summary" placeholder="Change summary / reason"></textarea>
      </div>
    </div>

    <!-- EDIT MODE -->
    <div id="edit-mode">
      <div id="edit-mode-header">
        <button id="btn-back">&#8592; List</button>
        <span id="edit-mode-heading">Edit Clause</span>
      </div>
      <div id="edit-mode-body"></div>
    </div>

  </div>

  <!-- Panel B: Read-only preview -->
  <div id="panel-b">
    <div id="preview-toolbar" class="no-print">
      <span id="preview-toolbar-msg">&#9998; Editing clause — changes appear live in the preview</span>
    </div>
    <div id="preview-wrap">
      <div id="preview-pane">
        <div id="empty-state">
          <h2>No document loaded</h2>
          <p>Select a family and variant from the left panel,<br>then click <strong>Load Document</strong>.</p>
        </div>
      </div>
    </div>
  </div>

</div>

<script>
// =====================================================================
// EMBEDDED DATA
// =====================================================================
const CLAUSE_REPOSITORY = JSON.parse({repo_js});
const MANIFEST          = JSON.parse({manifest_js});

// =====================================================================
// STATE
// =====================================================================
let appState = {{
  variantKey: null,
  doc: null,
  isNetWorth: false,
  preamble: '',
  clauses: [],   // {{num, title, content, origHtml, tokens, rawFallback, included}}
  execution: '',
  oathBlock: '',
  oathUnits: [],
  editingClauseIdx: -1,  // -1 = list mode, -99 = oath block
  dirty: false,          // true once any edit/add/remove/toggle happens
}};

// =====================================================================
// UTILITIES
// =====================================================================
function padZ(n) {{ return String(n).padStart(2, '0'); }}
function nowISO() {{
  const d = new Date(), off = -d.getTimezoneOffset();
  const s = off >= 0 ? '+' : '-';
  const h = padZ(Math.floor(Math.abs(off) / 60)), m = padZ(Math.abs(off) % 60);
  return d.getFullYear() + '-' + padZ(d.getMonth()+1) + '-' + padZ(d.getDate()) +
    'T' + padZ(d.getHours()) + ':' + padZ(d.getMinutes()) + ':' + padZ(d.getSeconds()) + s+h+':'+m;
}}
function nowStamp() {{
  const d = new Date();
  return d.getFullYear() + padZ(d.getMonth()+1) + padZ(d.getDate()) +
    '-' + padZ(d.getHours()) + padZ(d.getMinutes());
}}
function escHtml(s) {{
  return String(s)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}}
function textToSafeHtml(text) {{
  // Escape HTML, then bold {{variable}} patterns
  const esc = escHtml(text);
  return esc.replace(/\{{([^}}]+)\}}/g, '<b>{{$1}}</b>');
}}
function hasEdits() {{
  return !!appState.dirty;
}}

// =====================================================================
// PARSE EDITABLE UNITS FROM HTML
// Picks up: (1) p.legal-text not inside a table  (2) td.sub-clause-text cells
// Both types are returned in a flat ordered array.
// =====================================================================
function parseClauseUnits(html) {{
  const wrap = document.createElement('div');
  wrap.innerHTML = html;
  const units = [];

  // Intro paragraphs (p.legal-text not nested inside a table)
  wrap.querySelectorAll('p.legal-text').forEach(p => {{
    if (!p.closest('table')) {{
      units.push({{ num: '¶', text: p.textContent.trim(), hasNested: false, type: 'intro' }});
    }}
  }});

  // Sub-clause cells
  wrap.querySelectorAll('td.sub-clause-text').forEach(cell => {{
    const row = cell.closest('tr');
    const numCell = row ? row.querySelector('td:first-child') : null;
    const num = numCell ? numCell.textContent.trim() : '—';
    let text = '';
    cell.childNodes.forEach(node => {{
      if (node.nodeType === 3) text += node.textContent;
      else if (node.nodeType === 1 && node.tagName !== 'TABLE') text += node.textContent;
    }});
    units.push({{ num, text: text.trim(), hasNested: !!cell.querySelector('table'), type: 'cell' }});
  }});

  return units;
}}

// =====================================================================
// REBUILD HTML FROM EDITED UNITS
// =====================================================================
function rebuildClauseHtml(originalHtml, units) {{
  const wrap = document.createElement('div');
  wrap.innerHTML = originalHtml;

  const introParagraphs = Array.from(wrap.querySelectorAll('p.legal-text')).filter(p => !p.closest('table'));
  const textCells = wrap.querySelectorAll('td.sub-clause-text');

  let introIdx = 0, cellIdx = 0;
  units.forEach(unit => {{
    if (unit.type === 'intro') {{
      const p = introParagraphs[introIdx++];
      if (p) p.innerHTML = textToSafeHtml(unit.text);
    }} else {{
      const cell = textCells[cellIdx++];
      if (!cell) return;
      // Update number cell if we have a num
      const row = cell.closest('tr');
      if (row && unit.num !== undefined) {{
        const numCell = row.querySelector('td:first-child');
        if (numCell && numCell !== cell) numCell.textContent = unit.num;
      }}
      const nestedTable = cell.querySelector('table');
      const toRemove = [];
      cell.childNodes.forEach(n => {{
        if (n.nodeType !== 1 || n.tagName !== 'TABLE') toRemove.push(n);
      }});
      toRemove.forEach(n => n.remove());
      const span = document.createElement('span');
      span.innerHTML = textToSafeHtml(unit.text);
      if (nestedTable) cell.insertBefore(span, nestedTable);
      else cell.appendChild(span);
    }}
  }});

  return wrap.innerHTML;
}}

// =====================================================================
// CLAUSE TOKEN ENGINE (automatic numbering) — injected verbatim
// =====================================================================
{engine_js}

// Compare letters-only text of original HTML vs token round-trip (safety net)
function tokenTextMatches(originalHtml, tokens, clauseNum) {{
  const d1 = document.createElement('div'); d1.innerHTML = originalHtml;
  const d2 = document.createElement('div'); d2.innerHTML = renderClauseFromTokens(tokens, clauseNum);
  const letters = s => s.toLowerCase().replace(/[^a-z]/g, '');
  return letters(d1.textContent) === letters(d2.textContent);
}}

// Integer render number for a clause (position among included clauses)
function getRenderNumInt(idx) {{
  let n = 0;
  for (let i = 0; i <= idx; i++) {{ if (appState.clauses[i].included) n++; }}
  return appState.clauses[idx].included ? n : n + 1;
}}

// =====================================================================
// SELECTOR
// =====================================================================
const familySelect  = document.getElementById('family-select');
const variantSelect = document.getElementById('variant-select');
const btnLoad       = document.getElementById('btn-load');

familySelect.addEventListener('change', () => {{
  const fam = familySelect.value;
  variantSelect.innerHTML = '<option value="">— Select variant —</option>';
  variantSelect.disabled = true; btnLoad.disabled = true;
  if (!fam || !MANIFEST.families[fam]) return;
  MANIFEST.families[fam].variants.forEach(v => {{
    const o = document.createElement('option');
    o.value = v.key; o.textContent = v.label;
    variantSelect.appendChild(o);
  }});
  variantSelect.disabled = false;
}});
variantSelect.addEventListener('change', () => {{ btnLoad.disabled = !variantSelect.value; }});
btnLoad.addEventListener('click', () => {{
  const key = variantSelect.value;
  if (!key) return;
  if (appState.variantKey && hasEdits()) {{
    if (!confirm('You have unsaved edits. Loading a new document will discard them. Continue?')) return;
  }}
  loadVariant(key);
}});

// =====================================================================
// LOAD VARIANT
// =====================================================================
function loadVariant(key) {{
  const doc = CLAUSE_REPOSITORY.documents[key];
  if (!doc) {{ alert('Variant not found: ' + key); return; }}

  appState.variantKey = key;
  appState.doc = doc;
  appState.isNetWorth = doc.meta.family === 'NetWorth';
  appState.editingClauseIdx = -1;

  if (appState.isNetWorth) {{
    appState.oathBlock = doc.oath_block_html || '';
    appState.oathUnits = parseClauseUnits(appState.oathBlock);
    appState.preamble = '';
    appState.execution = '';
    appState.clauses = [];
  }} else {{
    appState.oathUnits = [];
    appState.preamble  = doc.preamble_html || '';
    appState.execution = doc.execution_html || '';
    appState.oathBlock = '';
    appState.clauses = doc.clauses.map(c => {{
      const tokens = parseClauseTokens(c.content_html);
      // Safety: verify the token round-trip preserves the clause's text (letters only).
      // If not, fall back to raw (view-only) so no legal text is ever lost.
      const rawFallback = !tokenTextMatches(c.content_html, tokens, c.num);
      return {{
        num: c.num, title: c.title,
        content: c.content_html,
        origHtml: c.content_html,
        tokens: tokens,
        rawFallback: rawFallback,
        included: true,
      }};
    }});
  }}

  appState.dirty = false;
  hideRenumberWarning();
  renderPreview();
  renderNavigator();
  showListMode();

  document.getElementById('list-mode').style.display     = 'flex';
  document.getElementById('changelog-zone').style.display = 'block';
  document.getElementById('section-list').style.display  = 'block';
  document.getElementById('no-doc-msg').style.display    = 'none';
  document.getElementById('btn-export-html').disabled    = false;
  document.getElementById('btn-download-pdf').disabled   = false;
}}

// =====================================================================
// PREVIEW RENDER (read-only)
// =====================================================================
function renderPreview() {{
  const pane = document.getElementById('preview-pane');
  pane.innerHTML = '';

  if (!appState.variantKey) {{
    pane.innerHTML = '<div id="empty-state"><h2>No document loaded</h2><p>Select a family and variant from the left panel.</p></div>';
    return;
  }}

  if (appState.isNetWorth) {{
    const d = document.createElement('div');
    d.innerHTML = appState.oathBlock;
    d.dataset.block = 'oath';
    pane.appendChild(d);
    return;
  }}

  // Preamble
  const pre = document.createElement('div');
  pre.innerHTML = appState.preamble;
  pre.dataset.block = 'preamble';
  pane.appendChild(pre);

  // Clauses
  let renderNum = 0;
  appState.clauses.forEach((c, i) => {{
    const blockDiv = document.createElement('div');
    blockDiv.className = 'clause-block' + (i === appState.editingClauseIdx ? ' editing-highlight' : '');
    blockDiv.id = 'clause-block-' + i;
    if (!c.included) blockDiv.style.display = 'none';

    const heading = document.createElement('div');
    heading.className = 'section-header';
    heading.id = 'clause-heading-' + i;
    const numForClause = c.included ? (renderNum + 1) : (renderNum + 1);
    if (c.included) {{ renderNum++; heading.textContent = renderNum + '. ' + c.title; }}

    // Regenerate clause HTML with automatic numbering (unless raw fallback)
    c.content = c.rawFallback ? c.origHtml : renderClauseFromTokens(c.tokens, numForClause);

    const content = document.createElement('div');
    content.innerHTML = c.content;
    content.dataset.block = 'clause-content';
    content.dataset.clauseIdx = String(i);

    blockDiv.appendChild(heading);
    blockDiv.appendChild(content);
    pane.appendChild(blockDiv);
  }});

  // Execution
  const exec = document.createElement('div');
  exec.innerHTML = appState.execution;
  exec.dataset.block = 'execution';
  pane.appendChild(exec);
}}

// =====================================================================
// NAVIGATOR (list mode)
// =====================================================================
function renderNavigator() {{
  const list = document.getElementById('section-list');
  list.innerHTML = '';

  if (appState.isNetWorth) {{
    list.appendChild(makeOathNavItem());
    return;
  }}

  list.appendChild(makeStaticNavItem('Preamble (parties & recitals)', 'P'));
  appState.clauses.forEach((c, i) => list.appendChild(makeClauseNavItem(i)));
  list.appendChild(makeStaticNavItem('Execution / signature block', 'E'));
}}

function makeStaticNavItem(label, badge) {{
  const row = document.createElement('div');
  row.className = 'nav-item';
  row.innerHTML = `
    <span class="nav-num dim">${{badge}}</span>
    <span class="nav-title italic">${{label}}</span>
    <span style="font-size:10px;color:#ccc;flex-shrink:0;">view only</span>
  `;
  return row;
}}

function makeOathNavItem() {{
  const row = document.createElement('div');
  row.className = 'nav-item';

  const badge = document.createElement('span');
  badge.className = 'nav-num';
  badge.textContent = '≡';
  row.appendChild(badge);

  const title = document.createElement('span');
  title.className = 'nav-title';
  title.textContent = 'Oath Document';
  row.appendChild(title);

  const editBtn = document.createElement('button');
  editBtn.className = 'nav-edit-btn';
  editBtn.textContent = '✏ Edit';
  editBtn.title = 'Edit oath block text';
  editBtn.addEventListener('click', e => {{ e.stopPropagation(); showOathEditor(); }});
  row.appendChild(editBtn);

  return row;
}}

function makeClauseNavItem(idx) {{
  const c = appState.clauses[idx];
  const row = document.createElement('div');
  row.className = 'nav-item' + (c.included ? '' : ' excluded-row');
  row.id = 'nav-item-' + idx;

  // Toggle button
  const toggle = document.createElement('button');
  toggle.className = 'toggle-btn ' + (c.included ? 'included' : 'excluded');
  toggle.title = c.included ? 'Click to exclude this clause' : 'Click to include this clause';
  toggle.addEventListener('click', e => {{ e.stopPropagation(); toggleClause(idx); }});
  row.appendChild(toggle);

  // Number
  const numEl = document.createElement('span');
  numEl.className = 'nav-num' + (c.included ? '' : ' dim');
  numEl.id = 'nav-num-' + idx;
  numEl.textContent = c.included ? getRenderNum(idx) : '–';
  row.appendChild(numEl);

  // Title
  const titleEl = document.createElement('span');
  titleEl.className = 'nav-title';
  titleEl.textContent = c.title;
  titleEl.id = 'nav-title-' + idx;
  row.appendChild(titleEl);

  // Edit button
  const editBtn = document.createElement('button');
  editBtn.className = 'nav-edit-btn';
  editBtn.textContent = '✏ Edit';
  editBtn.title = 'Edit clause text';
  editBtn.addEventListener('click', e => {{ e.stopPropagation(); showClauseEditor(idx); }});
  row.appendChild(editBtn);

  return row;
}}

function getRenderNum(idx) {{
  let n = 0;
  for (let i = 0; i <= idx; i++) {{ if (appState.clauses[i].included) n++; }}
  return appState.clauses[idx].included ? String(n) : '–';
}}

// =====================================================================
// SHOW / HIDE MODES
// =====================================================================
function showListMode() {{
  document.getElementById('list-mode').style.display = 'flex';
  document.getElementById('edit-mode').style.display = 'none';
  document.getElementById('preview-toolbar').style.display = 'none';
  appState.editingClauseIdx = -1;
  // remove editing highlight
  document.querySelectorAll('.clause-block.editing-highlight').forEach(el => {{
    el.classList.remove('editing-highlight');
  }});
}}

function showOathEditor() {{
  appState.editingClauseIdx = -99;
  document.getElementById('list-mode').style.display = 'none';
  document.getElementById('edit-mode').style.display = 'flex';
  document.getElementById('preview-toolbar').style.display = 'flex';
  document.getElementById('edit-mode-heading').textContent = 'Edit: Oath Document';
  buildOathEditorUI();
}}

function showClauseEditor(idx) {{
  appState.editingClauseIdx = idx;
  document.getElementById('list-mode').style.display = 'none';
  document.getElementById('edit-mode').style.display = 'flex';
  document.getElementById('preview-toolbar').style.display = 'flex';

  // Highlight clause in preview
  document.querySelectorAll('.clause-block.editing-highlight').forEach(el => {{
    el.classList.remove('editing-highlight');
  }});
  const block = document.getElementById('clause-block-' + idx);
  if (block) {{
    block.classList.add('editing-highlight');
    block.scrollIntoView({{ behavior: 'smooth', block: 'start' }});
  }}

  buildClauseEditorUI(idx);
}}

// =====================================================================
// BUILD EDITOR UI FOR A CLAUSE
// =====================================================================
let debounceTimer = null;
function schedulePreviewUpdate(idx) {{
  clearTimeout(debounceTimer);
  debounceTimer = setTimeout(() => applyClauseEdits(idx), 300);
}}

function markDirty() {{ appState.dirty = true; }}

function focusLastTextarea() {{
  const container = document.getElementById('edit-mode-body');
  container.scrollTop = container.scrollHeight;
  const tas = container.querySelectorAll('textarea');
  if (tas.length) tas[tas.length - 1].focus();
}}

function refreshEditor(idx) {{
  buildClauseEditorUI(idx);
  applyClauseEdits(idx);
}}

// -- small UI builders --
function makeSpacer() {{ const s = document.createElement('span'); s.style.flex = '1'; return s; }}

function makeAddBtn(label, fn) {{
  const b = document.createElement('button'); b.type = 'button'; b.textContent = label;
  b.style.cssText = 'flex:1;padding:8px;background:#f0ebff;color:#5a27a6;border:1px dashed #9b59f5;border-radius:4px;font-size:12px;font-weight:600;cursor:pointer;font-family:inherit;';
  b.addEventListener('mouseenter', () => b.style.background = '#e8dcff');
  b.addEventListener('mouseleave', () => b.style.background = '#f0ebff');
  b.addEventListener('click', fn);
  return b;
}}
function makeMiniBtn(label, fn) {{
  const b = document.createElement('button'); b.type = 'button'; b.textContent = label;
  b.style.cssText = 'background:#f5f0ff;color:#7a4fc0;border:1px dashed #c9b0f0;border-radius:3px;padding:3px 8px;font-size:10px;cursor:pointer;font-family:inherit;';
  b.addEventListener('click', fn);
  return b;
}}
function makeRemoveBtn(title, fn) {{
  const b = document.createElement('button'); b.type = 'button'; b.textContent = '✕';
  b.title = title;
  b.style.cssText = 'background:transparent;border:1px solid #e0d0f0;color:#999;border-radius:3px;padding:0 7px;font-size:11px;cursor:pointer;font-family:inherit;line-height:1.7;';
  b.addEventListener('mouseenter', () => {{ b.style.background = '#fff0f0'; b.style.borderColor = '#e08080'; b.style.color = '#c00'; }});
  b.addEventListener('mouseleave', () => {{ b.style.background = 'transparent'; b.style.borderColor = '#e0d0f0'; b.style.color = '#999'; }});
  b.addEventListener('click', fn);
  return b;
}}
function autoTextarea(value, oninput) {{
  const ta = document.createElement('textarea');
  ta.className = 'edit-subclause-textarea';
  ta.value = value || '';
  ta.rows = Math.min(Math.max(2, Math.ceil((value || '').length / 60)), 8);
  ta.addEventListener('input', () => oninput(ta.value));
  return ta;
}}

// -- cards --
function makeChildCard(idx, ti, ci, ch, num) {{
  const box = document.createElement('div');
  box.style.cssText = 'margin:6px 0 6px 18px;padding:6px 0 6px 10px;border-left:2px solid #e8dcff;';
  const row = document.createElement('div'); row.style.cssText = 'display:flex;align-items:center;gap:6px;margin-bottom:3px;';
  const badge = document.createElement('span');
  badge.style.cssText = 'background:#e8dcff;color:#5a27a6;border-radius:3px;padding:0 6px;font-size:9px;font-weight:700;';
  badge.textContent = num;
  row.appendChild(badge); row.appendChild(makeSpacer());
  row.appendChild(makeRemoveBtn('Remove ' + num, () => removeChild(idx, ti, ci)));
  box.appendChild(row);
  box.appendChild(autoTextarea(ch.text, v => {{ ch.text = v; markDirty(); schedulePreviewUpdate(idx); }}));
  return box;
}}
function makeChildDefCard(idx, ti, ci, ch) {{
  const box = document.createElement('div');
  box.style.cssText = 'margin:6px 0 6px 18px;padding:6px 0 6px 10px;border-left:2px solid #e8dcff;';
  const row = document.createElement('div'); row.style.cssText = 'display:flex;align-items:center;gap:6px;margin-bottom:3px;';
  const badge = document.createElement('span');
  badge.style.cssText = 'background:#e8dcff;color:#5a27a6;border-radius:3px;padding:0 6px;font-size:9px;font-weight:700;';
  badge.textContent = 'def';
  row.appendChild(badge); row.appendChild(makeSpacer());
  row.appendChild(makeRemoveBtn('Remove definition', () => removeChild(idx, ti, ci)));
  box.appendChild(row);
  const term = document.createElement('input');
  term.type = 'text'; term.className = 'edit-title-input'; term.style.marginBottom = '4px';
  term.value = ch.term || ''; term.placeholder = 'Term';
  term.addEventListener('input', () => {{ ch.term = term.value; markDirty(); schedulePreviewUpdate(idx); }});
  box.appendChild(term);
  box.appendChild(autoTextarea(ch.text, v => {{ ch.text = v; markDirty(); schedulePreviewUpdate(idx); }}));
  return box;
}}
function makeSubCard(idx, ti, tok, num) {{
  const group = document.createElement('div'); group.className = 'edit-field-group';
  const labelRow = document.createElement('div'); labelRow.className = 'edit-field-label';
  labelRow.style.cssText = 'display:flex;align-items:center;gap:6px;';
  const badge = document.createElement('span');
  badge.style.cssText = 'background:#5a27a6;color:#fff;border-radius:3px;padding:1px 7px;font-size:10px;font-weight:700;';
  badge.textContent = num;
  labelRow.appendChild(badge); labelRow.appendChild(makeSpacer());
  labelRow.appendChild(makeRemoveBtn('Remove sub-clause ' + num, () => removeToken(idx, ti)));
  group.appendChild(labelRow);

  group.appendChild(autoTextarea(tok.text, v => {{ tok.text = v; markDirty(); schedulePreviewUpdate(idx); }}));

  let child = 0;
  (tok.children || []).forEach((ch, ci) => {{
    if (ch.type === 'sub') {{ child++; group.appendChild(makeChildCard(idx, ti, ci, ch, num + '.' + child)); }}
    else if (ch.type === 'def') {{ group.appendChild(makeChildDefCard(idx, ti, ci, ch)); }}
    else {{
      const n = document.createElement('div');
      n.style.cssText = 'font-size:10px;color:#bbb;font-style:italic;margin:4px 0 4px 18px;';
      n.textContent = '• preserved row';
      group.appendChild(n);
    }}
  }});

  if (tok.tail !== undefined && tok.tail !== '') {{
    const tl = document.createElement('div'); tl.style.cssText = 'margin-top:6px;';
    const tlab = document.createElement('div'); tlab.className = 'edit-field-sublabel';
    tlab.style.marginBottom = '3px'; tlab.textContent = '…continued text (after the list above)';
    tl.appendChild(tlab);
    tl.appendChild(autoTextarea(tok.tail, v => {{ tok.tail = v; markDirty(); schedulePreviewUpdate(idx); }}));
    group.appendChild(tl);
  }}

  const nrow = document.createElement('div'); nrow.style.cssText = 'display:flex;gap:6px;margin-top:8px;margin-left:18px;';
  nrow.appendChild(makeMiniBtn('+ nested item', () => addChild(idx, ti, 'sub')));
  nrow.appendChild(makeMiniBtn('+ definition', () => addChild(idx, ti, 'def')));
  group.appendChild(nrow);
  return group;
}}
function makeDefCard(idx, ti, tok) {{
  const group = document.createElement('div'); group.className = 'edit-field-group';
  const labelRow = document.createElement('div'); labelRow.className = 'edit-field-label';
  labelRow.style.cssText = 'display:flex;align-items:center;gap:6px;';
  const badge = document.createElement('span');
  badge.style.cssText = 'background:#efe7ff;color:#5a27a6;border-radius:3px;padding:1px 7px;font-size:10px;font-weight:700;';
  badge.textContent = 'Definition';
  labelRow.appendChild(badge); labelRow.appendChild(makeSpacer());
  labelRow.appendChild(makeRemoveBtn('Remove definition', () => removeToken(idx, ti)));
  group.appendChild(labelRow);
  const term = document.createElement('input');
  term.type = 'text'; term.className = 'edit-title-input'; term.style.marginBottom = '4px';
  term.value = tok.term || ''; term.placeholder = 'Term (e.g. "Borrower")';
  term.addEventListener('input', () => {{ tok.term = term.value; markDirty(); schedulePreviewUpdate(idx); }});
  group.appendChild(term);
  group.appendChild(autoTextarea(tok.text, v => {{ tok.text = v; markDirty(); schedulePreviewUpdate(idx); }}));
  return group;
}}

function buildClauseEditorUI(idx) {{
  const c = appState.clauses[idx];
  const container = document.getElementById('edit-mode-body');
  container.innerHTML = '';
  const C = getRenderNumInt(idx);
  const cnumLabel = c.included ? C : '–';
  document.getElementById('edit-mode-heading').textContent = 'Clause ' + cnumLabel + ': ' + c.title;

  // Title
  const titleGroup = document.createElement('div');
  titleGroup.className = 'edit-field-group';
  titleGroup.innerHTML = '<div class="edit-field-label">Clause Title <span class="edit-field-sublabel">Heading shown in document</span></div>';
  const titleInput = document.createElement('input');
  titleInput.type = 'text'; titleInput.className = 'edit-title-input';
  titleInput.value = c.title; titleInput.placeholder = 'Clause heading...';
  titleInput.addEventListener('input', () => {{
    c.title = titleInput.value; markDirty();
    const navTitle = document.getElementById('nav-title-' + idx);
    if (navTitle) navTitle.textContent = titleInput.value;
    const h = document.getElementById('clause-heading-' + idx);
    if (h && c.included) h.textContent = C + '. ' + titleInput.value;
    document.getElementById('edit-mode-heading').textContent = 'Clause ' + cnumLabel + ': ' + titleInput.value;
  }});
  titleGroup.appendChild(titleInput);
  container.appendChild(titleGroup);

  const sep = document.createElement('hr'); sep.className = 'edit-section-sep';
  container.appendChild(sep);

  if (c.rawFallback) {{
    const msg = document.createElement('div'); msg.className = 'edit-no-units';
    msg.innerHTML = 'This clause uses a special layout and is shown as <b>view-only</b> to protect its formatting. You can still include/exclude it from the navigator.';
    container.appendChild(msg);
    return;
  }}

  const hint = document.createElement('div');
  hint.style.cssText = 'font-size:11px;color:#888;margin-bottom:10px;line-height:1.5;';
  hint.innerHTML = 'Numbers update automatically. Use <code style="background:#f0ebff;padding:1px 4px;border-radius:2px;font-size:10px;">{{Variable_Name}}</code> for placeholders — auto-bolded on export.';
  container.appendChild(hint);

  let sub = 0;
  c.tokens.forEach((tok, ti) => {{
    if (tok.type === 'raw') {{
      const note = document.createElement('div');
      note.style.cssText = 'font-size:10px;color:#bbb;font-style:italic;margin:6px 0;padding:5px 8px;background:#fafafa;border:1px dashed #eee;border-radius:4px;';
      note.textContent = '• Fixed block (heading/address) — preserved as-is';
      container.appendChild(note);
    }} else if (tok.type === 'def') {{
      container.appendChild(makeDefCard(idx, ti, tok));
    }} else if (tok.type === 'sub') {{
      sub++;
      container.appendChild(makeSubCard(idx, ti, tok, C + '.' + sub));
    }}
  }});

  const addRow = document.createElement('div');
  addRow.style.cssText = 'display:flex;gap:8px;margin-top:14px;';
  addRow.appendChild(makeAddBtn('+ Add sub-clause', () => addSubClause(idx)));
  addRow.appendChild(makeAddBtn('+ Add definition', () => addDef(idx)));
  container.appendChild(addRow);
}}

// -- token operations --
function removeToken(idx, ti) {{
  appState.clauses[idx].tokens.splice(ti, 1);
  markDirty(); refreshEditor(idx);
}}
function removeChild(idx, ti, ci) {{
  appState.clauses[idx].tokens[ti].children.splice(ci, 1);
  markDirty(); refreshEditor(idx);
}}
function addChild(idx, ti, kind) {{
  const tok = appState.clauses[idx].tokens[ti];
  if (!tok.children) tok.children = [];
  tok.children.push(kind === 'def' ? {{ type: 'def', term: '', text: '' }} : {{ type: 'sub', text: '' }});
  markDirty(); refreshEditor(idx); focusLastTextarea();
}}
function addSubClause(idx) {{
  const c = appState.clauses[idx];
  let at = c.tokens.length;
  for (let i = c.tokens.length - 1; i >= 0; i--) {{ if (c.tokens[i].type === 'sub') {{ at = i + 1; break; }} }}
  c.tokens.splice(at, 0, {{ type: 'sub', style: 'row', text: '', tail: '', children: [] }});
  markDirty(); refreshEditor(idx); focusLastTextarea();
}}
function addDef(idx) {{
  const c = appState.clauses[idx];
  let at = c.tokens.length;
  for (let i = c.tokens.length - 1; i >= 0; i--) {{ if (c.tokens[i].type === 'def') {{ at = i + 1; break; }} }}
  c.tokens.splice(at, 0, {{ type: 'def', term: '', text: '' }});
  markDirty(); refreshEditor(idx); focusLastTextarea();
}}

// =====================================================================
// OATH EDITOR UI
// =====================================================================
function buildOathEditorUI() {{
  const container = document.getElementById('edit-mode-body');
  container.innerHTML = '';

  const hint = document.createElement('div');
  hint.style.cssText = 'font-size:11px;color:#888;margin-bottom:12px;line-height:1.5;';
  hint.innerHTML = 'Edit each field below. Use <code style="background:#f0ebff;padding:1px 4px;border-radius:2px;font-size:10px;">{{Variable_Name}}</code> for placeholders — these will be auto-bolded in the export.';
  container.appendChild(hint);

  if (appState.oathUnits.length === 0) {{
    const msg = document.createElement('div');
    msg.className = 'edit-no-units';
    msg.textContent = 'No editable text found in the oath block.';
    container.appendChild(msg);
    return;
  }}

  appState.oathUnits.forEach((unit, unitIdx) => {{
    const group = document.createElement('div');
    group.className = 'edit-field-group';

    const labelRow = document.createElement('div');
    labelRow.className = 'edit-field-label';
    const badge = document.createElement('span');
    badge.style.cssText = 'background:#f0ebff;color:#5a27a6;border-radius:3px;padding:1px 6px;font-size:10px;';
    badge.textContent = unit.num === '¶' ? 'Intro' : unit.num;
    labelRow.appendChild(badge);
    if (unit.hasNested) {{
      const note = document.createElement('span');
      note.className = 'edit-field-sublabel';
      note.textContent = 'Intro text (sub-items below are preserved)';
      labelRow.appendChild(note);
    }}
    group.appendChild(labelRow);

    const ta = document.createElement('textarea');
    ta.className = 'edit-subclause-textarea';
    ta.value = unit.text;
    ta.rows = Math.min(Math.max(2, Math.ceil(unit.text.length / 60)), 8);

    ta.addEventListener('input', () => {{
      appState.oathUnits[unitIdx].text = ta.value;
      scheduleOathPreviewUpdate();
    }});
    group.appendChild(ta);
    container.appendChild(group);
  }});
}}

let oathDebounceTimer = null;
function scheduleOathPreviewUpdate() {{
  clearTimeout(oathDebounceTimer);
  oathDebounceTimer = setTimeout(applyOathEdits, 300);
}}

function applyOathEdits() {{
  const originalHtml = CLAUSE_REPOSITORY.documents[appState.variantKey].oath_block_html;
  appState.oathBlock = rebuildClauseHtml(originalHtml, appState.oathUnits);
  const oathDiv = document.querySelector('[data-block="oath"]');
  if (oathDiv) oathDiv.innerHTML = appState.oathBlock;
}}

// =====================================================================
// APPLY CLAUSE EDITS → REBUILD HTML → UPDATE PREVIEW
// =====================================================================
function applyClauseEdits(idx) {{
  const c = appState.clauses[idx];
  if (c.rawFallback) return;
  const C = getRenderNumInt(idx);
  c.content = renderClauseFromTokens(c.tokens, C);
  const contentDiv = document.querySelector('#clause-block-' + idx + ' [data-block="clause-content"]');
  if (contentDiv) contentDiv.innerHTML = c.content;
}}

// =====================================================================
// BACK BUTTON
// =====================================================================
document.getElementById('btn-back').addEventListener('click', showListMode);

// =====================================================================
// TOGGLE CLAUSE
// =====================================================================
function toggleClause(idx) {{
  appState.clauses[idx].included = !appState.clauses[idx].included;
  const block = document.getElementById('clause-block-' + idx);
  if (block) block.style.display = appState.clauses[idx].included ? '' : 'none';
  const navRow = document.getElementById('nav-item-' + idx);
  if (navRow) navRow.className = 'nav-item' + (appState.clauses[idx].included ? '' : ' excluded-row');
  const toggle = navRow && navRow.querySelector('.toggle-btn');
  if (toggle) {{
    toggle.className = 'toggle-btn ' + (appState.clauses[idx].included ? 'included' : 'excluded');
    toggle.title = appState.clauses[idx].included ? 'Click to exclude' : 'Click to include';
  }}
  markDirty();
  refreshAllNumbers();
  renderPreview();       // regenerate every clause so sub-clause numbers cascade
  showRenumberWarning();
}}

function refreshAllNumbers() {{
  let n = 0;
  appState.clauses.forEach((c, i) => {{
    const numEl = document.getElementById('nav-num-' + i);
    if (c.included) {{
      n++;
      if (numEl) {{ numEl.textContent = String(n); numEl.className = 'nav-num'; }}
      const h = document.getElementById('clause-heading-' + i);
      if (h) h.textContent = n + '. ' + c.title;
    }} else {{
      if (numEl) {{ numEl.textContent = '–'; numEl.className = 'nav-num dim'; }}
    }}
  }});
}}

// =====================================================================
// RENUMBER WARNING
// =====================================================================
function showRenumberWarning() {{ document.getElementById('renumber-warning').style.display = 'block'; }}
function hideRenumberWarning() {{ document.getElementById('renumber-warning').style.display = 'none'; }}
document.getElementById('btn-dismiss-warning').addEventListener('click', hideRenumberWarning);

// =====================================================================
// EXPORT HTML
// =====================================================================
document.getElementById('btn-export-html').addEventListener('click', exportHTML);
function exportHTML() {{
  if (!appState.variantKey) return;
  const doc = appState.doc;
  const now = nowISO(), stamp = nowStamp();
  const editorName    = document.getElementById('editor-name').value || '(not specified)';
  const changeSummary = document.getElementById('change-summary').value || '(not specified)';
  const includedNums  = appState.clauses.filter(c => c.included).map(c => c.num);
  const excludedNums  = appState.clauses.filter(c => !c.included).map(c => c.num);

  const logComment = `<!--
  ZEDVANCE LEGAL DOCUMENT — CHANGE LOG (internal, not rendered)
  variant_key: ${{appState.variantKey}}
  document: ${{doc.meta.label}}
  exported_at: ${{now}}
  editor: ${{editorName}}
  change_summary: ${{changeSummary}}
  included_clauses: [${{includedNums.join(',')}}]
  excluded_clauses: [${{excludedNums.join(',')}}]
  tool: Zedvance Clause Editor Phase 1
-->`;

  const logJSON = JSON.stringify({{
    variant_key: appState.variantKey,
    document: doc.meta.label,
    exported_at: now,
    editor: editorName,
    change_summary: changeSummary,
    included_clauses: includedNums,
    excluded_clauses: excludedNums,
    tool: 'Zedvance Clause Editor Phase 1',
  }}, null, 2);

  const css = `/* iText CSS3 Paged Media Setup */
        @page {{ margin: 50px; }}
        * {{ letter-spacing: 0.1px !important; }}
        body, table, td, div, h1, p, span {{
            font-family: "Outfit", sans-serif; font-optical-sizing: auto;
            font-weight: 400; font-style: normal;
            font-variant-ligatures: none; -webkit-font-variant-ligatures: none;
            font-feature-settings: "liga" 0; text-rendering: geometricPrecision;
            color: #454448;
        }}
        table {{ border: 0; border-collapse: collapse; mso-table-lspace: 0pt; mso-table-rspace: 0pt; }}
        table td {{ border-collapse: collapse; }}
        .legal-text {{ font-size: 13px; line-height: 20px; }}
        .section-header {{ font-size: 14px; font-weight: bold; padding: 25px 0 10px 0; border-bottom: 1px solid #eeeeee; text-transform: uppercase; page-break-after: avoid; }}
        .sub-clause-num {{ width: 45px; font-weight: 600; vertical-align: top; padding-top: 5px; }}
        .sub-clause-text {{ padding: 5px 0 10px 0; vertical-align: top; }}
        .indent-list {{ padding-left: 20px; margin-top: 5px; margin-bottom: 5px; }}`;

  let body = '';
  if (appState.isNetWorth) {{
    body = appState.oathBlock;
  }} else {{
    body += appState.preamble;
    let n = 0;
    appState.clauses.forEach(c => {{
      if (!c.included) return;
      n++;
      body += '<div class="section-header">' + n + '. ' + escHtml(c.title) + '</div>';
      body += c.rawFallback ? c.origHtml : renderClauseFromTokens(c.tokens, n);
    }});
    body += appState.execution;
  }}

  const out = `<!DOCTYPE html>
${{logComment}}
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<meta name="x-apple-disable-message-reformatting" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Cormorant:ital,wght@0,300..700;1,300..700&family=Outfit:wght@100..900&display=swap" rel="stylesheet" />
<script type="application/json" id="zedvance-changelog">
${{logJSON}}
<\\/script>
<style>
${{css}}
</style>
</head>
<body${{doc.body_attr}}>
${{body}}
</body>
</html>`;

  const blob = new Blob([out], {{ type: 'text/html;charset=utf-8' }});
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url; a.download = `zedvance-${{appState.variantKey}}-${{stamp}}.html`;
  document.body.appendChild(a); a.click();
  setTimeout(() => {{ URL.revokeObjectURL(url); a.remove(); }}, 1000);
}}

// =====================================================================
// DOWNLOAD PDF (print)
// =====================================================================
document.getElementById('btn-download-pdf').addEventListener('click', () => {{
  if (appState.variantKey) window.print();
}});
</script>
</body>
</html>"""

with open(OUT_PATH, "w", encoding="utf-8") as f:
    f.write(html)

size = os.path.getsize(OUT_PATH)
print(f"Written: {OUT_PATH} ({size:,} bytes / {size//1024} KB)")
