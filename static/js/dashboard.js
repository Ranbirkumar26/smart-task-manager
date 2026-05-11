/* dashboard.js — Smart Task Manager frontend logic */

const socket = io();
let allTasks = [];
let activeFilter = "all";

// ─── WebSocket Events ─────────────────────────────────────────────────────────

socket.on("connect", () => {
    setWsStatus(true);
});

socket.on("disconnect", () => {
    setWsStatus(false);
});

socket.on("connected", (data) => {
    setWsStatus(true);
});

socket.on("task_created", (task) => {
    showNotification(`New task added: "${task.title}"`);
    loadTasks();
    loadAnalytics();
});

socket.on("task_updated", (task) => {
    showNotification(`Task updated: "${task.title}"`);
    loadTasks();
    loadAnalytics();
});

socket.on("task_deleted", (data) => {
    showNotification(`Task removed.`);
    loadTasks();
    loadAnalytics();
});

function setWsStatus(connected) {
    const dot = document.getElementById("ws-dot");
    const label = document.getElementById("ws-label");
    if (connected) {
        dot.className = "ws-dot connected";
        label.textContent = "Live updates active";
    } else {
        dot.className = "ws-dot error";
        label.textContent = "Disconnected — refreshing may help";
    }
}

// ─── Notifications ────────────────────────────────────────────────────────────

function showNotification(message) {
    const area = document.getElementById("notification-area");
    const el = document.createElement("div");
    el.className = "notification";
    el.textContent = message;
    area.prepend(el);
    setTimeout(() => el.remove(), 4000);
}

// ─── Analytics ────────────────────────────────────────────────────────────────

async function loadAnalytics() {
    try {
        const res = await fetch("/analytics/summary");
        if (!res.ok) return;
        const data = await res.json();

        document.getElementById("stat-total").textContent = data.total_tasks;
        document.getElementById("stat-completed").textContent = data.completed_tasks;
        document.getElementById("stat-pending").textContent = data.pending_tasks;
        document.getElementById("stat-inprogress").textContent = data.in_progress_tasks;
        document.getElementById("stat-percent").textContent = data.completion_percentage + "%";
        document.getElementById("progress-bar").style.width = data.completion_percentage + "%";
    } catch (err) {
        console.error("Failed to load analytics:", err);
    }
}

// ─── Task Loading & Rendering ─────────────────────────────────────────────────

async function loadTasks() {
    try {
        const res = await fetch("/api/tasks");
        if (!res.ok) return;
        const data = await res.json();
        allTasks = data.tasks;
        renderTasks();
    } catch (err) {
        console.error("Failed to load tasks:", err);
    }
}

function renderTasks() {
    const container = document.getElementById("task-list");
    const tasks = activeFilter === "all"
        ? allTasks
        : allTasks.filter(t => t.status === activeFilter);

    if (tasks.length === 0) {
        container.innerHTML = `<p class="empty-state">${
            activeFilter === "all"
                ? "No tasks yet. Add your first task above."
                : `No tasks with status "${activeFilter.replace("_", " ")}".`
        }</p>`;
        return;
    }

    container.innerHTML = tasks.map(task => `
        <div class="task-card priority-${task.priority} status-${task.status}" id="task-${task.id}">
            <div class="task-body">
                <div class="task-title">${escapeHtml(task.title)}</div>
                ${task.description ? `<div class="task-desc">${escapeHtml(task.description)}</div>` : ""}
                <div class="task-meta">
                    <span class="badge badge-${task.priority}">${task.priority}</span>
                    <span class="badge badge-${task.status}">${task.status.replace("_", " ")}</span>
                    <span class="task-date">${formatDate(task.created_at)}</span>
                </div>
            </div>
            <div class="task-actions">
                ${task.status !== "completed"
                    ? `<button class="btn btn-success btn-sm" onclick="markComplete(${task.id})">Done</button>`
                    : ""}
                <button class="btn btn-outline btn-sm" onclick="openEditModal(${task.id})">Edit</button>
                <button class="btn btn-danger btn-sm" onclick="deleteTask(${task.id})">Delete</button>
            </div>
        </div>
    `).join("");
}

