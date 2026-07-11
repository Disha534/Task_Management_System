// Since the frontend is served by Flask, no base URL is needed.
const API_BASE = '';

async function apiGet(path) {
    const res = await fetch(API_BASE + path, {
        credentials: 'include'
    });
    const data = await res.json().catch(() => ({}));
    return { ok: res.ok, status: res.status, data };
}

async function apiPost(path, body) {
    const res = await fetch(API_BASE + path, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        credentials: 'include',
        body: JSON.stringify(body)
    });

    const data = await res.json().catch(() => ({}));
    return { ok: res.ok, status: res.status, data };
}

async function apiPut(path, body) {
    const res = await fetch(API_BASE + path, {
        method: 'PUT',
        headers: {
            'Content-Type': 'application/json'
        },
        credentials: 'include',
        body: JSON.stringify(body)
    });

    const data = await res.json().catch(() => ({}));
    return { ok: res.ok, status: res.status, data };
}

async function apiDelete(path) {
    const res = await fetch(API_BASE + path, {
        method: 'DELETE',
        credentials: 'include'
    });

    const data = await res.json().catch(() => ({}));
    return { ok: res.ok, status: res.status, data };
}


// ================= DASHBOARD =================

if (document.getElementById('taskForm')) {

    const employeeSelect = document.getElementById('employeeSelect');
    const taskTitleSelect = document.getElementById('taskTitle');
    const taskRows = document.getElementById('taskRows');
    const taskError = document.getElementById('taskError');

    async function init() {

        const employeesRes = await apiGet('/api/employees');

        if (!employeesRes.ok) {
            window.location.href = "/";
            return;
        }

        employeesRes.data.forEach(emp => {
            const option = document.createElement('option');
            option.value = emp.employee_id;
            option.textContent = emp.employee_name;
            employeeSelect.appendChild(option);
        });

        const titleRes = await apiGet('/api/task-title-options');

        if (titleRes.ok) {
            titleRes.data.forEach(title => {
                const option = document.createElement('option');
                option.value = title;
                option.textContent = title;
                taskTitleSelect.appendChild(option);
            });
        }

        loadTasks();
    }

    async function loadTasks() {

        const res = await apiGet('/api/tasks');

        if (!res.ok) return;

        taskRows.innerHTML = '';

        res.data.forEach(task => {

            const row = document.createElement('tr');

            row.innerHTML = `
                <td>${task.task_id}</td>
                <td>${task.employee_name ?? '-'}</td>
                <td>${task.task_title}</td>
                <td>${task.completed}</td>
                <td>
                    <button
                        class="btn btn-ghost"
                        data-id="${task.task_id}"
                        data-status="${!task.completed}">
                        ${task.completed ? "Mark Incomplete" : "Mark Complete"}
                    </button>
                </td>
            `;

            taskRows.appendChild(row);
        });

        document.querySelectorAll('[data-id]').forEach(button => {

            button.addEventListener('click', async () => {

                const id = button.dataset.id;
                const status = button.dataset.status === 'true';

                await apiPut(`/api/tasks/${id}`, {
                    completed: status
                });

                loadTasks();

            });

        });

    }

    document.getElementById('taskForm').addEventListener('submit', async (e) => {

        e.preventDefault();

        taskError.textContent = '';

        const payload = {

            employee_id: employeeSelect.value,

            task_title: taskTitleSelect.value,

            completed: document.getElementById('completed').value === 'true'

        };

        const res = await apiPost('/api/tasks', payload);

        if (res.ok) {

            e.target.reset();

            loadTasks();

        } else {

            taskError.textContent = res.data.error || "Could not create task.";

        }

    });

    document.getElementById('logoutBtn').addEventListener('click', async () => {

        await apiPost('/api/logout', {});

        window.location.href = "/";

    });

    init();

}