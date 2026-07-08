<template>
  <Navbar />
  <div class="container mt-4" v-if="role && role.toLowerCase() === 'admin'">
    <div class="d-flex justify-content-between align-items-center mb-4">
      <h2 class="fw-bold text-dark header-title">Treks Management</h2>
      <router-link to="/admin/add-trek" class="btn btn-primary shadow-sm px-4 py-2 add-btn">
        <i class="bi bi-plus-lg me-2"></i>Add New Trek
      </router-link>
    </div>

    <!-- Search -->
    <div class="mb-3">
      <input
        type="text"
        class="form-control"
        v-model="searchQuery"
        placeholder="Search treks by name, location, or ID..."
      />
    </div>

    <!-- Error or Empty State -->
    <div v-if="error" class="alert alert-danger shadow-sm" role="alert">
      {{ error }}
    </div>

    <div v-if="filteredTreks.length === 0 && !loading" class="text-center py-5 shadow-sm rounded bg-white my-4 border border-light">
      <div class="mb-3 text-muted fs-1">🏔️</div>
      <h4 class="text-secondary fw-semibold">No Treks Found</h4>
      <p class="text-muted">Start by adding your first trek using the button above.</p>
    </div>

    <!-- Loading State -->
    <div v-if="loading" class="text-center py-5">
      <div class="spinner-border text-primary" role="status">
        <span class="visually-hidden">Loading...</span>
      </div>
    </div>

    <!-- Treks Table -->
    <div v-if="filteredTreks.length > 0 && !loading" class="card shadow-sm border-0 rounded-3 mb-5">
      <div class="table-responsive">
        <table class="table table-hover align-middle mb-0 text-nowrap">
          <thead class="bg-light text-secondary font-weight-bold text-uppercase fs-7">
            <tr>
              <th scope="col" class="ps-4 py-3">Trek Name</th>
              <th scope="col" class="py-3">Location</th>
              <th scope="col" class="py-3">Difficulty</th>
              <th scope="col" class="py-3">Duration</th>
              <th scope="col" class="py-3">Dates</th>
              <th scope="col" class="py-3">Slots (Avail / Total)</th>
              <th scope="col" class="py-3">Trek Manager</th>
              <th scope="col" class="py-3">Status</th>
              <th scope="col" class="pe-4 py-3 text-end">Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="trek in filteredTreks" :key="trek.id" class="trek-row">
              <td class="ps-4 py-3">
                <span class="fw-bold text-dark fs-6">{{ trek.trek_name }}</span>
              </td>
              <td class="py-3">
                <span class="text-muted"><i class="bi bi-geo-alt-fill text-danger me-1"></i>{{ trek.location }}</span>
              </td>
              <td class="py-3">
                <span :class="difficultyClass(trek.difficulty_level)" class="badge rounded-pill text-capitalize px-3 py-1">
                  {{ trek.difficulty_level }}
                </span>
              </td>
              <td class="py-3">
                <span class="fw-semibold">{{ trek.duration }} Days</span>
              </td>
              <td class="py-3 text-muted fs-7">
                <div>Start: {{ formatDate(trek.start_date) }}</div>
                <div>End: {{ formatDate(trek.end_date) }}</div>
              </td>
              <td class="py-3">
                <span class="fw-semibold text-primary">{{ trek.available_slots }}</span>
                <span class="text-muted"> / {{ trek.total_slots }}</span>
              </td>
              <td class="py-3">
                <span class="badge bg-light text-dark border border-light-subtle px-3 py-1">
                  {{ trek.trek_manager_name }}
                </span>
              </td>
              <td class="py-3">
                <span :class="statusClass(trek.status)" class="badge rounded-pill text-capitalize px-3 py-1">
                  {{ trek.status }}
                </span>
              </td>
              <td class="pe-4 py-3 text-end">
                <router-link :to="'/admin/edit-trek/' + trek.id" class="btn btn-outline-primary btn-sm px-3 mx-1 rounded-pill me-1 edit-btn">
                  <i class="bi bi-pencil-square me-1"></i>Edit
                </router-link>
                <button
                  class="btn btn-sm px-3 rounded-pill btn-outline-danger"
                  title="Delete this trek"
                  @click="deleteTrek(trek)"
                >
                  Delete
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
import { ref, onMounted, computed } from 'vue';
import { useRouter } from 'vue-router';
import api from "../../services/api";
import Navbar from "../../components/Navbar.vue";
import { useUserStore } from "../../stores/user";

const router = useRouter();
const userStore = useUserStore();
const role = computed(() => userStore.role);

const allTreks = ref([]);
const loading = ref(true);
const error = ref(null);
const searchQuery = ref('');

const filteredTreks = computed(() => {
  if (!searchQuery.value) return allTreks.value;
  const q = searchQuery.value.toLowerCase();
  return allTreks.value.filter(t =>
    t.trek_name.toLowerCase().includes(q) ||
    t.location.toLowerCase().includes(q) ||
    String(t.id).includes(q)
  );
});

const loadTreks = async () => {
  loading.value = true;
  error.value = null;
  try {
    const response = await api.get("/api/admin/trek");
    allTreks.value = response.data.treks || [];
  } catch (err) {
    const errorMsg = err.response?.data?.message || err.response?.data?.error || "Failed to load treks.";
    error.value = errorMsg;
    if (err.response?.status === 401 || err.response?.status === 403) {
      userStore.clearUser();
      router.push("/");
    }
  } finally {
    loading.value = false;
  }
};

const formatDate = (dateStr) => {
  if (!dateStr) return "-";
  const date = new Date(dateStr);
  return date.toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric'
  });
};

const difficultyClass = (level) => {
  const lvl = (level || "").toLowerCase();
  if (lvl === "easy") return "bg-success-subtle text-success border border-success-subtle";
  if (lvl === "medium" || lvl === "moderate") return "bg-warning-subtle text-warning-emphasis border border-warning-subtle";
  if (lvl === "hard" || lvl === "difficult") return "bg-danger-subtle text-danger border border-danger-subtle";
  return "bg-secondary-subtle text-secondary";
};

const statusClass = (status) => {
  const stat = (status || "").toLowerCase();
  if (stat === "open") return "bg-success text-white";
  if (stat === "inactive") return "bg-secondary text-white";
  if (stat === "closed") return "bg-warning text-dark";
  if (stat === "active") return "bg-primary text-white";
  if (stat === "done") return "bg-info text-white";
  return "bg-secondary text-white";
};

const deleteTrek = async (trek) => {
  if (!confirm(`Are you sure you want to delete "${trek.trek_name}"? This will also remove all its bookings.`)) return;
  try {
    await api.delete(`/api/admin/delete_trek/${trek.id}`);
    alert("Trek deleted successfully");
    loadTreks();
  } catch (err) {
    const errorMsg = err.response?.data?.message || "Failed to delete trek.";
    alert(errorMsg);
  }
};

onMounted(() => {
  if (role.value?.toLowerCase() !== 'admin') {
    router.push("/");
  } else {
    loadTreks();
  }
});
</script>

<style scoped>
.header-title {
  font-family: 'Outfit', 'Inter', sans-serif;
  letter-spacing: -0.5px;
}

.trek-row {
  transition: background-color 0.2s ease;
}

.trek-row:hover {
  background-color: rgba(248, 249, 250, 0.8) !important;
}

.edit-btn, .add-btn {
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
