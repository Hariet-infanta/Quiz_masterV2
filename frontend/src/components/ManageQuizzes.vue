<template>
  <div class="bg-white text-black min-h-screen px-6 py-8">
    <!-- Header with back button -->
    <div class="header-row">
      <h2 class="text-3xl font-bold">📚 Manage Quizzes</h2>
      <router-link
        to="/admin/dashboard"
        class="btn-purple"
      >
        🔙 Back to Dashboard
      </router-link>
    </div>

    <!-- Subjects Section -->
   
    <section class="section-panel">
       <section class="mb-16"></section>
      <h3 class="section-heading text-pink-500">Subjects</h3>
      <div class="flex gap-4 mb-4">
        <input v-model="subjectForm.name" class="form-input" placeholder="Add new subject" />
        <button @click="addSubject" class="btn-primary">Add</button>
      </div>
      <ul class="space-y-2 mt-6">
        <li
          v-for="subject in subjects"
          :key="subject.id"
          class="list-item"
        >
          <span class="text-lg font-semibold">{{ subject.name }}</span>
          <div class="flex space-x-3">
            <button @click="startEditSubject(subject)" class="btn-warning">Edit</button>
            <button @click="deleteSubject(subject.id)" class="btn-danger">Delete</button>
          </div>
        </li>
      </ul>
      <div v-if="editingSubjectId" class="mt-4 space-x-3">
        <input v-model="subjectEditForm.name" class="form-input" placeholder="Edit subject name" />
        <button @click="updateSubject(editingSubjectId)" class="btn-success">Update</button>
        <button @click="cancelEditSubject" class="btn-secondary">Cancel</button>
      </div>
    </section>

    <!-- Chapters Section -->
    <section class="section-panel">
      <h3 class="section-heading text-blue-400">Chapters</h3>
      <div class="mb-4">
        <label class="block mb-1 font-semibold">Select Subject</label>
        <select v-model="selectedSubject" class="form-select">
          <option :value="null">-- Select Subject --</option>
          <option v-for="subject in subjects" :key="subject.id" :value="subject">{{ subject.name }}</option>
        </select>
      </div>
      <div class="flex gap-4 mb-4">
        <input v-model="chapterForm.name" class="form-input" placeholder="Add new chapter" />
        <button @click="addChapter" class="btn-primary">Add</button>
      </div>
      <ul class="space-y-2">
        <li
          v-for="chapter in chapters"
          :key="chapter.id"
          class="list-item"
        >
          <span class="text-lg font-semibold">{{ chapter.name }}</span>
          <div class="flex space-x-3">
            <button @click="startEditChapter(chapter)" class="btn-warning">Edit</button>
            <button @click="deleteChapter(chapter.id)" class="btn-danger">Delete</button>
          </div>
        </li>
      </ul>
      <div v-if="editingChapterId" class="mt-4 space-x-3">
        <input v-model="chapterEditForm.name" class="form-input" placeholder="Edit chapter name" />
        <button @click="updateChapter({ id: editingChapterId })" class="btn-success">Update</button>
        <button @click="cancelEditChapter" class="btn-secondary">Cancel</button>
      </div>
    </section>

    <!-- Quizzes Section -->
    <section class="section-panel">
      <h3 class="section-heading text-green-500">Quizzes</h3>
      <div class="mb-4">
        <label class="block mb-1 font-semibold">Subject</label>
        <select v-model="selectedSubjectForQuiz" @change="onQuizSubjectChange" class="form-select">
          <option :value="null">-- Select Subject --</option>
          <option v-for="subject in subjects" :key="subject.id" :value="subject">{{ subject.name }}</option>
        </select>
      </div>
      <div class="mb-4">
        <label class="block mb-1 font-semibold">Chapter</label>
        <select v-model="selectedChapterForQuiz" class="form-select">
          <option :value="null">-- Select Chapter --</option>
          <option v-for="chapter in chaptersForQuiz" :key="chapter.id" :value="chapter">{{ chapter.name }}</option>
        </select>
      </div>
      <div class="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
        <input v-model="quizForm.name" class="form-input" placeholder="Quiz name" />
        <input v-model="quizForm.date_of_quiz" type="date" class="form-input" />
        <input v-model="quizForm.time_duration" class="form-input" placeholder="Time duration (mins)" />
        <input v-model="quizForm.remarks" class="form-input" placeholder="Remarks" />
      </div>
      <div class="flex items-center gap-4 mb-6">
        <button @click="validateAndSubmitQuiz" class="btn-primary">
          {{ editingQuiz ? 'Update Quiz' : 'Add Quiz' }}
        </button>
        <button v-if="editingQuiz" @click="cancelEdit" class="btn-secondary">Cancel</button>
      </div>
      <ul class="space-y-2">
        <li
          v-for="quiz in quizzes"
          :key="quiz.id"
          class="list-item"
        >
          <span class="text-lg font-semibold">{{ quiz.name }} - {{ quiz.date_of_quiz }}</span>
          <div class="flex space-x-3">
            <button @click="startEditQuiz(quiz)" class="btn-warning">Edit</button>
            <button @click="deleteQuiz(quiz.id)" class="btn-danger">Delete</button>
          </div>
        </li>
      </ul>
    </section>
  </div>
