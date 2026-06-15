<template> 
  <div class="bg-gray-900 text-white min-h-screen px-6 py-8">
    <!-- Header with Timer -->
    <div class="max-w-5xl mx-auto mb-10">
      <div class="flex flex-col md:flex-row justify-between items-center">
        <h2 class="text-3xl font-bold mb-4 md:mb-0">📝 Attempting: {{ quiz.title }}</h2>
        <div class="bg-red-600 text-white px-5 py-2 rounded-full shadow-lg font-mono animate-pulse text-lg">
          ⏱️ Time Left: {{ formattedTime }}
        </div>
      </div>
    </div>
    <!-- Quiz Questions -->
    <div v-if="questions.length" class="max-w-4xl mx-auto space-y-10">
      <div v-for="(q, index) in questions" :key="q.id" class="question-block">
        <p class="question-text text-lg font-medium mb-4">
          {{ index + 1 }}. {{ q.text }}
        </p>
        <div class="option-grid">
          <label
            v-for="(option, optIndex) in q.options"
            :key="optIndex"
            class="option-label"
            @click="selectOption(q.id, option)"
            :class="{'selected': userAnswers[String(q.id)] === option}"
          >
            <span class="option-text">{{ option }}</span>
          </label>
        </div>
      </div>
      <!-- Submit Button -->
      <div class="text-center pt-8">
        <button @click="submitQuiz" class="submit-button">
          ✅ Submit Quiz
        </button>
      </div>
    </div>
    <!-- Loading State -->
    <div v-else class="text-center text-gray-400 mt-16 text-lg">
      ⏳ Loading quiz questions...
    </div>
  </div>
</template>
<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import axios from 'axios'
const route = useRoute()
const router = useRouter()
const quiz = ref({})
const questions = ref([])
const userAnswers = ref({})
const timer = ref(0)
const formattedTime = ref('')
const submitting = ref(false)
const quizStartTimestamp = ref(null)
let intervalId = null
const parseDuration = (durationStr) => {
  const match = durationStr.match(/(\d+)/)
  return match ? parseInt(match[1]) * 60 : 0
}
const formatTime = (seconds) => {
  const m = String(Math.floor(seconds / 60)).padStart(2, '0')
  const s = String(seconds % 60).padStart(2, '0')
  return `${m}:${s}`
}
const startTimer = (durationSeconds) => {
  timer.value = durationSeconds
  formattedTime.value = formatTime(timer.value)
  intervalId = setInterval(() => {
    timer.value--
    formattedTime.value = formatTime(timer.value)
    if (timer.value <= 0) {
      clearInterval(intervalId)
      alert('⏳ Time is up! Submitting...')
      submitQuiz()
    }
  }, 1000)
}
const fetchQuizData = async () => {
  const quizId = route.params.id
  if (!quizId) {
    alert('❌ Invalid quiz ID. Redirecting...')
    router.push({ name: 'Dashboard' })
    return
  }
  try {
    const res = await axios.get(`http://localhost:5000/user/quiz/${quizId}`, {
      headers: {
        Authorization: `Bearer ${localStorage.getItem('token')}`,
      },
    })
    quiz.value = {
      title: res.data.title,
      time_duration: res.data.duration,
    }
    questions.value = res.data.questions
    quizStartTimestamp.value = Date.now()
    startTimer(parseDuration(quiz.value.time_duration))
  } catch (err) {
    console.error('❌ Error loading quiz:', err)
    alert('Failed to load quiz.')
    router.push({ name: 'Dashboard' })
  }
}
const selectOption = (questionId, option) => {
  userAnswers.value[String(questionId)] = option
}
const submitQuiz = async () => {
  if (submitting.value) return
  submitting.value = true
  clearInterval(intervalId)
  const quizId = route.params.id
  const timeUsed = Math.floor((Date.now() - quizStartTimestamp.value) / 1000)
  try {
    const payload = {
      answers: userAnswers.value,
      time_taken: timeUsed,
    }
    await axios.post(`http://localhost:5000/user/quiz/${quizId}/submit`, payload, {
      headers: {
        Authorization: `Bearer ${localStorage.getItem('token')}`,
      },
    })
    alert('🎉 Quiz submitted successfully!')
    router.push({ name: 'Dashboard' })
  } catch (err) {
    console.error('❌ Quiz submission failed:', err)
    alert('Failed to submit quiz.')
  } finally {
    submitting.value = false
  }
}
onMounted(fetchQuizData)
onUnmounted(() => clearInterval(intervalId))
</script>
<style scoped>
.bg-gray-900 {
  background-color: #1e1e2f;
}
.text-white {
  color: #eee;
}
.min-h-screen {
  min-height: 100vh;
}
.max-w-5xl,
.max-w-4xl {
  max-width: 1000px;
  margin: auto;
}
h2 {
  color: #4db8ff;
}
.bg-red-600 {
  background-color: #dc2626;
}
.animate-pulse {
  animation: pulse 2s infinite;
}
@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.6;
  }
}
/* Vertically aligned options - ONE BELOW OTHER */
.option-grid {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}
.option-label {
  display: flex;
  align-items: center;
  background-color: #2c2c3c;
  padding: 0.75rem 1rem;
  border-radius: 10px;
  border: 1px solid #444;
  cursor: pointer;
  transition: all 0.3s ease;
  width: 100%;
  justify-content: space-between;
}
.option-label:hover {
  background-color: #3a3a4a;
}
.option-label.selected {
  background-color: #22c55e;
  border-color: #16a34a;
}
.option-text {
  font-size: 1rem;
  color: #eee;
  word-break: normal;
  text-align: left;
  flex: 1;
}
.option-label.selected .option-text {
  color: white;
}
/* Submit Button */
.submit-button {
  margin-top: 3rem;
  background-color: #22c55e;
  color: white;
  padding: 0.9rem 2rem;
  border-radius: 9999px;
  font-size: 1.1rem;
  font-weight: 600;
  box-shadow: 0 0 10px rgba(0, 0, 0, 0.4);
  transition: transform 0.2s ease, background-color 0.3s ease;
}
.submit-button:hover {
  background-color: #16a34a;
  transform: scale(1.05);
}
/* Loading State */
.text-gray-400 {
  color: #aaa;
}
.text-lg {
  font-size: 1.125rem;
}
</style>