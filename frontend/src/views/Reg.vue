<template>
  <div>
    <!-- Full-screen backdrop overlay -->
    <div class="modal-backdrop fade show"></div>

    <!-- Centered Card Overlay -->
    <div class="modal d-block" tabindex="-1" role="dialog">
      <div class="modal-dialog modal-dialog-centered" role="document">
        <div class="modal-content shadow rounded border-0 p-4">
          <div class="text-center mb-4">
            <h1 class="h3 font-weight-bold text-dark mb-1">Trekking App</h1>
            <p class="text-muted small">Explore Nature Together</p>
          </div>

          <form @submit.prevent="register">
            <div class="form-group mb-3">
              <label class="form-label font-weight-bold small text-secondary">Name</label> 
              <input
                type="text"
                class="form-control"
                v-model="name"
                placeholder="Enter your name"
                required
              />
            </div>

            <div class="form-group mb-3">
              <label class="form-label font-weight-bold small text-secondary">Email</label>
              <input
                type="email"
                class="form-control"
                v-model="email"
                placeholder="Enter your email"
                required
              />
            </div>

            <div class="form-group mb-3">
              <label class="form-label font-weight-bold small text-secondary">Password</label>
              <div class="input-group">
                <input
                  :type="showPassword ? 'text' : 'password'"
                  class="form-control"
                  v-model="password"
                  placeholder="Enter your password"
                  required
                />
                <div class="input-group-append">
                  <button
                    class="btn btn-outline-secondary"
                    type="button"
                    @click="showPassword = !showPassword"
                    :title="showPassword ? 'Hide password' : 'Show password'"
                  >
                    <span>{{ showPassword ? 'Hide' : 'Show' }}</span>
                  </button>
                </div>
              </div>
            </div>

            <div class="form-group mb-4">
              <label class="form-label font-weight-bold small text-secondary">Location</label>
              <select class="form-control" v-model="location" required>
                <option value="" disabled selected>Select location</option>
                <option value="Mechuka">Mechuka</option>
                <option value="Meghalaya">Meghalaya</option>
                <option value="Assam">Assam</option>
                <option value="Sikkim">Sikkim</option>
                <option value="Rajgir">Rajgir</option>
              </select>
            </div>

            <button
              type="submit"
              class="btn btn-primary btn-block py-2 font-weight-bold"
              :disabled="!isFormValid"
            >
              Register
            </button>
          </form>

          <div class="text-center mt-4">
            <p class="text-muted small mb-0">
              Already have an account?
              <router-link to="/" class="text-primary font-weight-bold">
                Login here
              </router-link>
            </p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from "vue";
import { useRouter } from "vue-router";
import api from "../services/api";

const router = useRouter();
const name = ref("");
const email = ref("");
const password = ref("");
const location = ref("");
const showPassword = ref(false);

const isFormValid = computed(() => {
  return name.value && email.value && password.value && location.value;
});

const register = () => {
  api.post("/api/register", {
    name: name.value,
    email: email.value,
    password: password.value,
    location: location.value
  })
  .then(() => {
    alert("Registration Successful");
    router.push("/");
  })
  .catch(error => {
    const errorMsg = error.response?.data?.message || error.response?.data?.msg || error.response?.data?.error || "An error occurred";
    alert(errorMsg);
  });
};
</script>