</template>


<script>
import axios from "axios";

export default {
  data() {
    return {
      token: localStorage.getItem("token") || "",

      subjects: [],
      chapters: [],
      chaptersForQuiz: [],
      quizzes: [],

      selectedSubject: null,
      selectedChapter: null,
      selectedSubjectForChapter: "",
      selectedSubjectForQuiz: null,
      selectedChapterForQuiz: null,

      subjectForm: { name: "" },
      subjectEditForm: { name: "" },
      editingSubjectId: null,

      chapterForm: { name: "" },
      chapterEditForm: { name: "" },
      editingChapterId: null,

      quizForm: {
        name: "",
        subject_id: "",
        chapter_id: "",
        date_of_quiz: "",
        time_duration: "",
        remarks: "",
      },
      editingQuiz: false,
      editingQuizId: null,
    };
  },

  watch: {
    selectedSubject(newVal) {
      this.selectedSubjectForChapter = newVal;
    },

    selectedSubjectForChapter(newVal) {
      if (newVal?.id) {
        this.fetchChapters(newVal.id);
      } else {
        this.chapters = [];
        this.selectedChapter = null;
      }
    },

    selectedChapter(newVal) {
      if (newVal?.id) {
        this.fetchQuizzes(newVal.id);
      } else {
        this.quizzes = [];
      }
    },

    selectedSubjectForQuiz(newVal) {
      if (newVal?.id) {
        this.fetchChaptersForQuiz(newVal.id);
      } else {
        this.chaptersForQuiz = [];
        this.selectedChapterForQuiz = null;
      }
    },
  },

  mounted() {
    this.fetchSubjects();
  },

  methods: {
    authHeader() {
      return {
        headers: { Authorization: `Bearer ${this.token}` },
      };
    },

    // -------- Subjects --------
    async fetchSubjects() {
      try {
        const res = await axios.get("/admin/subjects", this.authHeader());
        this.subjects = res.data.subjects || [];
      } catch (err) {
        console.error(err);
        alert("Error fetching subjects");
      }
    },

    async addSubject() {
      if (!this.subjectForm.name.trim()) {
        alert("Subject name cannot be empty.");
        return;
      }
      try {
        const res = await axios.post("/admin/subjects", this.subjectForm, this.authHeader());
        this.subjects.push(res.data.subject);
        this.subjectForm.name = "";
      } catch (err) {
        console.error(err);
        if (err.response?.status === 409) {
          alert("This subject already exists.");
        } else {
          alert("Error adding subject.");
        }
      }
    },

    async deleteSubject(subjectId) {
  try {
    const token = localStorage.getItem('token') 
    await axios.delete(`http://localhost:5000/admin/subjects/${subjectId}`, {
      headers: {
        Authorization: `Bearer ${token}`        
      }
    });
    this.fetchSubjects(); // or however you refresh your subject list
  } catch (err) {
    console.error("Failed to delete subject:", err);
    alert("Unauthorized or server error");
  }
},


    startEditSubject(subject) {
      this.editingSubjectId = subject.id;
      this.subjectEditForm.name = subject.name;
    },

    cancelEditSubject() {
      this.editingSubjectId = null;
      this.subjectEditForm.name = "";
    },

    async updateSubject(id) {
      if (!this.subjectEditForm.name.trim()) {
        alert("Subject name cannot be empty.");
        return;
      }
      try {
        await axios.put(`/admin/subjects/${id}`, { name: this.subjectEditForm.name }, this.authHeader());
        const idx = this.subjects.findIndex((s) => s.id === id);
        if (idx !== -1) {
          this.subjects[idx].name = this.subjectEditForm.name;
        }
        this.cancelEditSubject();
      } catch (err) {
        console.error(err);
        alert("Error updating subject");
      }
    },

    // -------- Chapters --------
    async fetchChapters(subject_id) {
      try {
        const res = await axios.get(`/admin/chapters?subject_id=${subject_id}`, this.authHeader());
        this.chapters = res.data.chapters || [];
        this.selectedChapter = null;
      } catch (err) {
        console.error(err);
        alert("Error fetching chapters");
      }
    },

    async addChapter() {
      if (!this.chapterForm.name.trim()) {
        alert("Chapter name cannot be empty.");
        return;
      }
      if (!this.selectedSubjectForChapter?.id) {
        alert("Please select a subject first.");
        return;
      }
      try {
        const data = {
          ...this.chapterForm,
          subject_id: this.selectedSubjectForChapter.id,
        };
        const res = await axios.post("/admin/chapters", data, this.authHeader());
        this.chapters.push(res.data.chapter);
        this.chapterForm.name = "";
      } catch (err) {
        console.error(err);
        alert("Error adding chapter");
      }
    },

    async deleteChapter(id) {
      try {
        await axios.delete(`/admin/chapters/${id}`, this.authHeader());
        this.chapters = this.chapters.filter((c) => c.id !== id);
        if (this.selectedChapter?.id === id) {
          this.selectedChapter = null;
          this.quizzes = [];
        }
      } catch (err) {
        console.error(err);
        alert("Error deleting chapter");
      }
    },

    startEditChapter(chapter) {
      this.editingChapterId = chapter.id;
      this.chapterEditForm.name = chapter.name;
    },

    cancelEditChapter() {
      this.editingChapterId = null;
      this.chapterEditForm.name = "";
    },

    async updateChapter(chapter) {
      if (!this.chapterEditForm.name.trim()) {
        alert("Chapter name cannot be empty.");
        return;
      }
      try {
        await axios.put(`/admin/chapters/${chapter.id}`, { name: this.chapterEditForm.name }, this.authHeader());
        const idx = this.chapters.findIndex((c) => c.id === chapter.id);
        if (idx !== -1) {
          this.chapters[idx].name = this.chapterEditForm.name;
        }
        this.cancelEditChapter();
      } catch (err) {
        console.error(err);
        alert("Error updating chapter");
      }
    },

    // -------- Quizzes --------
    async fetchChaptersForQuiz(subject_id) {
      try {
        const res = await axios.get(`/admin/chapters?subject_id=${subject_id}`, this.authHeader());
        this.chaptersForQuiz = res.data.chapters || [];
        this.selectedChapterForQuiz = null;
      } catch (err) {
        console.error(err);
        alert("Error fetching chapters for quiz");
      }
    },

    async fetchQuizzes(chapter_id = null) {
      const id = chapter_id || this.selectedChapter?.id;
      if (!id) {
        this.quizzes = [];
        return;
      }
      try {
        const res = await axios.get(`/admin/quizzes?chapter_id=${id}`, this.authHeader());
        this.quizzes = res.data.quizzes || [];
      } catch (err) {
        console.error(err);
        alert("Error fetching quizzes");
      }
    },

    onQuizSubjectChange() {
      if (this.selectedSubjectForQuiz?.id) {
        this.fetchChaptersForQuiz(this.selectedSubjectForQuiz.id);
        this.selectedChapterForQuiz = null;
      } else {
        this.chaptersForQuiz = [];
      }
    },

    validateAndSubmitQuiz() {
      if (!this.quizForm.name.trim()) {
        alert("Quiz name cannot be empty.");
        return;
      }
      if (!this.selectedSubjectForQuiz?.id) {
        alert("Please select a subject.");
        return;
      }
      if (!this.selectedChapterForQuiz?.id) {
        alert("Please select a chapter.");
        return;
      }

      this.quizForm.subject_id = this.selectedSubjectForQuiz.id;
      this.quizForm.chapter_id = this.selectedChapterForQuiz.id;

      this.editingQuiz ? this.updateQuiz() : this.addQuiz();
    },

    async addQuiz() {
  try {
    const res = await axios.post("/admin/quizzes", this.quizForm, this.authHeader());
    console.log("Quiz creation response:", res.data);  // Optional for debugging
    this.resetQuizForm();

    const quizId = res.data?.id;
    if (!quizId) {
      alert("Quiz created but no quiz ID received. Please check server response.");
      return;
    }

    this.$router.push(`/admin/dashboard/quizzes/${quizId}/addquestions`);
  } catch (err) {
    console.error(err);
    if (err.response?.status === 409) {
      alert("A quiz with this name already exists.");
    } else {
      alert("Error adding quiz.");
    }
  }
},

    async updateQuiz() {
      try {
        await axios.put(`/admin/quizzes/${this.editingQuizId}`, this.quizForm, this.authHeader());
        const idx = this.quizzes.findIndex((q) => q.id === this.editingQuizId);
        if (idx !== -1) {
          this.quizzes[idx] = { ...this.quizForm, id: this.editingQuizId };
        }
        this.cancelEdit();
      } catch (err) {
        console.error(err);
        alert("Error updating quiz");
      }
    },

    async deleteQuiz(id) {
      try {
        await axios.delete(`/admin/quizzes/${id}`, this.authHeader());
        this.quizzes = this.quizzes.filter((q) => q.id !== id);
        if (this.editingQuiz && this.editingQuizId === id) {
          this.cancelEdit();
        }
      } catch (err) {
        console.error(err);
        alert("Error deleting quiz");
      }
    },

    startEditQuiz(quiz) {
      this.editingQuiz = true;
      this.editingQuizId = quiz.id;
      Object.assign(this.quizForm, quiz);

      const subject = this.subjects.find((s) => s.id === quiz.subject_id);
      if (subject) {
        this.selectedSubjectForQuiz = subject;
        this.fetchChaptersForQuiz(subject.id).then(() => {
          const chapter = this.chaptersForQuiz.find((c) => c.id === quiz.chapter_id);
          this.selectedChapterForQuiz = chapter || null;
        });
      }
    },

    cancelEdit() {
      this.editingQuiz = false;
      this.editingQuizId = null;
      this.resetQuizForm();
    },

    resetQuizForm() {
      this.quizForm = {
        name: "",
        subject_id: "",
        chapter_id: "",
        date_of_quiz: "",
        time_duration: "",
        remarks: "",
      };
    },
  },
};
</script>

