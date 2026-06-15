import { createApp } from 'vue';
import './style.css';
import App from './app.vue';  
import router from './router';
import axios from 'axios'; 

axios.defaults.baseURL = 'http://localhost:5000';

axios.defaults.withCredentials = true

createApp(App).use(router).mount('#app');
