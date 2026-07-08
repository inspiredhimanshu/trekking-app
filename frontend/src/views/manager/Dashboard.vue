<template>
  <Navbar />
  <div class="container mt-4 mb-5">
    <div class="mb-4">
      <h2 class="fw-bold text-dark">Manager Dashboard</h2>
      <p class="text-muted">Manage your assigned treks</p>
    </div>

    <!-- Error -->
    <div v-if="error" class="alert alert-danger shadow-sm" role="alert">
      {{ error }}
    </div>

    <!-- Success -->
    <div v-if="success" class="alert alert-success shadow-sm" role="alert">
      {{ success }}
    </div>

    <!-- Loading -->
    <div v-if="loading" class="text-center py-5">
      <div class="spinner-border text-primary" role="status">
        <span class="visually-hidden">Loading...</span>
      </div>
    </div>

    <!-- No treks assigned -->
    <div v-if="!loading && treks.length === 0" class="text-center py-5 shadow-sm rounded bg-white my-4 border">
      <div class="mb-3 text-muted fs-1"></div>
      <h4 class="text-secondary fw-semibold">No Treks Assigned</h4>
      <p class="text-muted">You don't have any treks assigned to you yet. Please contact the admin.</p>
    </div>

    <!-- Assigned Treks -->
    <div v-if="!loading && treks.length > 0">
      <div class="card shadow-sm border-0 rounded-3 mb-4" v-for="trek in treks" :key="trek.id">
        <div class="card-body p-4">
          <div class="d-flex justify-content-between align-items-start mb-3">
            <div>
              <h4 class="fw-bold text-dark mb-1">{{ trek.trek_name }}</h4>
              <span :class="difficultyClass(trek.difficulty_level)" class="fw-bold text-capitalize">
                {{ trek.difficulty_level }}
              </span>
            </div>
            <span :class="statusBadge(trek.status)" class="badge rounded-pill text-capitalize px-3 py-2 fs-6">
              {{ statusLabel(trek.status) }}
            </span>
          </div>

          <!-- Trek Info -->
          <div class="row g-3 mb-3">
            <div class="col-md-3 col-6">
              <div class="text-center p-3 bg-light rounded">
                <div class="text-muted small mb-1">Location</div>
                <div class="fw-bold">{{ trek.location }}</div>
              </div>
            </div>
            <div class="col-md-3 col-6">
              <div class="text-center p-3 bg-light rounded">
                <div class="text-muted small mb-1">Duration</div>
                <div class="fw-bold text-primary">{{ trek.duration }} Days</div>
              </div>
            </div>
            <div class="col-md-3 col-6">
              <div class="text-center p-3 bg-light rounded">
                <div class="text-muted small mb-1">Dates</div>
                <div class="fw-bold small">{{ formatDate(trek.start_date) }} — {{ formatDate(trek.end_date) }}</div>
              </div>
            </div>
            <div class="col-md-3 col-6">
              <div class="text-center p-3 bg-light rounded">
                <div class="text-muted small mb-1">Slots</div>
                <div class="fw-bold">
                  <span class="text-primary">{{ trek.available_slots }}</span> / {{ trek.total_slots }}
                  <span class="text-muted small">({{ trek.total_bookings }} booked)</span>
                </div>
              </div>
            </div>
          </div>

          <!-- Actions -->
          <div class="d-flex flex-wrap gap-2 mt-3 pt-3 border-top">
            <!-- Status change buttons based on current status -->
            <button v-if="trek.status === 'open'" class="btn mx-3 btn-warning btn-sm px-3 rounded-pill"
              @click="changeStatus(trek.id, 'closed')">
              <i class="bi bi-x-circle me-1"></i> Close Bookings
            </button>

            <button v-if="trek.status === 'closed'" class="btn mx-3 btn-success btn-sm px-3 rounded-pill"
              @click="changeStatus(trek.id, 'open')">
              <i class="bi bi-arrow-counterclockwise me-1"></i> Reopen Bookings
            </button>

            <button v-if="trek.status === 'closed'" class="btn mx-3 btn-primary btn-sm px-3 rounded-pill"
              @click="changeStatus(trek.id, 'active')">
              <i class="bi bi-play-fill me-1"></i> Start Trek (Go Live)
            </button>

            <button v-if="trek.status === 'active'" class="btn mx-3 btn-info btn-sm px-3 rounded-pill text-white"
              @click="changeStatus(trek.id, 'done')">
              <i class="bi bi-check-circle me-1"></i> Mark as Completed
            </button>

            <!-- View Bookings -->
            <router-link :to="`/manager/trek/${trek.id}/bookings`"
              class="btn btn-outline-primary btn-sm px-3 rounded-pill">
              <i class="bi bi-people me-1"></i> View Bookings ({{ trek.total_bookings }})
            </router-link>

            <!-- Edit Slots -->
            <button v-if="trek.status === 'open'" class="btn btn-outline-secondary btn-sm px-3 mx-3 rounded-pill"
              @click="openSlotsModal(trek)">
              <i class="bi bi-sliders me-1"></i> Edit Slots
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Slots Edit Modal -->
    <div v-if="slotsModal.show" class="modal d-block" tabindex="-1" style="background: rgba(0,0,0,0.5);">
      <div class="modal-dialog modal-dialog-centered">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title fw-bold">Edit Slots — {{ slotsModal.trekName }}</h5>
            <button type="button" class="btn-close" @click="slotsModal.show = false"></button>
          </div>
          <div class="modal-body">
            <div class="mb-3 bg-light p-3 rounded text-center">
              <div class="text-muted small">Active Bookings</div>
              <div class="fw-bold fs-4 text-primary">{{ slotsModal.activeBookings }}</div>
            </div>
            <div class="mb-3">
              <label class="form-label fw-semibold">Total Slots</label>
              <input type="number" class="form-control" v-model.number="slotsModal.total" min="1" />
            </div>
          </div>
          <div class="modal-footer">
            <button class="btn btn-secondary" @click="slotsModal.show = false">Cancel</button>
            <button class="btn btn-primary" @click="saveSlots" :disabled="savingSlots">
              <span v-if="savingSlots" class="spinner-border spinner-border-sm me-1"></span>
              Save
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import api from '../../services/api';
import Navbar from '../../components/Navbar.vue';
import { useUserStore } from '../../stores/user';