<style scoped>
/* Layout sections */
.section-panel {
  background-color: #7f99df;
  border: 2px solid #0c0c0c;
  border-radius: 0.75rem;
  padding: 2rem;
  margin-bottom: 2.5rem;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.03);
}

.section-heading {
  font-size: 1.5rem;
  font-weight: 700;
  margin-bottom: 1.25rem;
  color: #111827;
}

/* Header Row */
.header-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2.5rem;
}

.btn-purple {
  background-color: #6366f1;
  color: #ffffff;
  padding: 0.5rem 1.25rem;
  border-radius: 0.5rem;
  font-weight: 600;
  transition: background-color 0.2s;
}

.btn-purple:hover {
  background-color: #4f46e5;
}

/* List items */
.list-item {
  background-color: #fffbfb;
  padding: 1rem 1.25rem;
  border-radius: 0.75rem;
  border: 1px solid #d1d5db;
  display: flex;
  justify-content: space-between;
  align-items: center;
  transition: background-color 0.2s ease-in-out;
}

.list-item:hover {
  background-color: #f3f4f6;
}

/* Form inputs */
.form-input,
.form-select {
  width: 100%;
  padding: 0.625rem 0.75rem;
  background-color: #ffffff;
  border: 1px solid #d1d5db;
  border-radius: 0.5rem;
  color: #111827;
  font-size: 1rem;
}

