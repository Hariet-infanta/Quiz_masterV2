<template>
  <div class="dashboard-container">
    <div class="flex justify-between items-center mb-6">
      <button
        @click="logout"
        class="bg-red-600 hover:bg-red-700 text-white px-5 py-2 rounded font-semibold shadow transition duration-300"
      >
        🔓 Logout
      </button>
    </div>

    <h2 class="dashboard-title">📊 User Dashboard</h2>

    <!-- Past Attempts -->
    <div class="section">
      <h3 class="section-title">Past Quiz Attempts</h3>
      <div v-if="attempts.length" class="table-wrapper">
        <table class="styled-table">
          <thead>
            <tr>
              <th>Quiz</th>
              <th>Date</th>
              <th>Time Taken (secs)</th>
              <th>Score</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="attempt in attempts" :key="attempt.quiz_name + attempt.submitted_at">
              <td>{{ attempt.quiz_name }}</td>
              <td>{{ formatIST(attempt.submitted_at) }}</td>
              <td>{{ attempt.time_taken }}</td>
              <td>{{ attempt.total_score }}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <div v-else class="no-data">No quiz attempts yet.</div>
    </div>

    <!-- Summary Chart -->
    <div class="section">
      <h3 class="section-title">Average Scores Summary</h3>
      <div v-if="chartData.labels.length" class="chart-container">
        <Bar :data="chartData" :options="chartOptions" />
      </div>
      <div v-else class="no-data">No performance data yet.</div>
    </div>

    <!-- Subject & Chapter Selectors -->
    <div class="section selector-grid">
      <div>
        <label class="selector-label">Select Subject:</label>
        <select v-model="selectedSubject" @change="fetchChapters" class="selector-input">
          <option disabled value="">-- Choose Subject --</option>
          <option v-for="subject in subjects" :key="subject.id" :value="subject.id">
            {{ subject.name }}
          </option>
        </select>
      </div>

      <div v-if="chapters.length">
        <label class="selector-label">Select Chapter:</label>
        <select v-model="selectedChapter" @change="fetchQuizzes" class="selector-input">
          <option disabled value="">-- Choose Chapter --</option>
          <option v-for="chapter in chapters" :key="chapter.id" :value="chapter.id">
            {{ chapter.name }}
          </option>
        </select>
      </div>
    </div>

    <!-- Quiz List -->
    <div v-if="quizzes.length" class="section">
      <h3 class="section-title">Available Quizzes</h3>
      <div v-for="quiz in quizzes" :key="quiz.quiz_id" class="quiz-card">
        <div>
          <h4 class="quiz-title">{{ quiz.title || 'Untitled Quiz' }}</h4>
          <p><strong>Date:</strong> {{ formatIST(quiz.date) }}</p>
          <p><strong>Duration:</strong> {{ quiz.duration }}</p>
          <p><strong>Remarks:</strong> {{ quiz.remarks || 'None' }}</p>
        </div>
        <button @click="startQuiz(quiz.quiz_id)" class="start-button">
          Start Quiz
        </button>
      </div>
    </div>

    <div v-else-if="selectedChapter" class="no-data">
      No quizzes available for this chapter.
    </div>

    <div class="section text-right">
      <button @click="triggerExport" class="export-button">
        📤 Export My Quiz Report
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import axios from 'axios'
import { useRouter } from 'vue-router'
import dayjs from 'dayjs'
import utc from 'dayjs/plugin/utc'
import timezone from 'dayjs/plugin/timezone'

import {
  Chart as ChartJS,
  Title,
  Tooltip,
  Legend,
  BarElement,
  CategoryScale,
  LinearScale,
} from 'chart.js'
import { Bar } from 'vue-chartjs'

ChartJS.register(Title, Tooltip, Legend, BarElement, CategoryScale, LinearScale)

dayjs.extend(utc)
dayjs.extend(timezone)

const router = useRouter()
const subjects = ref([])
const chapters = ref([])
const quizzes = ref([])
const attempts = ref([])

const selectedSubject = ref('')
const selectedChapter = ref('')

const chartData = computed(() => {
  const quizStats = {}
  attempts.value.forEach(attempt => {
    const name = attempt.quiz_name || 'Unnamed Quiz'
    if (!quizStats[name]) {
      quizStats[name] = { correct: 0, wrong: 0, count: 0 }
    }
    const correct = attempt.correct ?? 0
    const wrong = attempt.wrong ?? 0
    quizStats[name].correct += correct
    quizStats[name].wrong += wrong
    quizStats[name].count += 1
  })

  const labels = []
  const corrects = []
  const wrongs = []

  for (const [quiz, stats] of Object.entries(quizStats)) {
    labels.push(quiz)
    corrects.push(stats.count ? stats.correct / stats.count : 0)
    wrongs.push(stats.count ? stats.wrong / stats.count : 0)
  }

  return {
    labels,
    datasets: [
      {
        label: 'Correct Answers',
        data: corrects,
        backgroundColor: '#3B82F6'
      },
      {
        label: 'Wrong Answers',
        data: wrongs,
        backgroundColor: '#EF4444'
      }
    ]
  }
})