const router = useRouter();
const userStore = useUserStore();

const treks = ref([]);
const loading = ref(true);
const error = ref(null);
const success = ref(null);
const savingSlots = ref(false);

const slotsModal = reactive({
  show: false,
  trekId: null,
  trekName: '',
  total: 0,
  activeBookings: 0
});

const loadDashboard = async () => {
  loading.value = true;
  error.value = null;
  try {
    const response = await api.get('/api/manager');
    treks.value = response.data.treks || [];
  } catch (err) {
    const errorMsg = err.response?.data?.message || 'Failed to load dashboard.';
    error.value = errorMsg;
    if (err.response?.status === 401 || err.response?.status === 403) {
      userStore.clearUser();
      router.push('/');
    }
  } finally {
    loading.value = false;
  }
};

const changeStatus = async (trekId, newStatus) => {
  const labels = { closed: 'Close Bookings', open: 'Reopen Bookings', active: 'Start Trek (Go Live)', done: 'Mark as Completed' };
  
  const trek = treks.value.find(t => t.id === trekId);
  let totalSlotsParam = null;

  if (newStatus === 'open' && trek && trek.available_slots === 0) {
    const promptVal = prompt(`This trek currently has 0 available slots. Please enter the new Total Slots limit to increase slots and reopen (current total is ${trek.total_slots}):`);
    if (promptVal === null) return; // User cancelled
    const newTotal = parseInt(promptVal);
    if (isNaN(newTotal) || newTotal <= trek.total_slots) {
      alert(`Invalid capacity. Total slots must be greater than current total (${trek.total_slots}) to reopen.`);
      return;
    }
    totalSlotsParam = newTotal;
  } else {
    if (!confirm(`Are you sure you want to "${labels[newStatus] || newStatus}"?`)) return;
  }

  error.value = null;
  success.value = null;
  try {
    const payload = { status: newStatus };
    if (totalSlotsParam !== null) {
      payload.total_slots = totalSlotsParam;
    }
    const response = await api.put(`/api/manager/trek/${trekId}/status`, payload);
    success.value = response.data.message || 'Status updated!';
    loadDashboard();
  } catch (err) {
    const errorMsg = err.response?.data?.message || 'Failed to update status.';
    error.value = errorMsg;
  }
};

const openSlotsModal = (trek) => {
  slotsModal.show = true;
  slotsModal.trekId = trek.id;
  slotsModal.trekName = trek.trek_name;
  slotsModal.total = trek.total_slots;
  slotsModal.activeBookings = trek.total_slots - trek.available_slots;
};

const saveSlots = async () => {
  if (slotsModal.total < slotsModal.activeBookings) {
    alert(`Total slots cannot be less than active bookings (${slotsModal.activeBookings}).`);
    return;
  }
  savingSlots.value = true;
  error.value = null;
  success.value = null;
  try {
    const response = await api.put(`/api/manager/trek/${slotsModal.trekId}/slots`, {
      total_slots: slotsModal.total
    });
    success.value = response.data.message || 'Slots updated!';
    slotsModal.show = false;
    loadDashboard();
  } catch (err) {
    const errorMsg = err.response?.data?.message || 'Failed to update slots.';
    error.value = errorMsg;
  } finally {
    savingSlots.value = false;
  }
};

const formatDate = (dateStr) => {
  if (!dateStr) return '-';
  const date = new Date(dateStr);
  return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
};

const difficultyClass = (level) => {
  const lvl = (level || '').toLowerCase();
  if (lvl === 'easy') return 'text-success';
  if (lvl === 'medium' || lvl === 'moderate') return 'text-warning';
  if (lvl === 'hard' || lvl === 'difficult') return 'text-danger';
  return 'text-secondary';
};

const statusLabel = (status) => {
  const stat = (status || '').toLowerCase();
  if (stat === 'inactive') return 'Upcoming';
  if (stat === 'open') return 'Open';
  if (stat === 'closed') return 'Closed';
  if (stat === 'active') return 'Active (Live)';
  if (stat === 'done') return 'Completed';
  return status;
};

const statusBadge = (status) => {
  const stat = (status || '').toLowerCase();
  if (stat === 'open') return 'bg-success text-white';
  if (stat === 'inactive') return 'bg-secondary text-white';
  if (stat === 'closed') return 'bg-warning text-dark';
  if (stat === 'active') return 'bg-primary text-white';
  if (stat === 'done') return 'bg-info text-white';
  return 'bg-secondary text-white';
};

onMounted(() => {
  loadDashboard();
});
</script>