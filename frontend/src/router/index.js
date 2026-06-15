import { createRouter, createWebHistory } from 'vue-router';
import Login from '../components/Login.vue';
import Register from '../components/Register.vue';
import Dashboard from '../components/Dashboard.vue';
import Landing from '../components/Landing.vue';
import AdminDashboard from '../components/AdminDashboard.vue';
import ManageUsers from '../components/ManageUsers.vue';
import ManageQuizzes from '../components/ManageQuizzes.vue';
import EditQuiz from '../components/EditQuiz.vue';
import AddQuestions from '../components/AddQuestions.vue';
import AttemptQuiz from '../components/AttemptQuiz.vue'; 

function requireAuth(to, from, next) {
  const token = localStorage.getItem('token');
  if (token) {
    next();
  } else {
    next('/login');
  }
}

function requireAdmin(to, from, next) {
  const token = localStorage.getItem('token');
  const isAdmin = localStorage.getItem('is_admin') === 'true';
  if (token && isAdmin) {
    next();
  } else {
    next('/login');
  }
}

const routes = [
  { path: '/', component: Landing },
  { path: '/login', component: Login },
  { path: '/register', component: Register },

  {
    path: '/dashboard',
    name: 'Dashboard',
    component: Dashboard,
    beforeEnter: (to, from, next) => {
      const token = localStorage.getItem('token');
      const isAdmin = localStorage.getItem('is_admin') === 'true';
      if (token && !isAdmin) {
        next();
      } else {
        next('/login');
      }
    },
  },
  {
    path: '/quiz/:id',
    name: 'AttemptQuiz',
    component: AttemptQuiz,
  },
  {
    path: '/admin/dashboard',
    component: AdminDashboard,
    beforeEnter: requireAdmin,
    children: [
      {
        path: 'users',
        component: ManageUsers,
        beforeEnter: requireAdmin,
      },
      {
        path: 'quizzes',
        component: ManageQuizzes,
        beforeEnter: requireAdmin,
      },
      {
        path: 'editquiz/:id',
        name: 'EditQuiz',
        component: EditQuiz,
        props: true,
        beforeEnter: requireAdmin,
      },
      {
        path: 'quizzes/:quizId/addquestions',
        name: 'AddQuestions',
        component: AddQuestions,
        props: true,
        beforeEnter: requireAdmin,
      },
      {
        path: '/redirect-temp',
        name: 'RedirectTemp',
        component: {
          template: '<div></div>',
        },
      },
    ],
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

export default router;
