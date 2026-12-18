from flask import Flask, jsonify, render_template_string, request
from policy_checker.checker import check_answer

app = Flask(__name__)

PAGE = '''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Policy Claim Checker</title>
<style>
:root{font-family:Inter,system-ui,Arial,sans-serif;color:#172033;background:#f4f6fa}*{box-sizing:border-box}body{margin:0}.wrap{max-width:1050px;margin:48px auto;padding:0 22px}.hero{margin-bottom:28px}.eyebrow{color:#5367d5;font-weight:700;letter-spacing:.12em;text-transform:uppercase;font-size:12px}h1{font-size:36px;margin:8px 0}p{color:#667085;line-height:1.55}.grid{display:grid;grid-template-columns:1fr 1fr;gap:18px}.panel{background:white;border:1px solid #e3e7ef;border-radius:14px;padding:20px;box-shadow:0 5px 18px #1720330a}label{font-weight:650;display:block;margin-bottom:10px}textarea{width:100%;min-height:230px;border:1px solid #d8deea;border-radius:9px;padding:13px;font:14px/1.5 ui-monospace,monospace;resize:vertical}button{margin-top:18px;background:#3449c5;color:white;border:0;border-radius:9px;padding:12px 20px;font-weight:700;cursor:pointer}button:hover{background:#263aa9}.results{margin-top:24px}.claim{border:1px solid #e3e7ef;border-radius:10px;padding:16px;margin:12px 0;background:white}.badge{font-size:12px;font-weight:750;border-radius:20px;padding:5px 9px;text-transform:uppercase}.supported{background:#e5f7ed;color:#147a43}.partially_supported{background:#fff3d8;color:#936000}.unsupported{background:#ffe8e8;color:#b42318}.meta{font-size:13px;color:#667085;margin-top:10px}.empty{color:#667085;padding:20px;text-align:center}@media(max-width:700px){.grid{grid-template-columns:1fr}h1{font-size:29px}.wrap{margin:28px auto}}
</style></head><body><main class="wrap"><header class="hero"><div class="eyebrow">Evidence checker</div><h1>Policy Claim Checker</h1><p>Compare an AI-generated answer with a reference policy. Review each sentence and see which words overlap with the source. This is a transparent keyword baseline, not a semantic guarantee.</p></header>
<form id="checker"><div class="grid"><section class="panel"><label for="reference">Reference policy</label><textarea id="reference" required placeholder="Paste the policy or reference document here..."></textarea></section><section class="panel"><label for="answer">AI-generated answer</label><textarea id="answer" required placeholder="Paste the answer you want to verify..."></textarea></section></div><button type="submit">Check answer</button></form><section class="results" id="results" aria-live="polite"></section></main>
<script>
const form=document.getElementById('checker'), results=document.getElementById('results');
form.addEventListener('submit',async e=>{e.preventDefault();results.innerHTML='<div class="panel empty">Checking claims…</div>';try{const r=await fetch('/api/check',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({reference:document.getElementById('reference').value,answer:document.getElementById('answer').value})});const data=await r.json();if(!r.ok)throw new Error(data.error||'Request failed');results.innerHTML='<h2>Claim results</h2>'+data.results.map(x=>`<article class="claim"><span class="badge ${x.verdict}">${x.verdict.replace('_',' ')}</span><p>${escapeHtml(x.claim)}</p><div class="meta">Keyword overlap: ${(x.overlap*100).toFixed(0)}% · Matched terms: ${x.matched_terms.length?x.matched_terms.map(escapeHtml).join(', '):'None'}</div></article>`).join('');}catch(err){results.innerHTML='<div class="panel">'+escapeHtml(err.message)+'</div>'}});
function escapeHtml(s){return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
</script></body></html>'''

@app.get('/')
def index():
    return render_template_string(PAGE)

@app.post('/api/check')
def api_check():
    payload = request.get_json(silent=True) or {}
    reference = payload.get('reference', '')
    answer = payload.get('answer', '')
    if not isinstance(reference, str) or not isinstance(answer, str) or not reference.strip() or not answer.strip():
        return jsonify({'error': 'Both reference policy and answer are required.'}), 400
    return jsonify({'results': check_answer(reference, answer)})

@app.get('/health')
def health():
    return jsonify({'status': 'ok'})

if __name__ == '__main__':
    import os
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 10000)))
