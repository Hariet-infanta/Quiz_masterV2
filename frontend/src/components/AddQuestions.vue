<template>
  <div class="add-questions-container">
    <h2 class="title">Add Questions to "<span class="quiz-name">{{ quiz?.name || 'Loading...' }}</span>"</h2>

    <!-- Add New Question Form -->
    <div class="question-form">
      <label>Question</label>
      <textarea v-model="newQuestion" placeholder="Enter question text" />

      <div v-for="(option, index) in newOptions" :key="index" class="option-row">
        <input
          type="text"
          v-model="newOptions[index]"
          :placeholder="`Option ${index + 1}`"
        />
        <label>
          <input
            type="radio"
            :value="index"
            v-model="correctOption"
            name="correct-option"
          />
          Correct
        </label>
      </div>

      <button @click="addQuestion" :disabled="isAddingQuestion">
        {{ isAddingQuestion ? 'Adding...' : '➕ Add Question' }}
      </button>
    </div>

    <!-- Existing Questions -->
    <div class="existing-questions" v-if="questions.length">
      <h3>📋 Existing Questions</h3>
      <table>
        <thead>
          <tr>
            <th>Question</th>
            <th>Correct Answer</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="q in questions" :key="q.id">
            <td>{{ q.text }}</td>
            <td>{{ q.options[q.correct_option] }}</td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-else class="no-questions">
      No questions added yet.
    </div>
    <button @click="goToAdminDashboard" class="done-button">
    ✅ Done Adding
    </button>

  </div>
</template>

<script>
export default {
  data() {
    return {
      quizId: null,
      quiz: null,
      questions: [],
      newQuestion: '',
      newOptions: ['', '', '', ''],
      correctOption: null,
      isAddingQuestion: false,
    };
  },
  watch: {
    '$route.params.quizId': {
      immediate: true,
      handler(newId) {
        this.quizId = newId;
        this.fetchQuiz();
        this.fetchQuestions();
      }
    }
  },
  methods: {
async fetchQuiz() {
  try {
    const res = await fetch(`http://localhost:5000/admin/quizzes/${this.quizId}`, {
      headers: { Authorization: `Bearer ${localStorage.getItem("token")}` },
    });

    if (!res.ok) throw new Error("Failed to fetch quiz");

    const data = await res.json();
    this.quiz = data; 
  } catch (error) {
    alert("Error fetching quiz details");
    console.error(error);
  }
},
    async fetchQuestions() {
      try {
        const res = await fetch(`http://localhost:5000/admin/quizzes/${this.quizId}/questions`, {
          headers: { Authorization: `Bearer ${localStorage.getItem("token")}` },
        });
        const data = await res.json();
        this.questions = data || [];

      } catch (error) {
        alert("Error fetching questions");
        console.error(error);
      }
    },
    async addQuestion() {
      if (
        !this.newQuestion.trim() ||
        this.newOptions.some(opt => !opt.trim()) ||
        this.correctOption === null
      ) {
        alert("Please complete all fields and select the correct option.");
        return;
      }

      const payload = {
        text: this.newQuestion.trim(),
        options: this.newOptions.map(opt => opt.trim()),
        correct_option: this.correctOption,
      };

      this.isAddingQuestion = true;
      try {
        const res = await fetch(`http://localhost:5000/admin/quizzes/${this.quizId}/questions`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${localStorage.getItem("token")}`,
          },
          body: JSON.stringify(payload),
        });

        if (res.ok) {
          alert("✅ Question added!");
          this.newQuestion = '';
          this.newOptions = ['', '', '', ''];
          this.correctOption = null;
          this.fetchQuestions();
        } else {
          alert("❌ Failed to add question.");
        }
      } catch (error) {
        alert("Error adding question.");
        console.error(error);
      } finally {
        this.isAddingQuestion = false;
      }
    },
    async deleteQuestion(id) {
      if (!confirm("Delete this question?")) return;
      try {
        const res = await fetch(`http://localhost:5000/admin/questions/${id}`, {
          method: "DELETE",
          headers: { Authorization: `Bearer ${localStorage.getItem("token")}` },
        });
        if (res.ok) {
          this.fetchQuestions();
        } else {
          alert("Failed to delete question.");
        }
      } catch (error) {
        alert("Error deleting question.");
        console.error(error);
      }
    },
    goToAdminDashboard() {
    this.$router.push('/admin/dashboard');
  },
  }
};
</script>

<style scoped>
.add-questions-container {
  max-width: 900px;
  margin: 2rem auto;
  padding: 2rem;
  background: #1e1e2f;
  color: #eee;
  border-radius: 12px;
  box-shadow: 0 0 12px rgba(0, 0, 0, 0.4);
}

.title {
  text-align: center;
  margin-bottom: 2rem;
  font-size: 1.8rem;
}

.quiz-name {
  color: #4db8ff;
}

.question-form {
  margin-bottom: 2rem;
  background: #2c2c3c;
  padding: 1rem;
  border-radius: 8px;
}

textarea {
  width: 100%;
  height: 100px;
  padding: 0.8rem;
  background: #1a1a25;
  color: #eee;
  border: 1px solid #444;
  border-radius: 5px;
  margin-bottom: 1rem;
}

.option-row {
  display: flex;
  align-items: center;
  margin-bottom: 0.75rem;
}

.option-row input[type="text"] {
  flex: 1;
  padding: 0.6rem;
  margin-right: 1rem;
  background: #1a1a25;
  color: #eee;
  border: 1px solid #444;
  border-radius: 5px;
}

button {
  margin-top: 1rem;
  padding: 0.6rem 1.2rem;
  background-color: #4db8ff;
  color: #000;
  font-weight: bold;
  border: none;
  border-radius: 6px;
  cursor: pointer;
}

button:disabled {
  background-color: #7aaedc;
  cursor: not-allowed;
}

button:hover:not(:disabled) {
  background-color: #39a1e6;
}

.delete-btn {
  background: #ff4d4d;
  color: white;
  padding: 0.4rem 0.8rem;
  border: none;
  border-radius: 5px;
}

.delete-btn:hover {
  background: #d93636;
}

table {
  width: 100%;
  margin-top: 1rem;
  border-collapse: collapse;
  background-color: #2c2c3c;
}

th, td {
  padding: 0.8rem;
  border: 1px solid #444;
  color: #eee;
}

th {
  background: #3c3c4c;
}

.no-questions {
  text-align: center;
  margin-top: 2rem;
  font-style: italic;
  color: #aaa;
}
</style>
