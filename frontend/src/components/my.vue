<template>
  <div class="container bg-dark text-light p-4 rounded shadow mt-4">
    <h3 class="text-info mb-4">Manage Quizzes</h3>

    <div class="row">
      <!-- Subjects Panel -->
      <div class="col-md-4 mb-4">
        <h5>Subjects</h5>
        <div class="input-group mb-2">
          <input
            v-model="subjectForm.name"
            class="form-control bg-dark text-light border-secondary"
            placeholder="New Subject Name"
            aria-label="New Subject Name"
          />
          <button @click="addSubject" class="btn btn-success">Add</button>
        </div>
        <ul class="list-group">
          <li
            v-for="subject in subjects"
            :key="subject.id"
            :class="[
              'list-group-item bg-dark text-light border-secondary',
              { active: selectedSubject?.id === subject.id }
            ]"
            @click="selectSubject(subject)"
          >
            <div class="d-flex justify-content-between align-items-center">
              <div class="flex-grow-1">
                <span v-if="editingSubjectId !== subject.id">{{ subject.name }}</span>
                <input
                  v-else
                  v-model="subjectEditForm.name"
                  class="form-control form-control-sm bg-dark text-light"
                  aria-label="Edit Subject Name"
                />
              </div>
              <div class="ms-2 d-flex gap-1">
                <button
                  v-if="editingSubjectId === subject.id"
                  @click="updateSubject(subject.id)"
                  class="btn btn-sm btn-success"
                >
                  Save
                </button>
                <button
                  v-if="editingSubjectId === subject.id"
                  @click="cancelEditSubject"
                  class="btn btn-sm btn-secondary"
                >
                  Cancel
                </button>
                <button
                  v-if="editingSubjectId !== subject.id"
                  @click.stop="startEditSubject(subject)"
                  class="btn btn-sm btn-warning"
                >
                  Edit
                </button>
                <button
                  @click.stop="deleteSubject(subject.id)"
                  class="btn btn-sm btn-danger"
                >
                  Delete
                </button>
              </div>
            </div>
          </li>
        </ul>
      </div>

      <!-- Chapters Panel -->
      <div class="col-md-4 mb-4">
        <h5>Chapters</h5>
        <div class="mb-2">
          <select
            v-model="selectedSubjectForChapter"
            class="form-select bg-dark text-light border-secondary"
            aria-label="Select Subject for Chapter"
          >
            <option disabled value="">Select Subject</option>
            <option
              v-for="subject in subjects"
              :key="subject.id"
              :value="subject"
            >
              {{ subject.name }}
            </option>
          </select>
        </div>

        <div v-if="selectedSubjectForChapter">
          <div class="input-group mb-2">
            <input
              v-model="chapterForm.name"
              class="form-control bg-dark text-light border-secondary"
              placeholder="New Chapter Name"
              aria-label="New Chapter Name"
            />
            <button @click="addChapter" class="btn btn-success">Add</button>
          </div>

          <ul class="list-group">
            <li
              v-for="chapter in chapters"
              :key="chapter.id"
              :class="[
                'list-group-item bg-dark text-light border-secondary',
                { active: selectedChapter?.id === chapter.id }
              ]"
              @click="selectChapter(chapter)"
            >
              <div class="d-flex justify-content-between align-items-center">
                <div class="flex-grow-1">
                  <span v-if="editingChapterId !== chapter.id">{{ chapter.name }}</span>
                  <input
                    v-else
                    v-model="chapterEditForm.name"
                    class="form-control form-control-sm bg-dark text-light"
                    aria-label="Edit Chapter Name"
                  />
                </div>
                <div class="ms-2 d-flex gap-1">
                  <button
                    v-if="editingChapterId === chapter.id"
                    @click.stop="updateChapter(chapter)"
                    class="btn btn-sm btn-success"
                  >
                    Save
                  </button>
                  <button
                    v-if="editingChapterId === chapter.id"
                    @click.stop="cancelEditChapter"
                    class="btn btn-sm btn-secondary"
                  >
                    Cancel
                  </button>
                  <button
                    v-if="editingChapterId !== chapter.id"
                    @click.stop="startEditChapter(chapter)"
                    class="btn btn-sm btn-warning"
                  >
                    Edit
                  </button>
                  <button
                    @click.stop="deleteChapter(chapter.id)"
                    class="btn btn-sm btn-danger"
                  >
                    Delete
                  </button>
                </div>
              </div>
            </li>
          </ul>
        </div>
        <div v-else class="text-muted">
          Please select a subject to manage chapters.
        </div>
      </div>

      <!-- Quiz Creation Panel -->
      <div class="col-md-4 mb-4">
        <h5>{{ editingQuiz ? "Edit Quiz" : "Create Quiz" }}</h5>
        <form @submit.prevent="validateAndSubmitQuiz">
          <select
            v-model="selectedSubjectForQuiz"
            @change="onQuizSubjectChange"
            class="form-select bg-dark text-light border-secondary mb-2"
            aria-label="Select Subject for Quiz"
            required
          >
            <option disabled value="">Select Subject</option>
            <option
              v-for="subject in subjects"
              :key="subject.id"
              :value="subject"
            >
              {{ subject.name }}
            </option>
          </select>

          <select
            v-model="selectedChapterForQuiz"
            class="form-select bg-dark text-light border-secondary mb-2"
            :disabled="chaptersForQuiz.length === 0"
            aria-label="Select Chapter for Quiz"
            required
          >
            <option disabled value="">Select Chapter</option>
            <option
              v-for="chapter in chaptersForQuiz"
              :key="chapter.id"
              :value="chapter"
            >
              {{ chapter.name }}
            </option>
          </select>

          <input
            v-model="quizForm.name"
            type="text"
            class="form-control bg-dark text-light border-secondary mb-2"
            placeholder="Quiz Name"
            required
          />

          <input
            v-model="quizForm.date_of_quiz"
            type="date"
            class="form-control bg-dark text-light border-secondary mb-2"
          />

          <input
            v-model="quizForm.time_duration"
            type="text"
            class="form-control bg-dark text-light border-secondary mb-2"
            placeholder="Duration (e.g. 30 mins)"
          />

          <input
            v-model="quizForm.remarks"
            type="text"
            class="form-control bg-dark text-light border-secondary mb-2"
            placeholder="Remarks"
          />

          <button class="btn btn-primary me-2">
            {{ editingQuiz ? "Update" : "Add" }} Quiz
          </button>
          <button
            v-if="editingQuiz"
            type="button"
            @click="cancelEdit"
            class="btn btn-secondary"
          >
            Cancel
          </button>
        </form>
      </div>
    </div>

    <!-- Quiz List Section -->
    <div v-if="selectedChapter" class="mt-4">
      <h5>
        Quizzes in <span class="text-info">{{ selectedChapter.name }}</span>
      </h5>
      <ul class="list-group">
        <li
          v-for="quiz in quizzes"
          :key="quiz.id"
          class="list-group-item bg-dark text-light border-secondary d-flex justify-content-between align-items-center"
        >
          <div>
            <strong>{{ quiz.name }}</strong>
            <br />
            Date: {{ quiz.date_of_quiz || 'No date' }}<br />
            Duration: {{ quiz.time_duration || 'N/A' }}<br />
            Remarks: {{ quiz.remarks || 'None' }}
          </div>
          <div>
            <button
              @click="startEditQuiz(quiz)"
              class="btn btn-sm btn-warning me-2"
            >
              Edit
            </button>
            <button
              @click="deleteQuiz(quiz.id)"
              class="btn btn-sm btn-danger"
            >
              Delete
            </button>
          </div>
        </li>
      </ul>
    </div>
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
        this.selectSubject(res.data.subject);
      } catch (err) {
        console.error(err);
        if (err.response?.status === 409) {
          alert("This subject already exists.");
        } else {
          alert("Error adding subject.");
        }
      }
    },

    async deleteSubject(id) {
      try {
        await axios.delete(`/admin/subjects/${id}`, this.authHeader());
        this.subjects = this.subjects.filter((s) => s.id !== id);
        this.selectedSubject = null;
        this.selectedSubjectForChapter = null;
        this.chapters = [];
        this.quizzes = [];
      } catch (err) {
        console.error(err);
        alert("Error deleting subject");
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
        if (this.selectedSubject?.id === id) {
          this.selectedSubject.name = this.subjectEditForm.name;
        }
        this.cancelEditSubject();
      } catch (err) {
        console.error(err);
        alert("Error updating subject");
      }
    },

    selectSubject(subject) {
      this.selectedSubject = subject;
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
        this.selectedChapter = res.data.chapter;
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
        if (this.selectedChapter?.id === chapter.id) {
          this.selectedChapter.name = this.chapterEditForm.name;
        }
        this.cancelEditChapter();
      } catch (err) {
        console.error(err);
        alert("Error updating chapter");
      }
    },

    selectChapter(chapter) {
      this.selectedChapter = chapter;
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
    this.resetQuizForm();

    const createdQuiz = res.data.quiz; // assuming the created quiz is here

    // Redirect to add questions page with quiz ID as param
    this.$router.push({ name: "AddQuestions", params: { quizId: createdQuiz.id } });

  } catch (err) {
    console.error(err);
    if (err.response?.status === 409) {
      alert("A quiz with this name already exists.");
    } else {
      alert("Error adding quiz.");
    }
  }
}
,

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
