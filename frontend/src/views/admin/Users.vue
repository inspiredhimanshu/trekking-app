<template>
    <Navbar />
    <div class="container mt-4" v-if="role && role.toLowerCase() === 'admin'">
      <div class="d-flex justify-content-between align-items-center mb-4">
        <h2 class="fw-bold text-dark">Users Management</h2>
      </div>

      <!-- Search -->
      <div class="mb-3">
        <input
          type="text"
          class="form-control"
          v-model="searchQuery"
          placeholder="Search by name or email..."
          @input="loadUsers"
        />
      </div>

      <!-- Error -->
      <div v-if="error" class="alert alert-danger shadow-sm" role="alert">
        {{ error }}
      </div>

      <!-- Loading -->
      <div v-if="loading" class="text-center py-5">
        <div class="spinner-border text-primary" role="status">
          <span class="visually-hidden">Loading...</span>
        </div>
      </div>

      <!-- Empty -->
      <div
        v-if="users.length === 0 && !loading"
        class="text-center py-5 shadow-sm rounded bg-white my-4 border border-light"
      >
        <div class="mb-3 text-muted fs-1">👤</div>
        <h4 class="text-secondary fw-semibold">No Users Found</h4>
        <p class="text-muted">No registered users match your search.</p>
      </div>

      <!-- Users Table -->
      <div
        v-if="users.length > 0 && !loading"
        class="card shadow-sm border-0 rounded-3 mb-5"
      >
        <div class="table-responsive">
          <table class="table table-hover align-middle mb-0 text-nowrap">
            <thead class="bg-light text-secondary text-uppercase small">
              <tr>
                <th scope="col" class="ps-4 py-3">ID</th>
                <th scope="col" class="py-3">Name</th>
                <th scope="col" class="py-3">Email</th>
                <th scope="col" class="py-3">Status</th>
                <th scope="col" class="pe-4 py-3 text-end">Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="u in users" :key="u.id">
                <td class="ps-4 py-3 text-muted">{{ u.id }}</td>
                <td class="py-3">
                  <span class="fw-bold text-dark">{{ u.name }}</span>
                </td>
                <td class="py-3">
                  <span class="text-muted">{{ u.email }}</span>
                </td>
                <td class="py-3">
                  <span
                    :class="
                      u.status
                        ? 'bg-success text-white'
                        : 'bg-danger text-white'
                    "
                    class="badge rounded-pill px-3 py-1"
                  >
                    {{ u.status ? "Active" : "Blacklisted" }}
                  </span>
                </td>
                <td class="pe-4 py-3 text-end">
                  <button
                    v-if="u.status"
                    class="btn btn-outline-danger btn-sm px-3"
                    @click="toggleStatus(u)"
                  >
                    Blacklist
                  </button>
                  <button
                    v-else
                    class="btn btn-outline-success btn-sm px-3"
                    @click="toggleStatus(u)"
                  >
                    Activate
                  </button>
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

const users = ref([]);
const loading = ref(true);
const error = ref(null);
const searchQuery = ref("");

const loadUsers = async () => {
  loading.value = true;
  error.value = null;
  try {
    const params = {};
    if (searchQuery.value) params.search = searchQuery.value;
    const response = await api.get("/api/admin/users", { params });
    users.value = response.data.users || [];
  } catch (err) {
    const errorMsg = err.response?.data?.message || "Failed to load users.";
    error.value = errorMsg;
    if (err.response?.status === 401 || err.response?.status === 403) {
      userStore.clearUser();
      router.push("/");
    }
  } finally {
    loading.value = false;
  }
};

const toggleStatus = async (u) => {
  const action = u.status ? "blacklist" : "activate";
  if (!confirm(`Are you sure you want to ${action} user "${u.name}"?`)) return;

  try {
    const response = await api.put(`/api/admin/user/${u.id}/toggle_status`);
    u.status = response.data.status;
    alert(response.data.message);
  } catch (err) {
    const errorMsg = err.response?.data?.message || `Failed to ${action} user.`;
    alert(errorMsg);
  }
};

onMounted(() => {
  if (role.value?.toLowerCase() !== "admin") {
    router.push("/");
  } else {
    loadUsers();
  }
});
</script>