/* Buttons */
.btn-primary {
  background-color: #0a1d3d;
  color: white;
  padding: 0.5rem 1rem;
  font-weight: 600;
  border-radius: 0.5rem;
  transition: background-color 0.2s;
}

.btn-primary:hover {
  background-color: #2563eb;
}

.btn-secondary {
  background-color: #9ca3af;
  color: white;
  padding: 0.5rem 1rem;
  font-weight: 600;
  border-radius: 0.5rem;
  transition: background-color 0.2s;
}

.btn-secondary:hover {
  background-color: #6b7280;
}

.btn-warning {
  background-color: #f59e0b;
  color: white;
  padding: 0.5rem 0.875rem;
  font-weight: 600;
  border-radius: 0.5rem;
  transition: background-color 0.2s;
}

.btn-warning:hover {
  background-color: #d97706;
}

.btn-danger {
  background-color: #ef4444;
  color: white;
  padding: 0.5rem 0.875rem;
  font-weight: 600;
  border-radius: 0.5rem;
  transition: background-color 0.2s;
}

.btn-danger:hover {
  background-color: #dc2626;
}

.btn-success {
  background-color: #10b981;
  color: white;
  padding: 0.5rem 0.875rem;
  font-weight: 600;
  border-radius: 0.5rem;
  transition: background-color 0.2s;
}

.btn-success:hover {
  background-color: #059669;
}
</style>
