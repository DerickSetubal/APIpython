const taskList = document.querySelector('#task-list');
const emptyState = document.querySelector('#empty-state');
const feedback = document.querySelector('#feedback');
const form = document.querySelector('#task-form');
let tasks = [];
let currentFilter = 'all';

function showFeedback(message, isSuccess = false) {
  feedback.textContent = message;
  feedback.className = isSuccess ? 'feedback success' : 'feedback';
  if (message) setTimeout(() => { feedback.textContent = ''; feedback.className = 'feedback'; }, 3500);
}

function render() {
  const visibleTasks = tasks.filter((task) => currentFilter === 'all' || (currentFilter === 'done' ? task.concluida : !task.concluida));
  taskList.innerHTML = visibleTasks.map((task, index) => `
    <article class="task ${task.concluida ? 'done' : ''}" style="animation-delay: ${index * 45}ms">
      <button class="task-check" data-action="toggle" data-id="${task.id}" aria-label="${task.concluida ? 'Reabrir' : 'Concluir'} tarefa"></button>
      <div class="task-content"><p class="task-title">${escapeHtml(task.titulo)}</p>${task.descricao ? `<p class="task-description">${escapeHtml(task.descricao)}</p>` : ''}</div>
      <div class="task-actions"><button class="icon-button" data-action="delete" data-id="${task.id}" aria-label="Excluir tarefa" title="Excluir">×</button></div>
    </article>`).join('');
  emptyState.hidden = visibleTasks.length > 0;
  document.querySelector('#total-count').textContent = tasks.length;
  document.querySelector('#pending-count').textContent = tasks.filter((task) => !task.concluida).length;
  const done = tasks.filter((task) => task.concluida).length;
  document.querySelector('#done-count').textContent = done;
  const progress = tasks.length ? Math.round(done / tasks.length * 100) : 0;
  document.querySelector('#progress-value').textContent = `${progress}%`;
  document.querySelector('#progress-bar').style.width = `${progress}%`;
}

function escapeHtml(value) {
  return value.replace(/[&<>'"]/g, (character) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', "'": '&#39;', '"': '&quot;' }[character]));
}

async function loadTasks() {
  try {
    const response = await fetch('/tasks');
    if (!response.ok) throw new Error('Nao foi possivel carregar as tarefas.');
    tasks = await response.json();
    render();
  } catch (error) { showFeedback(error.message); }
}

async function updateTask(id, changes) {
  const response = await fetch(`/tasks/${id}`, { method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(changes) });
  if (!response.ok) throw new Error('Nao foi possivel atualizar a tarefa.');
  return response.json();
}

taskList.addEventListener('click', async (event) => {
  const button = event.target.closest('[data-action]');
  if (!button) return;
  const id = Number(button.dataset.id);
  const task = tasks.find((item) => item.id === id);
  try {
    if (button.dataset.action === 'toggle') {
      const updated = await updateTask(id, { concluida: !task.concluida });
      tasks = tasks.map((item) => item.id === id ? updated : item);
    } else if (button.dataset.action === 'delete') {
      const response = await fetch(`/tasks/${id}`, { method: 'DELETE' });
      if (!response.ok) throw new Error('Nao foi possivel excluir a tarefa.');
      tasks = tasks.filter((item) => item.id !== id);
      showFeedback('Tarefa removida.', true);
    }
    render();
  } catch (error) { showFeedback(error.message); }
});

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  const title = form.elements.titulo.value.trim();
  const description = form.elements.descricao.value.trim();
  if (!title) return;
  try {
    const response = await fetch('/tasks', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ titulo: title, descricao: description || null }) });
    if (!response.ok) throw new Error('Nao foi possivel criar a tarefa.');
    tasks.push(await response.json());
    form.reset();
    showFeedback('Tarefa adicionada.', true);
    render();
  } catch (error) { showFeedback(error.message); }
});

document.querySelectorAll('.filter').forEach((button) => button.addEventListener('click', () => {
  document.querySelector('.filter.active').classList.remove('active');
  button.classList.add('active');
  currentFilter = button.dataset.filter;
  render();
}));

document.querySelector('#today').textContent = new Intl.DateTimeFormat('pt-BR', { day: '2-digit', month: 'short' }).format(new Date()).replace('.', '');
loadTasks();
