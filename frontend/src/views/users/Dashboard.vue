<template>
  <Navbar />
  <div class="container mt-4">
    <div class="mb-4">
      <h2 class="fw-bold text-dark">Explore Treks</h2>
      <p class="text-muted">Find and book your next adventure</p>
    </div>

    <!-- Filter Bar -->
    <div class="card shadow-sm border-0 mb-4">
      <div class="card-body p-3">
        <div class="row g-3 align-items-end">
          <!-- Search -->
          <div class="col-md-3">
            <label class="form-label fw-semibold text-secondary small">Search</label>
            <input type="text" class="form-control" v-model="filters.search" placeholder="Search treks..."
              @input="loadTreks" />
          </div>
          <!-- Location -->
          <div class="col-md-2">
            <label class="form-label fw-semibold text-secondary">Location</label>
            <select class="form-select" v-model="filters.location" @change="loadTreks">
              <option value="">All Locations</option>
              <option v-for="loc in locations" :key="loc" :value="loc">{{ loc }}</option>
            </select>
          </div>
          <!-- Difficulty -->
          <div class="col-md-2">
            <label class="form-label fw-semibold text-secondary mx-2">Difficulty</label>
            <select class="form-select" v-model="filters.difficulty" @change="loadTreks">
              <option value="">All Levels</option>
              <option v-for="d in difficulties" :key="d" :value="d">{{ d }}</option>
            </select>
          </div>
          <!-- Duration -->
          <div class="col-md-2">
            <label class="form-label fw-semibold text-secondary mx-2">Duration</label>
            <select class="form-select" v-model="filters.duration" @change="loadTreks">
              <option value="">All Durations</option>
              <option v-for="d in durations" :key="d" :value="d">{{ d }} Days</option>
            </select>
          </div>
          <!-- Clear -->
          <div class="col-md-2 my-3">
            <button class="btn btn-outline-secondary w-100" @click="clearFilters">
              Clear Filters
            </button>
          </div>
        </div>
      </div>
    </div>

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

    <!-- No treks at all -->
    <div v-if="!loading && openTreks.length === 0 && upcomingTreks.length === 0 && closedTreks.length === 0"
      class="text-center py-5 shadow-sm rounded bg-white my-4 border">
      <div class="mb-3 text-muted fs-1">🏔️</div>
      <h4 class="text-secondary fw-semibold">No Treks Found</h4>
      <p class="text-muted">Try adjusting your filters or check back later for new treks.</p>
    </div>

    <template v-if="!loading">
      <!-- Section 1: Open for Booking -->
      <div v-if="openTreks.length > 0" class="mb-5">
        <h4 class="fw-bold text-dark mb-3">
          <span class="badge bg-success me-2">Open</span> Open for Booking
        </h4>
        <div class="row g-4">
          <div class="col-md-6 col-lg-4" v-for="trek in openTreks" :key="trek.id">
            <div class="card h-100 shadow-sm border">
              <div class="card-body p-3">
                <div class="d-flex justify-content-between align-items-start mb-2">
                  <h5 class="fw-bold text-dark mb-0">{{ trek.trek_name }}</h5>
                  <span :class="statusClass(trek.status)" class="badge rounded-pill text-capitalize px-3 py-1">
                    {{ statusLabel(trek.status) }}
                  </span>
                </div>
                <div class="mb-2">
                  <span :class="difficultyClass(trek.difficulty_level)" class="fw-bold text-capitalize">{{ trek.difficulty_level }}</span>
                </div>
                <p class="text-muted small mb-1"><b>Location:</b> {{ trek.location }}</p>
                <p class="text-muted small mb-1"><b>Duration:</b> {{ trek.duration }} Days</p>
                <p class="text-muted small mb-3" v-if="trek.description">
                  <b>Description:</b> {{ trek.description.length > 100 ? trek.description.substring(0, 100) + '...' : trek.description }}
                </p>
                <div class="d-flex justify-content-between align-items-center mb-2">
                  <div class="small"><span class="text-muted">Start: </span><span class="fw-semibold">{{ formatDate(trek.start_date) }}</span></div>
                  <div class="small"><span class="text-muted">End: </span><span class="fw-semibold">{{ formatDate(trek.end_date) }}</span></div>
                </div>
                <div class="d-flex justify-content-between align-items-center mb-3">
                  <div>
                    <span class="fw-semibold text-primary">{{ trek.available_slots }}</span>
                    <span class="text-muted small"> / {{ trek.total_slots }} slots</span>
                  </div>
                </div>
              </div>
              <div class="card-footer bg-white border-top p-3">
                <router-link :to="'/user/trek/' + trek.id" class="btn btn-primary w-100">View Details</router-link>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Section 2: Upcoming -->
      <div v-if="upcomingTreks.length > 0" class="mb-5">
        <h4 class="fw-bold text-dark mb-3">
          <span class="badge bg-secondary me-2">Upcoming</span> Upcoming Treks
        </h4>
        <div class="row g-4">
          <div class="col-md-6 col-lg-4" v-for="trek in upcomingTreks" :key="trek.id">
            <div class="card h-100 shadow-sm border">
              <div class="card-body p-3">
                <div class="d-flex justify-content-between align-items-start mb-2">
                  <h5 class="fw-bold text-dark mb-0">{{ trek.trek_name }}</h5>
                  <span :class="statusClass(trek.status)" class="badge rounded-pill text-capitalize px-3 py-1">
                    {{ statusLabel(trek.status) }}
                  </span>
                </div>
                <div class="mb-2">
                  <span :class="difficultyClass(trek.difficulty_level)" class="fw-bold text-capitalize">{{ trek.difficulty_level }}</span>
                </div>
                <p class="text-muted small mb-1"><b>Location:</b> {{ trek.location }}</p>
                <p class="text-muted small mb-1"><b>Duration:</b> {{ trek.duration }} Days</p>
                <p class="text-muted small mb-3" v-if="trek.description">
                  <b>Description:</b> {{ trek.description.length > 100 ? trek.description.substring(0, 100) + '...' : trek.description }}
                </p>
                <div class="d-flex justify-content-between align-items-center mb-2">
                  <div class="small"><span class="text-muted">Start: </span><span class="fw-semibold">{{ formatDate(trek.start_date) }}</span></div>
                  <div class="small"><span class="text-muted">End: </span><span class="fw-semibold">{{ formatDate(trek.end_date) }}</span></div>
                </div>
                <div class="d-flex justify-content-between align-items-center mb-3">
                  <div>
                    <span class="fw-semibold text-primary">{{ trek.available_slots }}</span>
                    <span class="text-muted small"> / {{ trek.total_slots }} slots</span>
                  </div>
                </div>
              </div>
              <div class="card-footer bg-white border-top p-3">
                <router-link :to="'/user/trek/' + trek.id" class="btn btn-primary w-100">View Details</router-link>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Section 3: Closed -->
      <div v-if="closedTreks.length > 0" class="mb-5">
        <h4 class="fw-bold text-dark mb-3">
          <span class="badge bg-warning text-dark me-2">Closed</span> No Longer Accepting Bookings
        </h4>
        <div class="row g-4">
          <div class="col-md-6 col-lg-4" v-for="trek in closedTreks" :key="trek.id">
            <div class="card h-100 shadow-sm border">
              <div class="card-body p-3">
                <div class="d-flex justify-content-between align-items-start mb-2">
                  <h5 class="fw-bold text-dark mb-0">{{ trek.trek_name }}</h5>
                  <span :class="statusClass(trek.status)" class="badge rounded-pill text-capitalize px-3 py-1">
                    {{ statusLabel(trek.status) }}
                  </span>
                </div>
                <div class="mb-2">
                  <span :class="difficultyClass(trek.difficulty_level)" class="fw-bold text-capitalize">{{ trek.difficulty_level }}</span>
                </div>
                <p class="text-muted small mb-1"><b>Location:</b> {{ trek.location }}</p>
                <p class="text-muted small mb-1"><b>Duration:</b> {{ trek.duration }} Days</p>
                <p class="text-muted small mb-3" v-if="trek.description">
                  <b>Description:</b> {{ trek.description.length > 100 ? trek.description.substring(0, 100) + '...' : trek.description }}
                </p>
                <div class="d-flex justify-content-between align-items-center mb-2">
                  <div class="small"><span class="text-muted">Start: </span><span class="fw-semibold">{{ formatDate(trek.start_date) }}</span></div>
                  <div class="small"><span class="text-muted">End: </span><span class="fw-semibold">{{ formatDate(trek.end_date) }}</span></div>
                </div>
                <div class="d-flex justify-content-between align-items-center mb-3">
                  <div>
                    <span class="fw-semibold text-primary">{{ trek.available_slots }}</span>
                    <span class="text-muted small"> / {{ trek.total_slots }} slots</span>
                  </div>
                </div>
              </div>
              <div class="card-footer bg-white border-top p-3">
                <router-link :to="'/user/trek/' + trek.id" class="btn btn-primary w-100">View Details</router-link>
              </div>
            </div>
          </div>
        </div>
      </div>
    </template>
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

