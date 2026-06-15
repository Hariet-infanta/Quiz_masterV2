<template>
  <div class="p-8 text-white bg-gray-900 min-h-screen">
    <h2 class="text-3xl font-bold mb-8 text-yellow-400">✏️ Edit Quiz</h2>

    <!-- Quiz Info -->
    <div v-if="quiz" class="mb-10 bg-gray-800 p-6 rounded-lg shadow border border-gray-700">
      <p class="mb-2 text-lg"><strong class="text-blue-400">Name:</strong> {{ quiz.name }}</p>
      <p class="mb-2 text-lg"><strong class="text-blue-400">Date:</strong> {{ quiz.date_of_quiz }}</p>
      <p class="text-lg"><strong class="text-blue-400">Duration:</strong> {{ quiz.time_duration }} mins</p>
    </div>

    <!-- Questions -->
    <div v-if="questions.length" class="space-y-10">
      <div
        v-for="(question, index) in questions"
        :key="question.id"
        class="bg-gray-800 p-6 rounded-lg shadow border border-gray-700 hover:ring-2 hover:ring-blue-500"
      >
        <label class="block text-xl font-semibold text-yellow-300 mb-4">Question {{ index + 1 }}</label>
        <input
          v-model="question.text"
          class="w-full p-3 bg-gray-700 rounded text-white placeholder-gray-400 mb-6"
          placeholder="Enter question text"
        />

        <!-- Options -->
        <div class="space-y-3">
          <div
            v-for="(option, optIndex) in question.options"
            :key="optIndex"
            class="flex justify-between items-center bg-gray-700 px-4 py-2 rounded"
          >
            <input
              v-model="question.options[optIndex]"
              class="option-input w-full mr-4"
              placeholder="Enter option"
            />
            <input
              type="radio"
              :name="'correct-' + question.id"
              :value="optIndex"
              v-model="question.correct_option"
              class="w-5 h-5 accent-green-500"
            />
          </div>
        </div>

        <!-- Action Buttons -->
        <div class="flex gap-4 mt-6 justify-end">
          <button class="save-btn" @click="updateQuestion(question)">
            💾 Save Changes
          </button>
          <button class="delete-btn" @click="deleteQuestion(question.id)">
            🗑️ Delete Question
          </button>
        </div>
      </div>
    </div>

    <!-- Add New Question -->
    <div class="bg-gray-800 p-6 rounded-lg shadow border border-gray-700 mt-10">
      <h3 class="text-xl font-semibold text-green-400 mb-4">➕ Add New Question</h3>
      <input
        v-model="newQuestion.text"
        class="w-full p-3 bg-gray-700 rounded text-white placeholder-gray-400 mb-6"
        placeholder="Enter question text"
      />

      <div class="space-y-3">
        <div
          v-for="(option, index) in newQuestion.options"
          :key="index"
          class="flex justify-between items-center bg-gray-700 px-4 py-2 rounded"
        >
          <input
            v-model="newQuestion.options[index]"
            class="option-input w-full mr-4"
            placeholder="Enter option"
          />
          <input
            type="radio"
            :value="index"
            v-model="newQuestion.correct_option"
            class="w-5 h-5 accent-green-500"
          />
        </div>
      </div>

      <button class="save-btn mt-6 float-right" @click="addQuestion">📥 Add Question</button>
    </div>

    <!-- No Questions Fallback -->
    <div v-if="questions.length === 0" class="mt-10 text-center text-gray-400 text-lg italic">
      No questions found for this quiz.
    </div>
  </div>
</template>

<script>
export default {
  props: ['id'],
  data() {
    return {
      newQuestion: {
        text: '',
        options: ['', '', '', ''],
        correct_option: 0,
      },
      quiz: null,
      questions: [],
    };
  },
  methods: {
    async fetchQuiz() {
      try {
        const res = await fetch(`http://localhost:5000/admin/quizzes/${this.id}`, {
          headers: { Authorization: `Bearer ${localStorage.getItem("token")}` },
        });
        const data = await res.json();
        this.quiz = data.quiz;
      } catch (err) {
        console.error("Error fetching quiz", err);
      }
    },

    async fetchQuestions() {
      try {
        const res = await fetch(`http://localhost:5000/admin/quizzes/${this.id}/questions`, {
          headers: { Authorization: `Bearer ${localStorage.getItem("token")}` },
        });
        const data = await res.json();
        this.questions = data.map(q => ({
          id: q.id,
          text: q.text,
          options: [...q.options],
          correct_option: q.correct_option,
        }));
      } catch (err) {
        console.error("Error fetching questions", err);
      }
    },

    async updateQuestion(question) {
      try {
        const res = await fetch(`http://localhost:5000/admin/questions/${question.id}`, {
          method: "PUT",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${localStorage.getItem("token")}`,
          },
          body: JSON.stringify({
            text: question.text,
            options: question.options,
            correct_option: question.correct_option,
          }),
        });

        if (!res.ok) throw new Error("Failed to update");
        alert("Question updated successfully");
      } catch (err) {
        console.error("Error updating question", err);
        alert("Error updating question");
      }
    },

    async deleteQuestion(questionId) {
      if (!confirm("Are you sure you want to delete this question?")) return;

      try {
        const res = await fetch(`http://localhost:5000/admin/questions/${questionId}`, {
          method: "DELETE",
          headers: {
            Authorization: `Bearer ${localStorage.getItem("token")}`,
          },
        });

        if (!res.ok) throw new Error("Delete failed");

        this.questions = this.questions.filter(q => q.id !== questionId);
        alert("Deleted successfully");
      } catch (err) {
        console.error("Error deleting question", err);
      }
    },

    async addQuestion() {
      try {
        const res = await fetch(`http://localhost:5000/admin/quizzes/${this.id}/questions`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${localStorage.getItem('token')}`,
          },
          body: JSON.stringify(this.newQuestion),
        });

        if (!res.ok) throw new Error('Failed to add question');

        const data = await res.json();

        this.questions.push({
          id: data.id,
          text: this.newQuestion.text,
          options: [...this.newQuestion.options],
          correct_option: this.newQuestion.correct_option,
        });

        this.newQuestion = {
          text: '',
          options: ['', '', '', ''],
          correct_option: 0,
        };

      } catch (err) {
        console.error("Error adding question:", err);
      }
    },
  },
  mounted() {
    this.fetchQuiz();
    this.fetchQuestions();
  },
};
</script>

<style scoped>
input[type="radio"] {
  accent-color: #4ade80;
}

input::placeholder {
  color: #cbd5e1;
}

.option-input {
  padding: 0.5rem;
  background-color: #334155;
  border-radius: 6px;
  color: white;
  border: 1px solid #475569;
}

.save-btn {
  background-color: #16a34a;
  color: white;
  padding: 0.5rem 1.25rem;
  border-radius: 8px;
  font-weight: 600;
  transition: background-color 0.2s ease;
}

.save-btn:hover {
  background-color: #15803d;
}

.delete-btn {
  background-color: #dc2626;
  color: white;
  padding: 0.5rem 1.25rem;
  border-radius: 8px;
  font-weight: 600;
  transition: background-color 0.2s ease;
}

.delete-btn:hover {
  background-color: #b91c1c;
}
</style>
