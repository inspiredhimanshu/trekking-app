<template>
    <Navbar />
    <div class="container mt-4" v-if="role && role.toLowerCase() === 'admin'">
      <div class="d-flex justify-content-between align-items-center mb-4">
        <h2 class="fw-bold text-dark header-title">Staff Management</h2>
        <router-link
          to="/admin/add-manager"
          class="btn btn-primary shadow-sm px-4 py-2 add-btn"
        >
          <i class="bi bi-plus-lg me-2"></i>Add Trek Manager
        </router-link>
      </div>

      <!-- Search -->
      <div class="mb-3">
        <input
          type="text"
          class="form-control"
          v-model="searchQuery"
          placeholder="Search staff by name, email, or ID..."
        />
      </div>

      <!-- Error state -->
      <div v-if="error" class="alert alert-danger shadow-sm" role="alert">
        {{ error }}
      </div>

      <!-- Loading state -->
      <div v-if="loading" class="text-center py-5">
        <div class="spinner-border text-primary" role="status">
          <span class="visually-hidden">Loading Staff...</span>
        </div>
      </div>

      <!-- Empty state -->
      <div
        v-if="filteredManagers.length === 0 && !loading"
        class="text-center py-5 shadow-sm rounded bg-white my-4 border border-light"
      >
        <div class="mb-3 text-muted fs-1">👤</div>
        <h4 class="text-secondary fw-semibold">No Trek Managers Found</h4>
        <p class="text-muted">
          Start by adding your first trek manager using the button above.
        </p>
      </div>

      <!-- Managers Table -->
      <div
        v-if="filteredManagers.length > 0 && !loading"
        class="card shadow-sm border-0 rounded-3 mb-5"
      >
        <div class="table-responsive">
          <table class="table table-hover align-middle mb-0 text-nowrap">
            <thead
              class="bg-light text-secondary font-weight-bold text-uppercase fs-7"
            >
              <tr>
                <th scope="col" class="ps-4 py-3">Name</th>
                <th scope="col" class="py-3">Email</th>
                <th scope="col" class="py-3">Phone Number</th>
                <th scope="col" class="py-3">Status</th>
                <th scope="col" class="pe-4 py-3 text-end">Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="manager in filteredManagers"
                :key="manager.id"
                class="manager-row"
              >
                <td class="ps-4 py-3">
                  <span class="fw-bold text-dark fs-6">{{ manager.name }}</span>
                </td>
                <td class="py-3">
                  <span class="text-muted">{{ manager.email }}</span>
                </td>
                <td class="py-3">
                  <span class="text-muted">{{ manager.phone_number }}</span>
                </td>
                <td class="py-3">
                  <span
                    :class="statusClass(manager.status)"
                    class="badge rounded-pill text-capitalize px-3 py-1"
                  >
                    {{ manager.status }}
                  </span>
                </td>
                <td class="pe-4 py-3 text-end">
                  <button
                    class="btn btn-sm px-3 mx-3 rounded-pill me-1"
                    :class="manager.status === 'blacklisted' ? 'btn-success' : 'btn-outline-danger'"
                    @click="toggleBlacklist(manager)"
                  >
                    {{ manager.status === 'blacklisted' ? 'Unblacklist' : 'Blacklist' }}
                  </button>
                  <router-link
                    :to="'/admin/edit-manager/' + manager.id"
                    class="btn btn-outline-primary btn-sm px-3 rounded-pill me-1 edit-btn"
                  >
                    <i class="bi bi-pencil-square me-1"></i>Edit
                  </router-link>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
</template>

<script setup>
import { ref, onMounted, computed } from "vue";
import { useRouter } from "vue-router";
import api from "../../services/api";
import Navbar from "../../components/Navbar.vue";
import { useUserStore } from "../../stores/user";

const router = useRouter();
const userStore = useUserStore();
const role = computed(() => userStore.role);

const managers = ref([]);
const loading = ref(true);
const error = ref(null);
const searchQuery = ref("");

const filteredManagers = computed(() => {
  if (!searchQuery.value) return managers.value;
  const q = searchQuery.value.toLowerCase();
  return managers.value.filter(
    (m) =>
      m.name.toLowerCase().includes(q) ||
      m.email.toLowerCase().includes(q) ||
      String(m.id).includes(q),
  );
});

const loadManagers = () => {
  loading.value = true;
  error.value = null;

  api
    .get("/api/admin/trek_managers")
    .then((response) => {
      managers.value = response.data.managers || [];
      loading.value = false;
    })
    .catch((err) => { 
      const errorMsg =
        err.response?.data?.message ||
        err.response?.data?.error ||
        "Failed to load staff.";
      error.value = errorMsg;
      loading.value = false;

      if (err.response?.status === 401 || err.response?.status === 403) {
        userStore.clearUser();
        router.push("/");
      }
    });
};

const statusClass = (status) => {
  const stat = (status || "").toLowerCase();
  if (stat === "unassigned") return "bg-secondary text-white";
  if (stat === "assigned") return "bg-primary text-white";
  if (stat === "blacklisted") return "bg-danger text-white";
  return "bg-secondary text-white";
};

const toggleBlacklist = async (manager) => {
  const action = manager.status === 'blacklisted' ? 'unblacklist' : 'blacklist';
  if (!confirm(`Are you sure you want to ${action} "${manager.name}"?`)) return;
  try {
    const response = await api.put(`/api/admin/trek_manager/${manager.id}/toggle_blacklist`);
    alert(response.data.message);
    loadManagers();
  } catch (err) {
    const errorMsg = err.response?.data?.message || `Failed to ${action} manager.`;
    alert(errorMsg);
  }
};

onMounted(() => {
  if (role.value?.toLowerCase() !== "admin") {
    router.push("/");
  } else {
    loadManagers();
  }
});
</script>

<style scoped>
.header-title {
  font-family: "Outfit", "Inter", sans-serif;
  letter-spacing: -0.5px;
}

.manager-row {
  transition: background-color 0.2s ease;
}

.manager-row:hover {
  background-color: rgba(248, 249, 250, 0.8) !important;
}

.edit-btn,
.add-btn {
  transition: all 0.2s ease-in-out;
}

.edit-btn:hover {
  transform: translateY(-1px);
}

.add-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.08) !important;
}

.fs-7 {
  font-size: 0.8rem;
}
</style>
