import axios from 'axios';

// // 创建axios实例
// const api = axios.create({
//   baseURL: 'http://localhost:2024',  // 或者使用您的IP地址
//   timeout: 10000,
// });

// 或者动态获取当前主机的IP
const getBaseURL = () => {
  const hostname = window.location.hostname;
  const port = window.location.port;
  if (hostname === 'localhost' || hostname === '127.0.0.1') {
    return 'http://localhost:2024';
  } else {
    return `http://${hostname}:2024`;  // 使用当前访问的IP
  }
};

const api = axios.create({
  baseURL: getBaseURL(),
  timeout: 10000,
});

// 请求拦截器 - 添加token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// 响应拦截器 - 处理错误和考试状态冲突
api.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/';
    } else if (error.response?.status === 409) {
      // 考试状态冲突，清除本地考试状态
      console.warn('检测到考试状态冲突，清除本地状态');
      localStorage.removeItem('activeExam');
      localStorage.removeItem('examSessionData');
      localStorage.removeItem('examAnswers');
      localStorage.removeItem('examStartTime');
      
      // 对于获取考试状态的请求，返回空数据而不是错误
      if (error.config.url.includes('/exams/sessions') || 
          error.config.url.includes('/exams/status')) {
        return Promise.resolve({ data: [] });
      }
    }
    return Promise.reject(error);
  }
);

// 获取考试详情
api.getExamDetail = function(sessionId) {
  return this.get(`/api/exams/detail/${sessionId}`);
};

export default api;