<template>
  <div class="landing-container">
    <h1 class="title">QUIZ MASTER</h1>
    <div class="features">
      <div class="feature-box" v-for="(feature, index) in features" :key="index">
        <h3>{{ feature.title }}</h3>
        <p>{{ feature.description }}</p>
      </div>
    </div>
    <button class="get-started-btn" @click="goToLogin">Get Started</button>
  </div>
</template>

<script>
export default {
  name: 'Landing',
  data() {
    return {
      features: [
        { title: 'Easy Quiz Creation', description: 'Admins can create quizzes effortlessly.' },
        { title: 'Track Progress', description: 'Users can track their quiz scores and improve.' },
        { title: 'Secure Login', description: 'Safe and secure user authentication.' }
      ]
    }
  },
  methods: {
    goToLogin() {
      this.$router.push('/login');
    }
  }
}
</script>

<style scoped>
.landing-container {
  max-width: 700px;
  margin: 5rem auto;
  text-align: center;
  padding: 2rem;
  background-color: #f8f9fa; /* light gray background */
  border-radius: 12px;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
  color: #333;
}

.title {
  font-size: 3.5rem;
  font-weight: 700;
  margin-bottom: 3rem;
  color: #2c3e50; /* dark blue-gray */
}

.features {
  display: flex;
  justify-content: space-between;
  gap: 1.5rem;
  margin-bottom: 3rem;
  flex-wrap: wrap;
}

.feature-box {
  background-color: white;
  border-radius: 10px;
  padding: 1.5rem 1.25rem;
  flex: 1 1 200px;
  box-shadow: 0 2px 8px rgba(44, 62, 80, 0.15);
  transition: transform 0.3s ease;
  cursor: default;
}

.feature-box:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 20px rgba(44, 62, 80, 0.25);
}

.feature-box h3 {
  font-size: 1.25rem;
  margin-bottom: 0.75rem;
  color: #34495e;
}

.feature-box p {
  font-size: 1rem;
  line-height: 1.4;
  color: #555;
}

.get-started-btn {
  background-color: #2980b9; /* nice blue */
  color: white;
  border: none;
  padding: 0.85rem 2.5rem;
  border-radius: 30px;
  cursor: pointer;
  font-size: 1.4rem;
  font-weight: 600;
  transition: background-color 0.3s ease;
}

.get-started-btn:hover {
  background-color: #1c5980;
}
</style>