const logout = () => {
  localStorage.removeItem('token')
  router.push('/login')
}

const chartOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: { labels: { color: '#fff' } },
    title: { display: true, text: 'Average Scores by Quiz', color: '#fff', font: { size: 18 } },
    tooltip: { enabled: true }
  },
  scales: {
    x: { ticks: { color: '#fff' }, grid: { color: '#444' } },
    y: { ticks: { color: '#fff' }, grid: { color: '#444' } }
  }
}

const fetchSubjects = async () => {
  try {
    const res = await axios.get('http://localhost:5000/user/subjects', authHeader())
    subjects.value = res.data
  } catch (err) {
    console.error('Error fetching subjects:', err)
  }
}

const fetchChapters = async () => {
  selectedChapter.value = ''
  quizzes.value = []
  try {
    const res = await axios.get(`http://localhost:5000/user/chapters/subject/${selectedSubject.value}`, authHeader())
    chapters.value = res.data
  } catch (err) {
    console.error('Error fetching chapters:', err)
  }
}

const fetchQuizzes = async () => {
  try {
    const res = await axios.get(`http://localhost:5000/user/quizzes/chapter/${selectedChapter.value}`, authHeader())
    quizzes.value = res.data
  } catch (err) {
    console.error('Error fetching quizzes:', err)
  }
}

const fetchAttempts = async () => {
  try {
    const res = await axios.get('http://localhost:5000/user/quiz_attempts', authHeader())
    attempts.value = res.data
  } catch (err) {
    console.error('Error fetching attempts:', err)
  }
}

const startQuiz = (quizId) => {
  router.push({ name: 'AttemptQuiz', params: { id: quizId } })
}

const formatIST = (utcStr) => {
  return dayjs.utc(utcStr).tz('Asia/Kolkata').format('DD/MM/YYYY hh:mm A')
}

const authHeader = () => ({
  headers: { Authorization: `Bearer ${localStorage.getItem('token')}` }
})

onMounted(() => {
  fetchSubjects()
  fetchAttempts()
})

const triggerExport = async () => {
  try {
    const res = await axios.post('http://localhost:5000/user/export-quiz-csv', null, authHeader())
    alert(res.data.message || "Export started. Check your email!")
  } catch (err) {
    console.error("Error exporting CSV:", err)
    alert("Failed to start export.")
  }
}
</script>
<style scoped>
.dashboard-container {
  max-width: 1100px;
  margin: 2rem auto;
  padding: 2rem;
  background-color: #1e1e2f;
  color: #eee;
  border-radius: 12px;
  box-shadow: 0 0 12px rgba(0, 0, 0, 0.5);
}

.dashboard-title {
  text-align: center;
  font-size: 2rem;
  margin-bottom: 2.5rem;
  color: #4db8ff;
}

.section {
  margin-bottom: 2.5rem;
}

.section-title {
  font-size: 1.5rem;
  margin-bottom: 1.2rem;
  color: #aad9ff;
}

.table-wrapper {
  overflow-x: auto;
  border-radius: 10px;
  box-shadow: 0 0 10px rgba(0, 0, 0, 0.3);
}

.styled-table {
  width: 100%;
  border-collapse: collapse;
  background-color: #2c2c3c;
}

.styled-table th,
.styled-table td {
  padding: 0.9rem 1rem;
  border: 1px solid #444;
  text-align: center;
}

.styled-table th {
  background-color: #3c3c4c;
  font-weight: bold;
  color: #fff;
}

.styled-table td {
  background-color: #1a1a25;
  color: #eee;
}

.no-data {
  color: #aaa;
  font-style: italic;
  padding: 0.5rem 0;
}

.chart-container {
  background-color: #2c2c3c;
  padding: 1.5rem;
  height: 300px;
  border-radius: 10px;
  box-shadow: 0 0 10px rgba(0, 0, 0, 0.3);
}

.selector-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 1.5rem;
}

.selector-label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: 600;
  font-size: 1rem;
}

.selector-input {
  width: 100%;
  padding: 0.75rem;
  background: #3a3a4c;
  border: 1px solid #555;
  color: white;
  border-radius: 6px;
  font-size: 1rem;
}

.quiz-card {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background-color: #2c2c3c;
  padding: 1.5rem;
  border-radius: 10px;
  margin-bottom: 1rem;
  box-shadow: 0 0 6px rgba(0, 0, 0, 0.4);
}

.quiz-title {
  font-size: 1.25rem;
  font-weight: bold;
  margin-bottom: 0.5rem;
  color: #aad9ff;
}

.start-button {
  background-color: #22c55e;
  color: white;
  padding: 0.75rem 1.5rem;
  border: none;
  border-radius: 8px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: background-color 0.3s;
}

.start-button:hover {
  background-color: #16a34a;
}

.export-button {
  background-color: #2563eb;
  color: white;
  padding: 0.6rem 1.2rem;
  border: none;
  border-radius: 8px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: background-color 0.3s;
}

.export-button:hover {
  background-color: #1d4ed8;
}

.text-right {
  text-align: right;
}
</style>