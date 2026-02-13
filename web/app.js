(function () {
  const API_BASE = window.API_BASE || '';
  const messagesEl = document.getElementById('messages');
  const inputEl = document.getElementById('input');
  const sendBtn = document.getElementById('send');

  let sessionId = localStorage.getItem('advisordsl_session') || null;
  let loading = false;

  function appendMessage(role, content, meta) {
    const div = document.createElement('div');
    div.className = `message message-${role}`;
    const inner = document.createElement('div');
    inner.className = 'message-inner';
    if (meta && meta.error) {
      inner.classList.add('message-error');
      inner.innerHTML = escapeHtml(meta.error);
      if (meta.dsl) {
        const code = document.createElement('pre');
        code.className = 'message-dsl';
        code.textContent = meta.dsl;
        inner.appendChild(code);
      }
    } else {
      inner.innerHTML = escapeHtml(content);
      if (meta && meta.dsl) {
        const code = document.createElement('pre');
        code.className = 'message-dsl';
        code.textContent = meta.dsl;
        inner.appendChild(code);
      }
      if (meta && meta.html) {
        const wrap = document.createElement('div');
        wrap.className = 'message-table';
        wrap.innerHTML = meta.html;
        inner.appendChild(wrap);
      }
    }
    div.appendChild(inner);
    messagesEl.appendChild(div);
    messagesEl.scrollTop = messagesEl.scrollHeight;
  }

  function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
  }

  function formatResult(resp) {
    if (resp.error) return { error: resp.error, dsl: resp.dsl };
    if (resp.result_type === 'scalar') {
      const n = Number(resp.result);
      return isNaN(n) ? String(resp.result) : n.toLocaleString('en-US', { maximumFractionDigits: 2 });
    }
    if (resp.result_type === 'dataframe' && resp.result && resp.result.data) {
      return { html: resp.html, dsl: resp.dsl };
    }
    if (resp.result_type === 'series' && resp.result) {
      return { html: resp.html, dsl: resp.dsl };
    }
    return JSON.stringify(resp.result);
  }

  async function send() {
    const text = inputEl.value.trim();
    if (!text || loading) return;
    inputEl.value = '';
    loading = true;
    sendBtn.disabled = true;
    sendBtn.textContent = '...';

    appendMessage('user', text);
    const loadingId = 'loading-' + Date.now();
    const loadingEl = document.createElement('div');
    loadingEl.id = loadingId;
    loadingEl.className = 'message message-assistant';
    loadingEl.innerHTML = '<div class="message-inner message-loading">Thinking…</div>';
    messagesEl.appendChild(loadingEl);
    messagesEl.scrollTop = messagesEl.scrollHeight;

    try {
      const res = await fetch(`${API_BASE}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: text,
          session_id: sessionId,
          use_llm: true,
        }),
      });
      const data = await res.json();
      if (data.session_id) {
        sessionId = data.session_id;
        localStorage.setItem('advisordsl_session', sessionId);
      }
      const old = document.getElementById(loadingId);
      if (old) old.remove();
      const formatted = formatResult(data);
      if (typeof formatted === 'string') {
        appendMessage('assistant', formatted, { dsl: data.dsl });
      } else if (formatted.error) {
        appendMessage('assistant', '', formatted);
      } else {
        appendMessage('assistant', 'Result:', formatted);
      }
    } catch (err) {
      const old = document.getElementById(loadingId);
      if (old) old.remove();
      appendMessage('assistant', '', {
        error: 'Failed to reach API. Is the server running? Try: uvicorn api.main:app --port 8000',
      });
    } finally {
      loading = false;
      sendBtn.disabled = false;
      sendBtn.textContent = 'Send';
    }
  }

  sendBtn.addEventListener('click', send);
  inputEl.addEventListener('keydown', function (e) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      send();
    }
  });
})();
