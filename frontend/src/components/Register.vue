<template>
  <div class="auth-container">
    <h2>Create Your <span class="brand">Quiz Master</span> Account</h2>
    <form @submit.prevent="register">
      <input v-model="full_name" type="text" placeholder="Full Name" required />
      <input v-model="email" type="email" placeholder="Email" required />
      <input v-model="password" type="password" placeholder="Password" required />
      <input v-model="qualification" type="text" placeholder="Qualification (optional)" />
      <input v-model="dob" type="date" placeholder="Date of Birth" />
      <button type="submit" :disabled="loading">
        {{ loading ? 'Registering...' : 'Register' }}
      </button>
    </form>
    <p class="switch">
      Already have an account?
      <router-link to="/login">Login here</router-link>
    </p>
  </div>
</template>

<script>
export default {
  data() {
    return {
      full_name: '',
      email: '',
      password: '',
      qualification: '',
      dob: '',
      loading: false
    };
  },
  methods: {
    async register() {
      this.loading = true;
      try {
        const response = await fetch('http://127.0.0.1:5000/auth/register', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json'
          },
          body: JSON.stringify({
            full_name: this.full_name,
            email: this.email,
            password: this.password,
            qualification: this.qualification,
            dob: this.dob || null
          })
        });

        const data = await response.json();
        if (!response.ok) {
          throw new Error(data.message || 'Registration failed');
        }

        alert('✅ Registration successful! Please log in.');
        this.$router.push('/login');
      } catch (err) {
        alert('❌ Registration failed: ' + err.message);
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
  margin-top: 1.5rem;
  font-size: 1rem;
  color: #333; /* ensures visibility on white bg */
}

.switch a {
  color: #007acc;
  font-weight: 600;
  text-decoration: none;
}

.switch a:hover {
  text-decoration: underline;
}

</style>
