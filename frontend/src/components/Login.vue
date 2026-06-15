<template>
  <div class="auth-container">
    <h2>Welcome Back to <span class="brand">Quiz Master</span></h2>
    <form @submit.prevent="login">
      <input v-model="email" type="email" placeholder="Email" required />
      <input v-model="password" type="password" placeholder="Password" required />
      <button type="submit" :disabled="loading">
        {{ loading ? 'Logging in...' : 'Login' }}
      </button>
    </form>
    <p class="switch">
      Don't have an account?
      <router-link to="/register">Register here</router-link>
    </p>
  </div>
</template>

<script>
export default {
  data() {
    return {
      email: '',
      password: '',
      loading: false
    };
  },
  methods: {
    async login() {
      this.loading = true;
      try {
        const response = await fetch('http://localhost:5000/auth/login', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            email: this.email,
            password: this.password
          })
        });

        const data = await response.json();
        if (!response.ok) {
          throw new Error(data.message || 'Login failed');
        }

        // Save token and role
        localStorage.setItem('token', data.token);
        localStorage.setItem('is_admin', data.is_admin);

        // Redirect based on role
        if (data.is_admin) {
          this.$router.push('/admin/dashboard');
        } else {
          this.$router.push('/dashboard');
        }
      } catch (err) {
        alert('Login failed: ' + err.message);
      } finally {
        this.loading = false;
      }
    }
  }
};
</script>


<style scoped>
.auth-container {
  max-width: 420px;
  margin: 6rem auto;
  padding: 2.5rem;
  background-color: #ffffff;
  border-radius: 16px;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1);
  text-align: center;
}

h2 {
  color: #333;
  margin-bottom: 1.5rem;
}

.brand {
  color: #007acc;
}

form {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

input {
  padding: 0.9rem;
  border-radius: 10px;
  border: 1px solid #ddd;
  font-size: 1rem;
}

button {
  background-color: #007acc;
  color: white;
  border: none;
  padding: 0.85rem;
  border-radius: 10px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: background-color 0.3s ease;
}

button:hover {
  background-color: #005a9e;
}

button:disabled {
  background-color: #a3c1da;
  cursor: not-allowed;
}

.switch {
  margin-top: 1.2rem;
  font-size: 0.95rem;
  color: #333; /* changed from white to dark for visibility */
}

.switch a {
  color: #007acc;
  font-weight: 600;
}
</style>
