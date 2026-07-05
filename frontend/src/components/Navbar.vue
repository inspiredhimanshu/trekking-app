<script setup>
import { ref, computed } from "vue"
import { useRouter } from "vue-router"
import { useUserStore } from "../stores/user"

const router = useRouter()
const userStore = useUserStore()
const role = computed(() => userStore.role)

function goToDashboard() {
    const roleVal = (userStore.role || "").toLowerCase()
    if (roleVal === "admin") {
        router.push("/admin_dashboard")
    }
    else if (roleVal === "manager" || roleVal === "staff") {
        router.push("/manager_dashboard")
    }
    else {
        router.push("/user_dashboard")
    }
}

function logout() {
    userStore.clearUser()
    router.push("/")
}
</script>
<template>

    <nav class="navbar navbar-expand-lg navbar-light shadow-sm">

        <div class="container">

            <span class="navbar-brand" style="cursor: pointer" @click="goToDashboard"><h3>Welcome {{ userStore?.user }}</h3></span>

            <div>

                <router-link v-if="role?.toLowerCase() === 'admin'" to="/admin_dashboard" class="btn btn-outline-info m-2">
                    Dashboard
                </router-link>

                <!-- Admin links -->
                <router-link v-if="role?.toLowerCase() === 'admin'" to="/admin/treks" class="btn btn-outline-info m-2">
                    Treks
                </router-link>

                <router-link v-if="role?.toLowerCase() === 'admin'" to="/admin/bookings" class="btn btn-outline-info m-2">
                    Bookings
                </router-link>

                <router-link v-if="role?.toLowerCase() === 'admin'" to="/admin/staffs" class="btn btn-outline-info m-2">
                    Staff
                </router-link>

                <router-link v-if="role?.toLowerCase() === 'admin'" to="/admin/users" class="btn btn-outline-info m-2">
                    Users
                </router-link>

                <!-- Manager links -->
                <router-link v-if="role?.toLowerCase() === 'manager'" to="/manager_dashboard" class="btn btn-outline-info m-2">
                    Dashboard
                </router-link>

                <!-- User links -->
                <router-link v-if="role?.toLowerCase() === 'user'" to="/user_dashboard" class="btn btn-outline-info m-2">
                    Dashboard
                </router-link>

                <router-link v-if="role?.toLowerCase() === 'user'" to="/user/bookings" class="btn btn-outline-info m-2">
                    My Bookings
                </router-link>

                <router-link v-if="role?.toLowerCase() === 'user'" to="/user/profile" class="btn btn-outline-info m-2">
                    Profile
                </router-link>

                <button class="btn btn-outline-danger m-2" @click="logout">
                    Logout
                </button>

            </div>

        </div>

    </nav>

</template>