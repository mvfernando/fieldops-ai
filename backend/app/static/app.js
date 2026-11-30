const state = { analysis: null, image: null };
const $ = (id) => document.getElementById(id);

async function api(path, options) {
  const response = await fetch(path, options);
  const payload = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(payload.detail || `Request failed (${response.status})`);
  return payload;
}

async function loadProvider() {
  try { const health = await api('/api/health'); $('provider-pill').textContent = `Provider · ${health.provider}`; }
  catch { $('provider-pill').textContent = 'Provider unavailable'; }
}

function lines(value) { return (value || []).join('\n'); }
function arrayFromText(id) { return $(id).value.split('\n').map((line) => line.trim()).filter(Boolean); }

function renderDraft(analysis) {
  state.analysis = structuredClone(analysis);
  $('empty-draft').classList.add('hidden'); $('draft-content').classList.remove('hidden'); $('draft-status').textContent = 'Editable draft';
  $('summary-input').value = analysis.summary; $('reported-input').value = lines(analysis.observation.user_reported);
  $('visible-input').value = lines(analysis.observation.visually_observed); $('inferred-input').value = lines(analysis.observation.inferred); $('unknown-input').value = lines(analysis.observation.unknown);
  $('priority-input').value = analysis.priority.suggested; $('rationale-input').value = analysis.priority.rationale;
  $('questions-list').innerHTML = analysis.follow_up_questions.map((question) => `<li>${escapeHtml(question)}</li>`).join('');
  $('safety-text').textContent = analysis.safety_flags.length ? analysis.safety_flags.join(' · ') : analysis.safe_next_step;
  $('safety-box').classList.toggle('hidden', !analysis.safety_flags.length && !analysis.safe_next_step);
}

function editedAnalysis() {
  const edited = structuredClone(state.analysis);
  edited.summary = $('summary-input').value.trim(); edited.observation.user_reported = arrayFromText('reported-input');
  edited.observation.visually_observed = arrayFromText('visible-input'); edited.observation.inferred = arrayFromText('inferred-input'); edited.observation.unknown = arrayFromText('unknown-input');
  edited.priority.suggested = $('priority-input').value; edited.priority.rationale = $('rationale-input').value.trim();
  return edited;
}

async function analyse(event) {
  event.preventDefault(); const button = $('analyse-button'); const form = $('analysis-form'); const error = $('form-error'); error.classList.add('hidden');
  if (!form.reportValidity()) return; button.disabled = true; button.textContent = 'Analysing…';
  const data = new FormData(form); data.set('issue_active', $('issue-active').checked ? 'true' : 'false');
  try { state.image = $('image-input').files[0]; renderDraft(await api('/api/analyse', { method:'POST', body:data })); }
  catch (err) { error.textContent = friendlyError(err); error.classList.remove('hidden'); }
  finally { button.disabled = false; button.textContent = 'Analyse observation'; }
}

async function confirmDraft() {
  const error = $('confirm-error'); error.classList.add('hidden'); const button = $('confirm-button'); button.disabled = true; button.textContent = 'Saving…';
  try {
    const finalAnalysis = editedAnalysis();
    await api('/api/observations', { method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({ description:$('description').value.trim(), context:{ property_reference:$('property-reference').value.trim() || null, location:$('location').value.trim() || null, equipment_category:$('equipment-category').value.trim() || null, asset_reference:$('asset-reference').value.trim() || null, issue_active:$('issue-active').checked }, original_analysis:state.analysis, final_analysis:finalAnalysis }) });
    $('draft-status').textContent = 'Confirmed'; $('draft-content').classList.add('hidden'); $('empty-draft').classList.remove('hidden'); await loadHistory();
  } catch (err) { error.textContent = friendlyError(err); error.classList.remove('hidden'); }
  finally { button.disabled = false; button.textContent = 'Confirm and save'; }
}

async function loadHistory() {
  const container = $('history-list'); try { const records = await api('/api/observations'); if (!records.length) { container.innerHTML = '<p class="muted">No confirmed observations yet.</p>'; return; }
    container.innerHTML = records.map((record) => `<div class="history-row"><div><div class="history-summary">${escapeHtml(record.summary)}</div><div class="history-meta">${escapeHtml(record.location || 'Location not provided')} · ${new Date(record.confirmed_at).toLocaleString()}</div></div><span class="priority-label">${escapeHtml(record.priority)}</span><span class="history-meta">${escapeHtml(record.status)}</span><button class="text-button delete-record" data-id="${record.id}" type="button">Delete</button></div>`).join('');
    container.querySelectorAll('.delete-record').forEach((button) => button.addEventListener('click', async () => { await api(`/api/observations/${button.dataset.id}`, {method:'DELETE'}); await loadHistory(); }));
  } catch (err) { container.innerHTML = `<p class="error-message">${escapeHtml(err.message)}</p>`; }
}

function escapeHtml(value) { return String(value).replace(/[&<>'"]/g, (char) => ({'&':'&amp;','<':'&lt;','>':'&gt;',"'":'&#39;','"':'&quot;'}[char])); }
function friendlyError(error) { return error.message.includes('invalid analysis') ? 'The provider returned an incomplete draft. Please try Analyse observation again.' : error.message; }

$('analysis-form').addEventListener('submit', analyse); $('confirm-button').addEventListener('click', confirmDraft); $('refresh-history').addEventListener('click', loadHistory);
$('discard-button').addEventListener('click', () => { state.analysis = null; $('draft-content').classList.add('hidden'); $('empty-draft').classList.remove('hidden'); $('draft-status').textContent = 'Waiting for analysis'; });
$('image-input').addEventListener('change', () => { const file = $('image-input').files[0]; $('file-name').textContent = file ? file.name : 'JPEG, PNG or WEBP · max 10 MB'; if (file) { $('image-preview').src = URL.createObjectURL(file); $('image-preview').classList.remove('hidden'); } });
loadProvider(); loadHistory();
