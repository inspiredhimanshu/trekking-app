<template>
  <Navbar />
  <div class="container mt-4">
    <div class="row justify-content-center">
      <div class="col-md-8 col-lg-6">
        <div class="card shadow-sm border-0 rounded-3">
          <div class="card-body p-4 p-md-5">
            <h2 class="fw-bold text-dark header-title mb-1">My Profile</h2>
            <p class="text-muted mb-4">Manage your account details</p>

            <!-- Error -->
            <div v-if="error" class="alert alert-danger shadow-sm mb-3" role="alert">
              {{ error }}
            </div>

            <!-- Success -->
            <div v-if="success" class="alert alert-success shadow-sm mb-3" role="alert">
              {{ success }}
            </div>

            <!-- Loading -->
            <div v-if="loading" class="text-center py-4">
              <div class="spinner-border text-primary" role="status">
                <span class="visually-hidden">Loading...</span>
              </div>
            </div>

            <form v-if="!loading" @submit.prevent="updateProfile">
              <div class="mb-3">
                <label for="name" class="form-label fw-semibold text-secondary">Name</label>
                <input
                  type="text"
                  id="name"
                  class="form-control"
                  v-model="profile.name"
                  placeholder="Enter your name"
                  required
                />
              </div>

              <div class="mb-3">
                <label for="email" class="form-label fw-semibold text-secondary">Email</label>
                <input
                  type="email"
                  id="email"
                  class="form-control"
                  v-model="profile.email"
                  placeholder="Enter your email"
                  required
                />
              </div>

              <div class="mb-4">
                <label for="password" class="form-label fw-semibold text-secondary">
                  New Password <span class="text-muted fw-normal">(leave blank to keep current)</span>
                </label>
                <div class="input-group">
                  <input
                    :type="showPassword ? 'text' : 'password'"
                    id="password"
                    class="form-control"
                    v-model="profile.password"
                    placeholder="Enter new password"
                  />
                  <button
                    class="btn btn-outline-secondary"
                    type="button"
                    @click="showPassword = !showPassword"
                  >
                    {{ showPassword ? 'Hide' : 'Show' }}
                  </button>
                </div>
              </div>

              <button
                type="submit"
                class="btn btn-primary w-100 py-2 rounded-pill save-btn"
                :disabled="saving"
              >
                <span v-if="saving" class="spinner-border spinner-border-sm me-2" role="status"></span>
                Save Changes
              </button>
            </form>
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

const profile = reactive({
  name: '',
  email: '',
  password: ''
});

const loading = ref(true);
const saving = ref(false);
const error = ref(null);
const success = ref(null);
const showPassword = ref(false);

const loadProfile = async () => {
  loading.value = true;
  error.value = null;
  try {
    const response = await api.get('/api/user/profile');
    profile.name = response.data.profile.name;
    profile.email = response.data.profile.email;
  } catch (err) {
    const errorMsg = err.response?.data?.message || 'Failed to load profile.';
    error.value = errorMsg;
    if (err.response?.status === 401 || err.response?.status === 403) {
      userStore.clearUser();
      router.push('/');
    }
  } finally {
    loading.value = false;
  }
};

const updateProfile = async () => {
  saving.value = true;
  error.value = null;
  success.value = null;
  try {
    const payload = {
      name: profile.name,
      email: profile.email,
    };
    if (profile.password) {
      payload.password = profile.password;
    }
    const response = await api.put('/api/user/profile', payload);
    success.value = response.data.message || 'Profile updated successfully';
    profile.password = '';

    // Update the store with new name
    userStore.setUser(profile.name, userStore.role, userStore.token);
  } catch (err) {
    const errorMsg = err.response?.data?.message || 'Failed to update profile.';
    error.value = errorMsg;
  } finally {
    saving.value = false;
  }
};

onMounted(() => {
  loadProfile();
});
</script>

<style scoped>
.header-title {
  font-family: 'Outfit', 'Inter', sans-serif;
  letter-spacing: -0.5px;
}

.save-btn {
  transition: all 0.2s ease-in-out;
}

.save-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.08) !important;
}
</style>
