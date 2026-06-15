<template>
  <div class="admin-dashboard">
    <!-- Sidebar -->
    <aside class="sidebar">
      <h2 class="sidebar-title">Admin Panel</h2>
      <nav>
        <ul class="nav-list">
          <li><router-link to="/admin/dashboard/users" exact>Users</router-link></li>
          <li><router-link to="/admin/dashboard/quizzes">Quizzes</router-link></li>
          <li><a href="#" @click.prevent="logout">Logout</a></li>
        </ul>
      </nav>
    </aside>

    <!-- Main Content -->
    <main class="main-content">
      <div v-if="$route.path === '/admin/dashboard'">
        <h2 class="dashboard-title">Admin Dashboard</h2>

        <section class="quizzes-section">
          <h3 class="section-title">Existing Quizzes</h3>

          <table v-if="quizzes.length" class="quiz-table">
            <thead>
              <tr>
                <th>Quiz Name</th>
                <th>Subject</th>
                <th>Chapter</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="quiz in quizzes" :key="quiz.id">
                <td>{{ quiz.name }}</td>
                <td>{{ quiz.subject_name }}</td>
                <td>{{ quiz.chapter_name }}</td>
                <td>
                  <div class="button-group">
                    <button @click="editQuiz(quiz.id)" class="edit-btn">Edit</button>
                    <button @click="deleteQuiz(quiz.id)" class="delete-btn">Delete</button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>

          <p v-else class="no-quizzes">No quizzes found.</p>
        </section>
      </div>

      <!-- Nested Routes -->
      <router-view />
    </main>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  data() {
    return {
      quizzes: []
    };
  },
  methods: {
    logout() {
      localStorage.removeItem('token');
      localStorage.removeItem('is_admin');
      this.$router.push('/login');
    },
    async fetchQuizzes() {
      const token = localStorage.getItem('token');
      if (!token) {
        alert("Unauthorized: No token found");
        return;
      }

      try {
        const res = await axios.get('http://localhost:5000/admin/quizzes', {
          headers: {
            Authorization: `Bearer ${token}`
          }
        });
        this.quizzes = res.data.quizzes || res.data;
      } catch (err) {
        console.error("Error fetching quizzes:", err?.response?.data || err.message);
        alert('Failed to load quizzes');
        this.quizzes = [];
      }
    },
    editQuiz(id) {
      this.$router.push(`/admin/dashboard/editquiz/${id}`);
    },
    async deleteQuiz(id) {
      const token = localStorage.getItem('token');
      if (!token) {
        alert("Unauthorized: No token found");
        return;
      }

      const confirmDelete = window.confirm("Are you sure you want to delete this quiz?");
      if (confirmDelete) {
        try {
          await axios.delete(`http://localhost:5000/admin/quizzes/${id}`, {
            headers: {
              Authorization: `Bearer ${token}`
            }
          });
          this.fetchQuizzes();
          alert('Quiz deleted successfully!');
        } catch (err) {
          console.error("Error deleting quiz:", err?.response?.data || err.message);
          alert('Failed to delete quiz');
        }
      }
    }
  },
  watch: {
    '$route.path'(newPath) {
      if (this.$route.path.startsWith('/admin/dashboard')) {
        this.fetchQuizzes();
      }
    }
  },
  mounted() {
    if (this.$route.path.startsWith('/admin/dashboard')) {
      this.fetchQuizzes();
    }
  }
}
</script>

<style scoped>
.admin-dashboard {
  display: flex;
  min-height: 100vh;
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
  background-color: #ffffff;
  color: #2c3e50;
}

.sidebar {
  width: 240px;
  background-color: #1e1e2f;
  color: #ecf0f1;
  padding: 1.5rem 1rem;
  font-weight: 600;
}

.sidebar-title {
  font-size: 1.6rem;
  margin-bottom: 2rem;
  text-align: center;
  color: #ffffff;
}

.nav-list {
  list-style: none;
  padding: 0;
}

.nav-list li {
  margin: 1rem 0;
}

.nav-list a {
  color: #ecf0f1;
  text-decoration: none;
  font-weight: 500;
  display: block;
  padding: 0.5rem;
  border-radius: 4px;
  transition: background 0.3s, color 0.3s;
}

.nav-list a.router-link-exact-active,
.nav-list a:hover {
  background-color: #33334d;
  color: #f1c40f;
}

.main-content {
  flex-grow: 1;
  padding: 2rem;
  background-color: #ffffff;
  overflow-y: auto;
}

.dashboard-title {
  font-size: 2rem;
  margin-bottom: 1.5rem;
  font-weight: 800;
  color: #000000;
}

.quizzes-section {
  background:  #92a4f5;; /* 💡 Light box background */
  padding: 1.5rem;
  border-radius: 12px;
  box-shadow: 0 0 12px rgba(0, 0, 0, 0.05);
}

.section-title {
  margin-bottom: 1.5rem;
  font-size: 1.3rem;
  font-weight: 700;
  color: #222;
}

.quiz-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.95rem;
  color: #333;
}

.quiz-table th,
.quiz-table td {
  border: 2px solid #f1eeee;
  padding: 0.75rem;
  text-align: left;
}
.quiz-table td {
  font-weight: 600;
  color: #1b252e; /* dark text for contrast */
}

.quiz-table th {
  background-color: #29243a;
  color: white;
  font-weight: 600;
}

.button-group {
  display: flex;
  gap: 0.75rem;
}

.edit-btn {
  background-color: #3498db;
  color: white;
  border: none;
  padding: 0.4rem 0.8rem;
  border-radius: 4px;
  cursor: pointer;
  font-weight: 600;
  transition: background-color 0.3s;
}

.edit-btn:hover {
  background-color: #2980b9;
}

.delete-btn {
  background-color: #e74c3c;
  color: white;
  border: none;
  padding: 0.4rem 0.8rem;
  border-radius: 4px;
  cursor: pointer;
  font-weight: 600;
  transition: background-color 0.3s;
}

.delete-btn:hover {
  background-color: #c0392b;
}

.no-quizzes {
  font-style: italic;
  color: #666;
  margin-top: 1rem;
}
</style>
