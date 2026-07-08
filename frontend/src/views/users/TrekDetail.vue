<template>
  <Navbar />
  <div class="container mt-4">
    <!-- Back Button -->
    <button class="btn btn-outline-secondary mb-4" @click="$router.push('/user_dashboard')">
      ← Back to Treks
    </button>

    <!-- Loading State -->
    <div v-if="loading" class="text-center py-5">
      <div class="spinner-border text-primary" role="status">
        <span class="visually-hidden">Loading...</span>
      </div>
    </div>

    <!-- Error -->
    <div v-if="error" class="alert alert-danger shadow-sm" role="alert">
      {{ error }}
    </div>

    <!-- Success -->
    <div v-if="success" class="alert alert-success shadow-sm" role="alert">
      {{ success }}
    </div>

    <!-- Trek Detail Card -->
    <div v-if="trek && !loading" class="card shadow-sm border mb-5">
      <div class="card-body p-4">
        <!-- Title & Status -->
        <div class="d-flex justify-content-between align-items-start mb-3">
          <div>
            <h2 class="fw-bold text-dark mb-1">{{ trek.trek_name }}</h2>
            <span :class="difficultyClass(trek.difficulty_level)" class="fw-bold text-capitalize">
              {{ trek.difficulty_level }}
            </span>
          </div>
          <span :class="statusClass(trek.status)" class="badge rounded-pill text-capitalize px-3 py-2 fs-6">
            {{ statusLabel(trek.status) }}
          </span>
        </div>

        <!-- Info Row -->
        <div class="row g-3 mb-4">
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
              <div class="text-muted small mb-1">Start Date</div>
              <div class="fw-bold">{{ formatDate(trek.start_date) }}</div>
            </div>
          </div>
          <div class="col-md-3 col-6">
            <div class="text-center p-3 bg-light rounded">
              <div class="text-muted small mb-1">End Date</div>
              <div class="fw-bold">{{ formatDate(trek.end_date) }}</div>
            </div>
          </div>
        </div>

        <!-- Slots -->
        <div class="mb-4">
          <h5 class="fw-bold text-dark mb-2">Available Slots</h5>
          <span class="fw-bold text-primary fs-5">{{ trek.available_slots }}</span>
          <span class="text-muted"> / {{ trek.total_slots }}</span>
        </div>

        <!-- Description -->
        <div class="mb-4">
          <h5 class="fw-bold text-dark mb-2">Description</h5>
          <p class="text-muted">{{ trek.description }}</p>
        </div>

        <!-- Trek Manager -->
        <div class="mb-4">
          <h5 class="fw-bold text-dark mb-2">Trek Manager</h5>
          <span class="badge bg-light text-dark border px-3 py-2">
            {{ trek.trek_manager_name }}
          </span>
        </div>

        <!-- Book Button -->
        <div class="mt-4 pt-3 border-top">
          <div v-if="trek.already_booked" class="alert alert-info d-flex align-items-center mb-0">
            <span class="me-2">✅</span>
            <span>You have already booked this trek.</span>
          </div>

          <div v-else-if="trek.status?.toLowerCase() !== 'open'" class="alert alert-warning d-flex align-items-center mb-0">
            <span class="me-2 fw-bold text-warning">!</span>
            <span>This trek is not currently open for booking.</span>
          </div>

          <div v-else-if="trek.available_slots <= 0" class="alert alert-danger d-flex align-items-center mb-0">
            <span class="me-2">🚫</span>
            <span>No available slots for this trek.</span>
          </div>

          <button
            v-else
            class="btn btn-primary btn-lg px-5"
            @click="bookTrek"
            :disabled="bookingInProgress"
          >
            <span v-if="bookingInProgress" class="spinner-border spinner-border-sm me-2" role="status"></span>
            Book This Trek
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useRouter, useRoute } from 'vue-router';
import api from '../../services/api';
import Navbar from '../../components/Navbar.vue';
import { useUserStore } from '../../stores/user';

const router = useRouter();
const route = useRoute();
const userStore = useUserStore();

const trek = ref(null);
const loading = ref(true);
const error = ref(null);
const success = ref(null);
const bookingInProgress = ref(false);

const loadTrek = async () => {
  loading.value = true;
  error.value = null;
  try {
    const response = await api.get(`/api/user/trek/${route.params.id}`);
    trek.value = response.data.trek;
  } catch (err) {
    const errorMsg = err.response?.data?.message || 'Failed to load trek details.';
    error.value = errorMsg;
    if (err.response?.status === 401 || err.response?.status === 403) {
      userStore.clearUser();
      router.push('/');
    }
  } finally {
    loading.value = false;
  }
};

const bookTrek = async () => {
  if (bookingInProgress.value) return;
  bookingInProgress.value = true;
  error.value = null;
  success.value = null;
  try {
    const response = await api.post(`/api/user/book/${route.params.id}`);
    success.value = response.data.message || 'Trek booked successfully!';
    trek.value.already_booked = true;
    trek.value.available_slots -= 1;
  } catch (err) {
    const errorMsg = err.response?.data?.message || 'Failed to book trek.';
    error.value = errorMsg;
  } finally {
    bookingInProgress.value = false;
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

const statusClass = (status) => {
  const stat = (status || '').toLowerCase();
  if (stat === 'open') return 'bg-success text-white';
  if (stat === 'inactive') return 'bg-secondary text-white';
  if (stat === 'closed') return 'bg-warning text-dark';
  if (stat === 'active') return 'bg-primary text-white';
  if (stat === 'done') return 'bg-info text-white';
  return 'bg-secondary text-white';
};

onMounted(() => {
  loadTrek();
});
</script>
