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
          <!-- Status -->
          <div class="col-md-2">
            <label class="form-label fw-semibold text-secondary mx-2">Status</label>
            <select class="form-select" v-model="filters.status" @change="loadTreks">
              <option value="">All Status</option>
              <option value="active">Open</option>
              <option value="inactive">Closed</option>
              <option value="completed">Completed</option>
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

    <!-- Empty State -->
    <div v-if="treks.length === 0 && !loading" class="text-center py-5 shadow-sm rounded bg-white my-4 border">
      <div class="mb-3 text-muted fs-1">🏔️</div>
      <h4 class="text-secondary fw-semibold">No Treks Found</h4>
      <p class="text-muted">Try adjusting your filters or check back later for new treks.</p>
    </div>

    <!-- Trek Cards Grid -->
    <div class="row g-4" v-if="treks.length > 0 && !loading">
      <div class="col-md-6 col-lg-4" v-for="trek in treks" :key="trek.id">
        <div class="card h-100 shadow-sm border">
          <div class="card-body p-3">
            <div class="d-flex justify-content-between align-items-start mb-2">
              <h5 class="fw-bold text-dark mb-0">{{ trek.trek_name }}</h5>
              <span :class="statusClass(trek.status)" class="badge rounded-pill text-capitalize px-3 py-1">
                {{ trek.status }}
              </span>
            </div>

            <div class="mb-2">
              <span :class="difficultyClass(trek.difficulty_level)" class="fw-bold text-capitalize">
                {{ trek.difficulty_level }}
              </span>
            </div>

            <p class="text-muted small mb-1"><b>Location:</b> {{ trek.location }}</p>
            <p class="text-muted small mb-1"><b>Duration:</b> {{ trek.duration }} Days</p>
            <p class="text-muted small mb-3" v-if="trek.description">
              <b>Description:</b> {{ trek.description.length > 100 ? trek.description.substring(0, 100) + '...' :
                trek.description }}
            </p>

            <div class="d-flex justify-content-between align-items-center mb-2">
              <div class="small">
                <span class="text-muted">Start:</span>
                <span class="fw-semibold">{{ formatDate(trek.start_date) }}</span>
              </div>
              <div class="small">
                <span class="text-muted">End:</span>
                <span class="fw-semibold">{{ formatDate(trek.end_date) }}</span>
              </div>
            </div>

            <div class="d-flex justify-content-between align-items-center mb-3">
              <div>
                <span class="fw-semibold text-primary">{{ trek.available_slots }}</span>
                <span class="text-muted small"> / {{ trek.total_slots }} slots</span>
              </div>
            </div>
          </div>

          <div class="card-footer bg-white border-top p-3">
            <router-link :to="'/user/trek/' + trek.id" class="btn btn-primary w-100">
              View Details
            </router-link>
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
const locations = ref([]);
const difficulties = ref([]);
const durations = ref([]);
const loading = ref(true);
const error = ref(null);

const filters = reactive({
  search: '',
  location: '',
  difficulty: '',
  status: '',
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
    if (filters.status) params.status = filters.status;
    if (filters.duration) params.duration = filters.duration;

    const response = await api.get('/api/user', { params });
    treks.value = response.data.treks || [];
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
  filters.status = '';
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

const statusClass = (status) => {
  const stat = (status || '').toLowerCase();
  if (stat === 'active') return 'bg-success text-white';
  if (stat === 'inactive') return 'bg-secondary text-white';
  if (stat === 'completed') return 'bg-info text-white';
  return 'bg-warning text-dark';
};

onMounted(() => {
  loadTreks();
});
</script>