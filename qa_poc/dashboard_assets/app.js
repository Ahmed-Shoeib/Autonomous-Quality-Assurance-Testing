'use strict';
const paths={grid:'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',history:'M3 11a9 9 0 1 1 2.5 7 M3 4v7h7 M12 7v5l3 2',sliders:'M4 7h16 M4 17h16 M8 4v6 M16 14v6',lock:'M6 10h12v11H6z M8 10V7a4 4 0 0 1 8 0v3',globe:'M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0 M3 12h18 M12 3c-5 5-5 13 0 18 5-5 5-13 0-18',play:'m8 4 12 8-12 8Z',stop:'M6 6h12v12H6z',browser:'M3 4h18v16H3z M3 9h18 M6 6.5h.1 M9 6.5h.1',expand:'M8 3H3v5 M16 3h5v5 M21 16v5h-5 M3 16v5h5',cursor:'m5 3 14 10-7 1-3 6Z',report:'M6 3h9l4 4v14H6z M14 3v5h5 M9 12h7 M9 16h5',users:'M14 7a3 3 0 1 1-6 0 3 3 0 0 1 6 0 M4 20v-2a6 6 0 0 1 12 0v2 M17 4a3 3 0 0 1 0 6 M19 14a5 5 0 0 1 2 4v2',database:'M3 6c0-4 18-4 18 0s-18 4-18 0v12c0 4 18 4 18 0V6 M3 12c0 4 18 4 18 0',check:'m5 12 4 4L19 6',spark:'m12 3 2 6 7 3-7 3-2 6-2-6-7-3 7-3Z',save:'M4 3h13l4 4v14H3V3z M7 3v6h10V3 M7 21v-7h10v7',refresh:'M21 10a9 9 0 0 0-15-6L3 7 M3 2v5h5 M3 14a9 9 0 0 0 15 6l3-3 M21 22v-5h-5',close:'m6 6 12 12 M6 18 18 6',code:'m8 6-6 6 6 6 M16 6l6 6-6 6 M14 3l-4 18',shield:'m12 3 8 3v6c0 5-8 9-8 9S4 17 4 12V6z M8 12l3 3 5-6',search:'M16 10a6 6 0 1 1-12 0 6 6 0 0 1 12 0 M15 15l6 6'};
const icon=name=>`<svg class="icon" viewBox="0 0 24 24" aria-hidden="true"><path d="${paths[name]||paths.check}"/></svg>`;
const $=id=>document.getElementById(id), esc=value=>String(value??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
document.querySelectorAll('[data-icon]').forEach(node=>node.innerHTML=icon(node.dataset.icon));
const agents=[['ui_explorer','UI explorer','Browser interactions & journeys','browser','ui'],['api_explorer','API explorer','Endpoints & response contracts','code','api'],['auth_db_explorer','Auth & database','Access controls & data integrity','shield','auth'],['diagnosis','Diagnosis','Evidence, reproduction & source','search','diagnosis']];
const ruleLabels={LOGIN_PROTECTED:'Authenticated access',LOGOUT_REVOKES_SESSION:'Logout revokes session',TASK_PERSISTENCE:'Persistence after reload',API_VALUES_MATCH:'API value consistency',DB_VALUES_MATCH:'Database value consistency',TASK_EDIT:'Cross-layer task editing',TASK_DELETE:'Task deletion',OWNER_ONLY_EDIT:'Owner-only editing',OWNER_UI_ISOLATION:'User interface isolation'};
const state={projects:[],defaults:{},inherited:{},projectId:null,runId:null,currentRunId:null,snapshot:null,source:null,filter:'all',runs:[],busy:false,frameUrl:null,lastFrame:null,formDirty:false,view:'workspace',eventKey:''};
const active=()=>state.snapshot&&['STARTING','RUNNING','STOPPING'].includes(state.snapshot.status);
const format=n=>Number(n||0).toLocaleString(), title=value=>String(value||'').replaceAll('_',' ').replace(/\b\w/g,c=>c.toUpperCase());
function notify(message,error=false){$('notice').textContent=message;$('notice').classList.toggle('error',error);$('notice').hidden=false;}
async function api(url,method='GET',data){const response=await fetch(url,{method,headers:{'Content-Type':'application/json'},body:data===undefined?undefined:JSON.stringify(data)});let value;try{value=await response.json();}catch{throw Error('The dashboard connection was interrupted.');}if(!response.ok)throw Error(typeof value.detail==='string'?value.detail:'Check the configuration values and try again.');return value;}
function showView(view){state.view=view;document.querySelectorAll('.view').forEach(node=>node.hidden=node.id!==`${view}-view`);document.querySelectorAll('[data-view]').forEach(node=>node.classList.toggle('active',node.dataset.view===view));$('breadcrumb-name').textContent={workspace:'Run workspace',setup:'Project settings',history:'Test runs'}[view];window.scrollTo({top:0,behavior:'instant'});if(view==='history')loadRuns().catch(e=>notify(e.message,true));}
document.querySelectorAll('[data-view]').forEach(node=>node.addEventListener('click',()=>showView(node.dataset.view)));
$('configure').addEventListener('click',()=>showView('setup'));$('back-workspace').addEventListener('click',()=>showView('workspace'));
function currentProject(){return state.projects.find(p=>p.id===state.projectId);}
function updateProjects() {
  const project = currentProject();
  $('project-picker').innerHTML = '<option value="">Select a project</option>' +
    state.projects.map(p => `<option value="${esc(p.id)}">${esc(p.name)}</option>`).join('');
  $('project-picker').value = state.projectId || '';
  $('project-name').textContent = project?.name || 'Select a project';
  $('target-url').textContent = project?.app_url || 'Configure a target to start testing';
  const scope = $('project-api-scope');
  scope.hidden = project?.kind !== 'browser';
  const count = (project?.browser_verification?.checks || []).filter(check => check.layer === 'api').length;
  scope.textContent = count ? `${count} API ${count === 1 ? 'check' : 'checks'} configured` : 'Browser only · No API checks configured';
  updateControls();
}
const projectForm = $('project-form');
const kind = projectForm.elements.kind;
const approved = $('generic-approved');
const apiChecks = $('api-checks');
let verificationOrder = [];
const projectJson = (id, fallback = null) => {
  const value = $(id).value.trim();
  if (!value) return fallback;
  try { return JSON.parse(value); }
  catch { throw Error(`Use valid JSON in ${$(id).closest('label').firstChild.textContent.trim()}.`); }
};
function showProjectKind() {
  document.querySelectorAll('[data-project-kind]').forEach(section => {
    const show = section.dataset.projectKind === kind.value;
    section.hidden = !show;
    section.querySelectorAll('input, textarea, select, button').forEach(input => { input.disabled = !show; });
  });
}
function fillRequest(request) {
  $('generic-objective').value = request?.objective.description || '';
  $('generic-expected').value = request?.objective.expected_outcomes.join('\n') || '';
  $('generic-sessions').value = request?.sessions.join(', ') || 'default';
  $('generic-submit').checked = Boolean(request?.allow_submit);
  $('generic-data').value = JSON.stringify(request?.objective.test_data || {}, null, 2);
}
function addApiRow(check) {
  const row = $('api-check-template').content.firstElementChild.cloneNode(true);
  const fields = {
    id: check.id, path: check.path, status: check.status,
    expected: check.status_only ? '' : JSON.stringify(check.expected),
    field: check.field?.length ? JSON.stringify(check.field) : '',
    match: check.match || 'equals', session: check.session || '',
    depends_on: check.depends_on?.join(', ') || '',
  };
  for (const [name, value] of Object.entries(fields)) row.querySelector(`[data-api-field="${name}"]`).value = value;
  row.dataset.item = check.item ? 'true' : 'false';
  apiChecks.append(row);
  return row;
}
function fillVerification(profile) {
  const {checks = [], api_token_env, openapi_path, api_session, ...advanced} = profile || {};
  apiChecks.replaceChildren();
  verificationOrder = checks.map(check => check.id);
  for (const check of checks) {
    if (check.layer === 'api') addApiRow(check);
  }
  const remaining = checks.filter(check => check.layer !== 'api');
  if (remaining.length) advanced.checks = remaining;
  $('api-token-ref').value = api_token_env || '';
  $('api-openapi-path').value = openapi_path || '';
  $('api-default-session').value = api_session || '';
  $('generic-verification').value = Object.keys(advanced).length ? JSON.stringify(advanced, null, 2) : '';
}
function verificationProfile() {
  const advanced = projectJson('generic-verification', {});
  if (!advanced || Array.isArray(advanced) || typeof advanced !== 'object' ||
      ('checks' in advanced && !Array.isArray(advanced.checks))) {
    throw Error('Enter an object with an optional checks array in Additional verification settings.');
  }
  const checks = [...(advanced.checks || [])];
  for (const row of apiChecks.children) {
    const get = name => row.querySelector(`[data-api-field="${name}"]`).value.trim();
    const id = get('id');
    const status = Number(get('status'));
    const statusOnly = get('expected') === '';
    let expected, field;
    try {
      expected = statusOnly ? status : JSON.parse(get('expected'));
      field = get('field') ? JSON.parse(get('field')) : [];
    } catch {
      throw Error(`Use a valid JSON value and field path for API check “${id}”.`);
    }
    if (!Array.isArray(field) || field.some(part => typeof part !== 'string' && !Number.isInteger(part))) {
      throw Error(`Use an array of JSON keys or indexes for API check “${id}”.`);
    }
    checks.push({id, layer:'api', path:get('path'), status, status_only:statusOnly,
      field, expected, match:get('match'), session:get('session') || null,
      item:row.dataset.item === 'true', depends_on:get('depends_on').split(',').map(name => name.trim()).filter(Boolean)});
  }
  const position = new Map(verificationOrder.map((id, index) => [id, index]));
  const rank = check => position.get(check?.id) ?? position.size;
  checks.sort((a, b) => rank(a) - rank(b));
  const connectionFields = {
    api_token_env: $('api-token-ref').value.trim(),
    openapi_path: $('api-openapi-path').value.trim(),
    api_session: $('api-default-session').value.trim(),
  };
  for (const [name, value] of Object.entries(connectionFields)) {
    if (value) advanced[name] = value;
  }
  if (checks.length) advanced.checks = checks;
  return Object.keys(advanced).length ? advanced : null;
}
$('add-api-check').addEventListener('click', () => {
  const existing = new Set([...apiChecks.querySelectorAll('[data-api-field="id"]')].map(input => input.value.trim()));
  let number = apiChecks.children.length + 1;
  while (existing.has(`api_${number}`)) number++;
  const row = addApiRow({id:`api_${number}`, path:'', status:200, status_only:true});
  row.querySelector('[data-api-field="path"]').focus();
  apiChecks.dispatchEvent(new Event('input', {bubbles:true}));
});
apiChecks.addEventListener('click', event => {
  if (!event.target.closest('[data-remove-api]')) return;
  event.target.closest('fieldset').remove();
  $('add-api-check').focus();
  apiChecks.dispatchEvent(new Event('input', {bubbles:true}));
});
function fillForm(project) {
  for (const input of projectForm.elements) {
    if (!input.name) continue;
    if (input.hasAttribute('data-secret')) input.value = '';
    else if (input.type === 'checkbox') input.checked = Boolean(project[input.name]);
    else if (project[input.name] !== undefined) input.value = project[input.name];
  }
  kind.value = state.projectId ? project.kind || 'task' : 'browser';
  if (!state.projectId) {
    projectForm.elements.app_url.value = '';
    projectForm.elements.name.value = '';
  }
  fillRequest(project.browser_request);
  $('generic-plan').value = project.browser_plan ? JSON.stringify(project.browser_plan, null, 2) : '';
  $('generic-credentials').value = Object.keys(project.browser_credentials || {}).length ?
    JSON.stringify(project.browser_credentials, null, 2) : '';
  fillVerification(project.browser_verification);
  approved.checked = false;
  showProjectKind();
  const flags = project.secrets_configured || state.inherited;
  document.querySelectorAll('[data-secret-status]').forEach(node => {
    const configured = flags[node.dataset.secretStatus];
    node.textContent = configured ? 'Configured · Leave blank to keep the current value' : 'Not configured';
    projectForm.elements[node.dataset.secretStatus].placeholder = configured ? 'Saved securely' : 'Enter credential';
  });
  state.formDirty = false;
  $('save-status').textContent = state.projectId ? 'Project saved' : 'Save the project to run it';
}
function selectProject(id) {
  state.projectId = id || null;
  fillForm(currentProject() || state.defaults);
  updateProjects();
  localStorage.setItem('qa-project', state.projectId || '');
}
$('project-picker').addEventListener('change',e=>selectProject(e.target.value));$('new-project').addEventListener('click',()=>{selectProject(null);showView('setup');$('project-form').elements.name.focus();});
projectForm.addEventListener('input', event => {
  if (event.target === approved) { updateControls(); return; }
  state.formDirty = true;
  approved.checked = false;
  $('save-status').textContent = 'Unsaved changes';
  updateControls();
});
kind.addEventListener('change', showProjectKind);
function browserRequest() {
  const previous = projectJson('generic-plan')?.request;
  return {
    target: {url: projectForm.elements.app_url.value},
    sessions: $('generic-sessions').value.split(',').map(name => name.trim()).filter(Boolean),
    allow_submit: $('generic-submit').checked,
    retain_fixture_data: previous?.retain_fixture_data ?? false,
    objective: {
      description: $('generic-objective').value.trim(),
      expected_outcomes: $('generic-expected').value.split('\n').map(line => line.trim()).filter(Boolean),
      test_data: projectJson('generic-data', {}),
    },
  };
}
async function saveProject({omitPlan = false} = {}) {
  if (!projectForm.reportValidity()) throw Error('Complete the required configuration fields.');
  const body = {secret_updates: {}};
  for (const input of projectForm.elements) {
    if (!input.name || input.disabled) continue;
    if (input.hasAttribute('data-secret')) {
      if (input.value) body.secret_updates[input.name] = input.value;
    } else {
      body[input.name] = input.type === 'checkbox' ? input.checked :
        input.type === 'number' ? Number(input.value) : input.value;
    }
  }
  if (body.kind === 'browser') {
    body.browser_request = browserRequest();
    body.browser_plan = omitPlan ? null : projectJson('generic-plan');
    body.browser_credentials = projectJson('generic-credentials', {});
    body.browser_verification = verificationProfile();
  }
  const path = '/api/projects' + (state.projectId ? '/' + state.projectId : '');
  const keepApproval = Boolean(body.browser_plan && approved.checked);
  projectForm.inert = true;
  let project;
  try { project = await api(path, state.projectId ? 'PUT' : 'POST', body); }
  finally { projectForm.inert = false; }
  state.projectId = project.id;
  const index = state.projects.findIndex(p => p.id === project.id);
  if (index < 0) state.projects.push(project);
  else state.projects[index] = project;
  fillForm(project);
  approved.checked = keepApproval;
  updateProjects();
  localStorage.setItem('qa-project', project.id);
  return project;
}
projectForm.addEventListener('submit', event => {
  event.preventDefault();
  projectAction(async () => { await saveProject(); notify('Project saved.'); });
});
$('generic-import').addEventListener('click', () => {
  try {
    const request = projectJson('generic-plan')?.request;
    if (!request?.target?.url || !request.objective) throw Error('Paste a browser plan with its request first.');
    projectForm.elements.app_url.value = request.target.url;
    fillRequest(request);
    $('generic-plan').dispatchEvent(new Event('input', {bubbles:true}));
    notify('Plan inputs loaded. Save the project and review the plan.');
  } catch (error) { notify(error.message, true); }
});
$('generic-draft').addEventListener('click', () => projectAction(async () => {
  const previous = $('generic-plan').value;
  try {
    const project = await saveProject({omitPlan:true});
    const draft = await api(`/api/projects/${project.id}/draft`, 'POST', {});
    $('generic-plan').value = JSON.stringify(draft, null, 2);
    await saveProject();
    notify('Draft saved. Review the plan and approve it before starting.');
  } catch (error) {
    if (!$('generic-plan').value) $('generic-plan').value = previous;
    $('generic-plan').dispatchEvent(new Event('input', {bubbles:true}));
    notify(error.message, true);
  }
}));
$('validate-project').addEventListener('click', () => projectAction(async () => {
  const button = $('validate-project');
  button.textContent = 'Checking…';
  try {
    const project = await saveProject();
    const result = await api(`/api/projects/${project.id}/validate`, 'POST', {});
    notify(result.message);
  } finally { button.textContent = 'Verify connections'; }
}));
const needsSave = () => !state.projectId || state.formDirty;
function updateControls() {
  const anyActive = Boolean(state.currentRunId);
  $('start-run').disabled = anyActive || state.busy;
  $('start-run').title = needsSave() ? 'Save your project settings before starting' : '';
  $('settings-start').disabled = anyActive || state.busy;
  $('settings-start').textContent = needsSave() ? 'Save and start' : 'Start run';
  for (const id of ['project-picker', 'new-project', 'save-project', 'validate-project']) {
    $(id).disabled = state.busy;
  }
  $('generic-draft').disabled = state.busy || kind.value !== 'browser';
  $('stop-run').disabled = !anyActive || state.busy || state.snapshot?.status === 'STOPPING';
  $('show-report').disabled = !state.snapshot?.report_available;
}
async function projectAction(action) {
  if (state.busy) return;
  state.busy = true;
  updateControls();
  try { await action(); }
  catch (error) { notify(error.message, true); }
  finally { state.busy = false; updateControls(); }
}
async function startProject() {
  const project = currentProject();
  if (project.kind === 'browser' && (!project.browser_plan || !approved.checked)) {
    showView('setup');
    const next = project.browser_plan ? approved : $('generic-draft');
    requestAnimationFrame(() => next.focus());
    notify(project.browser_plan ? 'Review the saved browser plan and check the approval box. Then select Start run.' :
      'Project saved. Draft or import a browser plan before starting.');
    return;
  }
  let result;
  try {
    result = await api(`/api/projects/${project.id}/start`, 'POST', {
      approved: approved.checked, review_token: project.review_token,
    });
  } catch (error) {
    showView('setup');
    throw error;
  }
  approved.checked = false;
  state.currentRunId = result.run_id;
  showView('workspace');
  notify('Run started. The agent is connecting to your application.');
  await selectRun(result.run_id);
  loadRuns().catch(() => {});
}
$('start-run').addEventListener('click', () => {
  if (needsSave()) {
    showView('setup');
    $('settings-start').focus({preventScroll:true});
    notify('Save your project settings before starting. Select Save and start when ready.');
    return;
  }
  projectAction(startProject);
});
$('settings-start').addEventListener('click', () => projectAction(async () => {
  if (needsSave()) await saveProject();
  await startProject();
}));
$('stop-run').addEventListener('click',async()=>{state.busy=true;updateControls();try{await api('/api/stop','POST',{});notify('Stop requested. The current operation will finish before test data is cleaned up.');if(state.currentRunId)await selectRun(state.currentRunId);}catch(error){notify(error.message,true);}finally{state.busy=false;updateControls();}});
function renderAgents(snapshot) {
  const status = snapshot?.agent_status || {};
  const isLive = active();
  const reviewedFinished = snapshot?.mode === 'browser_llm' && snapshot.status === 'COMPLETED';
  const apiChecks = (snapshot?.assertions || []).filter(check => check.workflow_id === 'api');
  $('agent-grid').innerHTML = agents.map(([role, name, description, glyph, cls]) => {
    const info = status[role] || {};
    const label = !snapshot ? 'READY' : isLive ? info.status || 'WAITING' : info.actions ? 'FINISHED' : 'NOT RUN';
    let detail = info.last_tool ? title(info.last_tool) : 'Awaiting execution';
    if (role === 'api_explorer' && reviewedFinished && !info.actions) {
      detail = apiChecks.length ? 'API checks did not execute' : 'No API checks configured';
    }
    return `<article class="agent-card ${cls} ${isLive && label === 'ACTIVE' ? 'current' : ''}"><div class="agent-top"><span class="agent-icon">${icon(glyph)}</span><span class="badge ${esc(label)}">${esc(title(label))}</span></div><h3>${name}</h3><div class="agent-description">${description}</div><div class="agent-bottom"><strong>${format(info.actions)} ${info.actions === 1 ? 'action' : 'actions'}</strong><span class="agent-last" title="${esc(detail)}">${esc(detail)}</span></div></article>`;
  }).join('');
}
function evidenceLinks(runId,refs){return `<div class="evidence-list">${(refs||[]).map(ref=>`<a href="/api/runs/${encodeURIComponent(runId)}/artifacts/${ref.split('/').map(encodeURIComponent).join('/')}" target="_blank" rel="noopener">${esc(ref)}</a>`).join('')}</div>`;}
function renderEvents(snapshot){const events=(snapshot?.events||[]).filter(e=>state.filter==='all'||(e.proposal?.agent||e.agent)===state.filter);const key=JSON.stringify([events,state.filter]);if(key===state.eventKey)return;state.eventKey=key;const feed=$('activity-feed');const nearBottom=feed.scrollHeight-feed.scrollTop-feed.clientHeight<80;$('event-count').textContent=`${snapshot?.events?.length||0} events`;feed.innerHTML=events.length?events.map(event=>{const role=event.proposal?.agent||event.agent;const name=agents.find(a=>a[0]===role)?.[1]||'Run';const ok=event.result?.ok!==false&&event.kind!=='errors';const action=event.proposal?.tool?title(event.proposal.tool):title(event.event||event.error_type||'Event');const reason=event.proposal?.reason||event.message||(event.wait_seconds?`Retrying after ${event.wait_seconds.toFixed(1)} seconds`:'');const timeText=event.timestamp?new Date(event.timestamp).toLocaleTimeString([],{hour:'2-digit',minute:'2-digit',second:'2-digit'}):'';return `<div class="event"><span class="event-symbol ${ok?'':'error'}">${icon(ok?'check':'close')}</span><div class="event-body"><div class="event-meta"><span class="event-agent">${esc(name)}</span><time>${esc(timeText)}</time></div><p><strong>${esc(action)}</strong>${event.result?' · '+(ok?'Executed':'Inconclusive'):''}</p>${reason?`<p>${esc(reason)}</p>`:''}${event.result?`<details><summary>View observation</summary><pre>${esc(JSON.stringify(event.result.observation,null,2))}</pre>${evidenceLinks(snapshot.run_id,event.result.evidence_refs)}</details>`:''}</div></div>`;}).join(''):'<div class="empty-state">No activity for this selection yet.</div>';if(nearBottom)feed.scrollTop=feed.scrollHeight;}
document.querySelectorAll('[data-agent]').forEach(button=>button.addEventListener('click',()=>{state.filter=button.dataset.agent;document.querySelectorAll('[data-agent]').forEach(node=>node.classList.toggle('active',node===button));renderEvents(state.snapshot);}));
function renderSnapshot(snapshot){state.snapshot=snapshot;const isLive=active();if(isLive)state.currentRunId=snapshot.run_id;else if(state.currentRunId===snapshot.run_id)state.currentRunId=null;$('run-state').textContent=title(snapshot.status);$('run-state').className='badge '+snapshot.status;$('run-meta').textContent=[snapshot.metadata?.project_name,snapshot.run_id].filter(Boolean).join(' · ')+(snapshot.metadata?.workflow==='authentication'?' / Authentication':'')+' · '+(snapshot.started_at?new Date(snapshot.started_at).toLocaleTimeString([],{hour:'2-digit',minute:'2-digit'}):'Connecting');renderAgents(snapshot);renderEvents(snapshot);$('feed-status').textContent=isLive?'Connected':'Run ended';$('browser-url').textContent=snapshot.metadata?.app_url||currentProject()?.app_url||'Target browser';$('browser-live').classList.toggle('live',isLive&&Boolean(snapshot.frame));const hasFrame=Boolean(snapshot.frame);$('browser-frame').hidden=!hasFrame;$('browser-empty').hidden=hasFrame;$('frame-status').textContent=hasFrame?(isLive?'Live · ':'Last frame · ')+new Date(snapshot.frame.captured_at*1000).toLocaleTimeString():isLive?'Connecting to the browser…':'No browser frames captured';if(hasFrame&&state.lastFrame!==snapshot.frame.captured_at){state.lastFrame=snapshot.frame.captured_at;refreshFrame();}renderPointer();const checks=snapshot.assertions||[];const count=outcome=>checks.filter(c=>c.outcome===outcome).length;$('pass-count').textContent=count('PASS');$('fail-count').textContent=count('FAIL');$('blocked-count').textContent=count('BLOCKED')+count('INCONCLUSIVE');$('actions-used').textContent=format(snapshot.budgets.actions)+(snapshot.metadata?.limits?' / '+format(snapshot.metadata.limits.actions):'');$('tokens-used').textContent=format(snapshot.budgets.model_tokens);$('execution-mode').textContent={llm:'Autonomous agents',browser_llm:'Reviewed browser',baseline:'Fixed suite',random:'Random baseline'}[snapshot.mode]||'Connecting';$('check-list').innerHTML=checks.map(c=>`<div class="check-item ${esc(c.outcome)}">${icon(c.outcome==='PASS'?'check':c.outcome==='FAIL'?'close':'history')}<span>${esc(ruleLabels[c.rule_id]||title(c.rule_id))}</span><span class="badge ${esc(c.outcome)}">${esc(c.outcome)}</span></div>`).join('');$('result-subtitle').textContent=snapshot.stop_reason||(isLive?'Checks update as the agents collect evidence':'Evidence-backed checks across every layer');updateControls();}
function renderPointer() {
  const image = $('browser-frame');
  const pointer = state.snapshot?.frame?.pointer;
  const cursor = $('live-pointer');
  if (image.hidden || !image.naturalWidth || !pointer || !Number.isFinite(pointer.x) || !Number.isFinite(pointer.y)) {
    cursor.hidden = true;
    return;
  }
  const scale = Math.min(image.clientWidth / image.naturalWidth, image.clientHeight / image.naturalHeight);
  const width = image.naturalWidth * scale;
  const height = image.naturalHeight * scale;
  const left = (image.clientWidth - width) / 2 + pointer.x * width;
  const top = (image.clientHeight - height) / 2 + pointer.y * height;
  cursor.hidden = false;
  cursor.style.transform = `translate(${left}px, ${top}px) translate(-50%, -50%)`;
}
$('browser-frame').addEventListener('load', renderPointer);
new ResizeObserver(renderPointer).observe($('browser-viewport'));
async function refreshFrame(){if(!state.runId||!state.snapshot?.frame||state.frameBusy)return;state.frameBusy=true;const runId=state.runId;try{const response=await fetch(`/api/runs/${runId}/frame?t=${Date.now()}`);if(!response.ok)return;const blob=await response.blob();if(state.runId!==runId)return;const url=URL.createObjectURL(blob);$('browser-frame').src=url;if(state.frameUrl)URL.revokeObjectURL(state.frameUrl);state.frameUrl=url;}catch{}finally{state.frameBusy=false;}}
setInterval(()=>{if(active()&&state.view==='workspace'&&!document.hidden)refreshFrame();},250);
async function selectRun(runId){if(state.source)state.source.close();state.runId=runId;state.lastFrame=null;state.eventKey='';$('live-pointer').hidden=true;const snapshot=await api(`/api/runs/${runId}`);renderSnapshot(snapshot);if(active()){const source=new EventSource(`/api/runs/${runId}/events`);state.source=source;source.addEventListener('snapshot',event=>{if(state.runId!==runId)return;const data=JSON.parse(event.data);renderSnapshot(data);if(!active()){source.close();loadRuns().catch(()=>{});}});source.onerror=()=>{if(active())$('feed-status').textContent='Reconnecting…';};}}
$('expand-browser').addEventListener('click',async()=>{const panel=$('browser-panel');if(document.fullscreenElement){await document.exitFullscreen();return;}if(panel.classList.contains('expanded')){panel.classList.remove('expanded');return;}try{await panel.requestFullscreen();}catch{panel.classList.add('expanded');}});
document.addEventListener('keydown',e=>{if(e.key==='Escape')$('browser-panel').classList.remove('expanded');});
async function loadRuns(){const data=await api('/api/runs');state.runs=data.runs;state.currentRunId=data.current_run_id;$('run-count').textContent=data.runs.length;$('history-total').textContent=`${format(data.runs.length)} saved runs`;$('history-body').innerHTML=data.runs.length?data.runs.map(run=>`<tr><td><strong>${esc(run.project_name)}</strong><small>${esc(run.run_id)}</small></td><td>${run.started_at?esc(new Date(run.started_at).toLocaleString()):'—'}</td><td><span class="badge ${run.active?'RUNNING':''}">${esc(run.active?'Running':{llm:'Autonomous agents',browser_llm:'Reviewed browser',baseline:'Fixed suite',random:'Random baseline'}[run.mode]||run.mode)}</span></td><td>${run.report_available?`<span class="history-count">${run.counts.PASS} passed</span><span class="history-count fail">${run.counts.FAIL} failed</span>`:'Report pending'}</td><td><div class="table-actions"><button class="button secondary small" data-open-run="${run.run_id}">Open run</button><button class="button secondary small" data-report-run="${run.run_id}" ${run.report_available?'':'disabled'}>Show Report</button></div></td></tr>`).join(''):'<tr><td colspan="5"><div class="empty-state">Your completed runs will appear here.</div></td></tr>';updateControls();return data;}
$('refresh-runs').addEventListener('click',()=>loadRuns().catch(error=>notify(error.message,true)));
$('history-body').addEventListener('click',async event=>{const open=event.target.closest('[data-open-run]'),report=event.target.closest('[data-report-run]');try{if(open){await selectRun(open.dataset.openRun);showView('workspace');}if(report)await showReport(report.dataset.reportRun);}catch(error){notify(error.message,true);}});
async function showReport(runId){const data=await api(`/api/runs/${runId}/report`),r=data.report;$('report-title').textContent=runId;$('download-pdf').href=`/api/runs/${runId}/report.pdf`;const deliveryChannel=data.delivery?.channel==='telegram'?'Telegram':'Delivery';const deliveryLabels={DISABLED:'Off',NOT_CONFIGURED:'Sender setup required',PENDING:'Preparing delivery',ACCEPTED:'Accepted',FAILED:'Failed',UNCONFIRMED:'Unconfirmed'};const deliveryStatus=deliveryLabels[data.delivery?.status]||'Not requested for this run';const counts=['PASS','FAIL','BLOCKED','INCONCLUSIVE'];let html=`<div class="report-meta"><span>Execution: <strong>${esc(r.execution_mode)}</strong></span><span>Source verified: <strong>${r.source_verified?'Yes':'No'}</strong></span><span>Cleanup: <strong>${esc(r.cleanup.outcome)}</strong></span><span>${esc(deliveryChannel)}: <strong>${esc(deliveryStatus)}</strong></span></div><div class="report-summary">${counts.map(outcome=>`<div class="report-stat"><strong>${r.assertions.filter(c=>c.outcome===outcome).length}</strong><span>${title(outcome)}</span></div>`).join('')}</div><p>${esc(r.stop_reason)}</p><h3>Checks & evidence</h3>`;html+=r.assertions.map(c=>`<details class="report-check"><summary><span>${esc(ruleLabels[c.rule_id]||c.rule_id)}</span><span class="badge ${esc(c.outcome)}">${esc(c.outcome)}</span></summary><div class="detail-content"><p>Expected</p><pre>${esc(typeof c.expected==='string'?c.expected:JSON.stringify(c.expected,null,2))}</pre><p>Observed</p><pre>${esc(JSON.stringify(c.actual,null,2))}</pre>${evidenceLinks(runId,c.evidence_refs)}</div></details>`).join('');html+='<h3>Findings & likely faulty code</h3>';if(!r.bug_candidates.length)html+='<div class="review">No failing checks were recorded in this run.</div>';for(const bug of r.bug_candidates){const d=bug.diagnosis||{};html+=`<article class="finding"><h4>${esc(ruleLabels[bug.rule_id]||bug.rule_id)}</h4><div class="report-meta"><span>Behavior: ${esc(bug.behavioral_status)}</span><span>Cause: ${esc(bug.root_cause_status)}</span></div><p>${esc(d.explanation||'Source diagnosis is not available for this finding.')}</p><div class="finding-label">Reproduction steps</div>${(d.replay||[]).map(replay=>`<p>Attempt ${replay.attempt} · ${replay.reproduced?'Reproduced':'Not reproduced'}</p><ol>${replay.steps.map(step=>`<li>${esc(typeof step==='string'?step:JSON.stringify(step))}</li>`).join('')}</ol>`).join('')||'<p>No completed replay was recorded.</p>'}<div class="finding-label">Likely source location</div>${d.source?`<p>${esc(d.source.file)}</p><pre>${esc((d.source.lines||[]).map(row=>`${row.line}: ${row.text}`).join('\n'))}</pre>`:'<p>Unconfirmed</p>'}<p>${esc(d.uncertainty||'')}</p>${evidenceLinks(runId,[...new Set([...(bug.evidence_refs||[]),...(d.evidence_refs||[])])])}</article>`;}html+='<h3>Agent activity</h3><div class="report-summary">'+agents.map(([role,name])=>`<div class="report-stat"><strong>${format(r.agent_activity?.[role]?.executed_actions)}</strong><span>${name}</span></div>`).join('')+'</div>';if(r.agent_reviews?.diagnosis?.conclusion)html+=`<div class="review">${esc(r.agent_reviews.diagnosis.conclusion)}</div>`;html+='<h3>Evidence library</h3>'+evidenceLinks(runId,data.evidence);$('report-content').innerHTML=html;if(!$('report-dialog').open)$('report-dialog').showModal();}
$('show-report').addEventListener('click',()=>showReport(state.runId).catch(error=>notify(error.message,true)));$('close-report').addEventListener('click',()=>$('report-dialog').close());$('report-dialog').addEventListener('click',event=>{if(event.target===$('report-dialog')){const rect=event.target.getBoundingClientRect();if(event.clientX<rect.left||event.clientX>rect.right||event.clientY<rect.top||event.clientY>rect.bottom)event.target.close();}});
async function initialize(){renderAgents(null);try{const data=await api('/api/projects');state.projects=data.projects;state.defaults=data.defaults;state.inherited=data.inherited_secrets;const saved=localStorage.getItem('qa-project');selectProject(state.projects.some(p=>p.id===saved)?saved:state.projects[0]?.id);const runs=await loadRuns();if(runs.current_run_id||runs.runs[0])await selectRun(runs.current_run_id||runs.runs[0].run_id);if(location.pathname==='/browser-workspace')showView('setup');if(!state.projects.length)notify('Create a project to connect your target and start a new run.');}catch(error){notify(error.message,true);}}
initialize();