// ─── Filter ───────────────────────────────────────────────────────────────────

function filterTasks(filter, btn) {
    activeFilter = filter;
    document.querySelectorAll(".filter-btn").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    renderTasks();
}

// ─── Add Task ─────────────────────────────────────────────────────────────────

async function addTask() {
    const title = document.getElementById("task-title").value.trim();
    const description = document.getElementById("task-description").value.trim();
    const priority = document.getElementById("task-priority").value;
    const status = document.getElementById("task-status").value;

    if (!title) {
        alert("Please enter a task title.");
        return;
    }

    try {
        const res = await fetch("/api/tasks", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ title, description, priority, status })
        });

        const data = await res.json();

        if (!res.ok) {
            alert(data.error || "Failed to add task.");
            return;
        }

        // Clear inputs
        document.getElementById("task-title").value = "";
        document.getElementById("task-description").value = "";
        document.getElementById("task-priority").value = "medium";
        document.getElementById("task-status").value = "pending";

        // WebSocket will trigger reload, but also update manually for instant feedback
        allTasks.unshift(data.task);
        renderTasks();
        loadAnalytics();
    } catch (err) {
        console.error("Add task error:", err);
    }
}

// ─── Mark Complete (quick action) ─────────────────────────────────────────────

async function markComplete(taskId) {
    try {
        const res = await fetch(`/api/tasks/${taskId}`, {
            method: "PUT",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ status: "completed" })
        });

        if (!res.ok) {
            const data = await res.json();
            alert(data.error || "Failed to update task.");
            return;
        }

        loadTasks();
        loadAnalytics();
    } catch (err) {
        console.error("Mark complete error:", err);
    }
}

// ─── Delete Task ──────────────────────────────────────────────────────────────

async function deleteTask(taskId) {
    if (!confirm("Are you sure you want to delete this task?")) return;

    try {
        const res = await fetch(`/api/tasks/${taskId}`, { method: "DELETE" });

        if (!res.ok) {
            const data = await res.json();
            alert(data.error || "Failed to delete task.");
            return;
        }

        allTasks = allTasks.filter(t => t.id !== taskId);
        renderTasks();
        loadAnalytics();
    } catch (err) {
        console.error("Delete task error:", err);
    }
}

// ─── Edit Modal ───────────────────────────────────────────────────────────────

function openEditModal(taskId) {
    const task = allTasks.find(t => t.id === taskId);
    if (!task) return;

    document.getElementById("edit-task-id").value = task.id;
    document.getElementById("edit-title").value = task.title;
    document.getElementById("edit-description").value = task.description || "";
    document.getElementById("edit-priority").value = task.priority;
    document.getElementById("edit-status").value = task.status;

    document.getElementById("edit-modal").style.display = "flex";
}

function closeModal() {
    document.getElementById("edit-modal").style.display = "none";
}

async function saveEdit() {
    const taskId = document.getElementById("edit-task-id").value;
    const title = document.getElementById("edit-title").value.trim();
    const description = document.getElementById("edit-description").value.trim();
    const priority = document.getElementById("edit-priority").value;
    const status = document.getElementById("edit-status").value;

    if (!title) {
        alert("Title cannot be empty.");
        return;
    }

    try {
        const res = await fetch(`/api/tasks/${taskId}`, {
            method: "PUT",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ title, description, priority, status })
        });

        const data = await res.json();

        if (!res.ok) {
            alert(data.error || "Failed to update task.");
            return;
        }

        closeModal();
        loadTasks();
        loadAnalytics();
    } catch (err) {
        console.error("Save edit error:", err);
    }
}

// Close modal on overlay click
document.getElementById("edit-modal").addEventListener("click", function(e) {
    if (e.target === this) closeModal();
});

// ─── Helpers ──────────────────────────────────────────────────────────────────

function escapeHtml(str) {
    const div = document.createElement("div");
    div.appendChild(document.createTextNode(str));
    return div.innerHTML;
}

function formatDate(isoString) {
    const d = new Date(isoString);
    return d.toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric" });
}

// ─── Init ─────────────────────────────────────────────────────────────────────

document.addEventListener("DOMContentLoaded", () => {
    loadTasks();
    loadAnalytics();
});
