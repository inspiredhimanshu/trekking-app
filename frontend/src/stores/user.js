import { defineStore } from "pinia";
import { ref } from "vue";

export const useUserStore = defineStore("user", () => {
  const user = ref(localStorage.getItem("user_name") || "");
  const role = ref(localStorage.getItem("role") || "");
  const token = ref(localStorage.getItem("token") || "");

  function setUser(name, userRole, userToken) {
    user.value = name;
    role.value = userRole;
    token.value = userToken;
    localStorage.setItem("user_name", name);
    localStorage.setItem("role", userRole);
    localStorage.setItem("token", userToken);
  }

  function clearUser() {
    user.value = "";
    role.value = "";
    token.value = "";
    localStorage.removeItem("user_name");
    localStorage.removeItem("role");
    localStorage.removeItem("token");
    localStorage.removeItem("user_id");
  }

  return {
    user,
    role,
    token,
    setUser,
    clearUser,
  };
});
