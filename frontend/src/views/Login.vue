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

          <form @submit.prevent="login">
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

            <button
              type="submit"
              class="btn btn-primary btn-block py-2 font-weight-bold mt-4"
              :disabled="!isFormValid"
            >
              Login
            </button>
          </form>

          <div class="text-center mt-4">
            <p class="text-muted small mb-0">
              Don't have an account?
              <router-link to="/register" class="text-primary font-weight-bold">
                Register here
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
import { useUserStore } from "../stores/user";

const router = useRouter();
const userStore = useUserStore();

const email = ref("");
const password = ref("");
const showPassword = ref(false);

const isFormValid = computed(() => {
  return email.value && password.value;
});


const login = () => {
  api.post("/api/login",{
    email: email.value,
    password: password.value
  })
  .then(response=>{
    console.log("token",response.data.token);
    console.log("user_id",response.data.user_id);
    console.log("role",response.data.role);
    console.log("name",response.data.name);
    
    localStorage.setItem("user_id", response.data.user_id);
    userStore.setUser(response.data.name, response.data.role, response.data.token);
    
    alert("Login successful");
    
    const role = (response.data.role || "").toLowerCase();
    if (role === "admin") {
      router.push("/admin_dashboard")
    }
    else if (role === "manager" || role === "staff") {
      router.push("/manager_dashboard")
    }
    else {
      router.push("/user_dashboard")
    }
  })
  .catch( error =>{
    const errorMsg = error.response?.data?.message || error.response?.data?.error || "An error Occured"
    alert(errorMsg)
  })

}
</script>