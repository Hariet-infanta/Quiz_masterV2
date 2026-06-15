<template>
  <div class="manage-users bg-white min-h-screen p-10 text-gray-900">
    <!-- Top Header -->
    <div class="flex justify-end mb-4">
    <button @click="$router.push('/admin/dashboard')" class="back-button">
      ← Back to Dashboard
  </button>
  </div>

<!-- Heading Below -->
<h2 class="text-3xl font-extrabold text-black mb-8">👥 User Management</h2>

    <!-- Search Bar -->
    <div class="mb-6">
      <input
        v-model="searchQuery"
        type="text"
        placeholder="🔍 Search users by name or email"
        class="search-input"
      />
    </div>

    <!-- User Table -->
    <div class="overflow-x-auto rounded-lg shadow-md border border-gray-300">
      <table class="min-w-full bg-white text-left">
        <thead>
          <tr class="bg-gray-800 text-white text-sm">
            <th class="p-4 font-semibold">Name</th>
            <th class="p-4 font-semibold">Email</th>
            <th class="p-4 font-semibold text-center">Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="user in filteredUsers"
            :key="user.id"
            class="hover:bg-gray-100 border-b border-gray-200"
          >
            <td class="p-4 text-gray-900 font-medium">{{ user.full_name }}</td>
            <td class="p-4 text-gray-700">{{ user.email }}</td>
            <td class="p-4 text-center">
              <button @click="deleteUser(user.id)" class="delete-button">
                Delete
              </button>
            </td>
          </tr>
          <tr v-if="filteredUsers.length === 0">
            <td colspan="3" class="text-center text-gray-500 italic py-6">
              No users found.
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script>
import axios from "axios";

export default {
  name: "ManageUsers",
  data() {
    return {
      users: [],
      searchQuery: "",
    };
  },
  computed: {
    filteredUsers() {
      const q = this.searchQuery.toLowerCase();
      return this.users.filter(
        (user) =>
          user.full_name.toLowerCase().includes(q) ||
          user.email.toLowerCase().includes(q)
      );
    },
  },
  methods: {
    async fetchUsers() {
      const token = localStorage.getItem("token");
      try {
        const res = await axios.get("http://localhost:5000/admin/users", {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        });
        this.users = res.data;
      } catch (err) {
        console.error("❌ Failed to fetch users:", err.response?.data || err);
        alert("Could not load users.");
      }
    },
    async deleteUser(userId) {
      if (!confirm("Are you sure you want to delete this user?")) return;
      try {
        await axios.delete(`http://localhost:5000/admin/users/${userId}`, {
          headers: {
            Authorization: `Bearer ${localStorage.getItem("token")}`,
          },
        });
        this.fetchUsers();
      } catch (err) {
        const msg =
          err.response?.data?.error ||
          err.response?.data?.message ||
          err.message;
        alert("Delete failed: " + msg);
      }
    },
  },
  mounted() {
    this.fetchUsers();
  },
};
</script>
<style scoped>
.back-button {
  background-color: #6b46c1;
  color: white;
  padding: 0.6rem 1.2rem;
  font-weight: 600;
  border-radius: 0.75rem;
  border: none;
  cursor: pointer;
  transition: background-color 0.3s;
  margin-left: auto;
}

.back-button:hover {
  background-color: #553c9a;
}

table {
  width: 100%;
  border-collapse: collapse;
  border: 2px solid #1e1e2f; /* Dark visible outer border */
  background-color: white;
  font-size: 0.95rem;
  box-shadow: 0 0 6px rgba(0, 0, 0, 0.1); /* Optional for depth */
}

thead th {
  background-color: #1e1e2f;
  color: #ffffff;
  padding: 1rem;
  border: 2px solid #1e1e2f; /* Bold header borders */
  font-weight: bold;
  text-transform: uppercase;
}

tbody td {
  padding: 1rem;
  border: 2px solid #d1d5db; /* Light gray cell borders */
  color: #1e1e2f;
  font-weight: 500;
}

tbody tr:nth-child(even) {
  background-color: #f9f9f9;
}

tbody tr:hover {
  background-color: #f3f4f6;
}


.delete-button {
  background-color: #dc2626;
  color: white;
  padding: 0.4rem 1rem;
  border: none;
  border-radius: 6px;
  font-weight: 600;
  cursor: pointer;
  transition: background-color 0.3s;
}

.delete-button:hover {
  background-color: #b91c1c;
}
</style>