const openTreks = ref([]);
const upcomingTreks = ref([]);
const closedTreks = ref([]);
const locations = ref([]);
const difficulties = ref([]);
const durations = ref([]);
const loading = ref(true);
const error = ref(null);

const filters = reactive({
  search: '',
  location: '',
  difficulty: '',
  duration: ''
});

const loadTreks = async () => {
  loading.value = true;
  error.value = null;
  try {
    const params = {};
    if (filters.search) params.search = filters.search;
    if (filters.location) params.location = filters.location;
    if (filters.difficulty) params.difficulty = filters.difficulty;
    if (filters.duration) params.duration = filters.duration;

    const response = await api.get('/api/user', { params });
    openTreks.value = response.data.open_treks || [];
    upcomingTreks.value = response.data.upcoming_treks || [];
    closedTreks.value = response.data.closed_treks || [];
    locations.value = response.data.locations || [];
    difficulties.value = response.data.difficulties || [];
    durations.value = response.data.durations || [];
  } catch (err) {
    const errorMsg = err.response?.data?.message || 'Failed to load treks.';
    error.value = errorMsg;
    if (err.response?.status === 401 || err.response?.status === 403) {
      userStore.clearUser();
      router.push('/');
    }
  } finally {
    loading.value = false;
  }
};

const clearFilters = () => {
  filters.search = '';
  filters.location = '';
  filters.difficulty = '';
  filters.duration = '';
  loadTreks();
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
  loadTreks();
});
</script>