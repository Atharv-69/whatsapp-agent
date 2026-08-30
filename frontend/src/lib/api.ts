import axios from "axios";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

// Request interceptor to attach JWT token and X-Business-ID
apiClient.interceptors.request.use((config) => {
  if (typeof window !== "undefined") {
    const token = localStorage.getItem("token");
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    const businessId = localStorage.getItem("business_id");
    if (businessId) {
      config.headers["X-Business-ID"] = businessId;
    }
  }
  return config;
});

// Response interceptor for auth expiration handling
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401 && typeof window !== "undefined") {
      if (!window.location.pathname.includes("/login")) {
        localStorage.removeItem("token");
        localStorage.removeItem("business_id");
        window.location.href = "/login";
      }
    }
    return Promise.reject(error);
  }
);

export const authApi = {
  login: (email: string, password: string) =>
    apiClient.post("/auth/login", { email, password }),
  register: (data: { email: string; password: string; full_name: string; business_name: string; business_type_key?: string }) =>
    apiClient.post("/auth/register", data),
  getMe: () => apiClient.get("/auth/me"),
};

export const businessApi = {
  getMyBusiness: () => apiClient.get("/businesses/me"),
  updateMyBusiness: (data: any) => apiClient.put("/businesses/me", data),
  getTemplates: () => apiClient.get("/businesses/templates"),
  getWhatsAppAccount: () => apiClient.get("/businesses/whatsapp-account"),
  updateWhatsAppAccount: (data: any) => apiClient.put("/businesses/whatsapp-account", data),
};

export const conversationsApi = {
  list: (params?: { state?: string; intent?: string; limit?: number }) =>
    apiClient.get("/conversations", { params }),
  getDetail: (id: string) => apiClient.get(`/conversations/${id}`),
  updateState: (id: string, state: string, notes?: string) =>
    apiClient.post(`/conversations/${id}/state`, { state, notes }),
  sendHumanMessage: (id: string, content: string) =>
    apiClient.post(`/conversations/${id}/messages`, { content, message_type: "text" }),
  sendFeedback: (id: string, rating: number, reason?: string, comment?: string) =>
    apiClient.post(`/conversations/${id}/feedback`, { conversation_id: id, rating, reason, comment }),
};

export const customersApi = {
  list: (params?: { search?: string; lead_status?: string }) =>
    apiClient.get("/customers", { params }),
  get: (id: string) => apiClient.get(`/customers/${id}`),
  update: (id: string, data: any) => apiClient.put(`/customers/${id}`, data),
};

export const leadsApi = {
  list: (params?: { status?: string; min_score?: number }) =>
    apiClient.get("/leads", { params }),
  get: (id: string) => apiClient.get(`/leads/${id}`),
  update: (id: string, data: any) => apiClient.put(`/leads/${id}`, data),
  getFields: () => apiClient.get("/leads/qualification/fields"),
  createField: (data: any) => apiClient.post("/leads/qualification/fields", data),
  deleteField: (id: string) => apiClient.delete(`/leads/qualification/fields/${id}`),
};

export const enquiriesApi = {
  list: (params?: { status?: string }) => apiClient.get("/enquiries", { params }),
  create: (data: any) => apiClient.post("/enquiries", data),
  update: (id: string, data: any) => apiClient.put(`/enquiries/${id}`, data),
};

export const knowledgeApi = {
  listSources: (params?: { approval_status?: string }) =>
    apiClient.get("/knowledge/sources", { params }),
  createManualSource: (data: { title: string; content: string; source_type?: string; priority?: number }) =>
    apiClient.post("/knowledge/sources", { ...data, source_type: data.source_type || "manual" }),
  scrapeWebsite: (url: string, title?: string) =>
    apiClient.post("/knowledge/sources/scrape", { url, title }),
  uploadDocument: (formData: FormData) =>
    apiClient.post("/knowledge/sources/upload", formData, {
      headers: { "Content-Type": "multipart/form-data" },
    }),
  approveSource: (id: string, approval_status: string, is_active: boolean = true) =>
    apiClient.post(`/knowledge/sources/${id}/approve`, { approval_status, is_active }),
  deleteSource: (id: string) => apiClient.delete(`/knowledge/sources/${id}`),

  listFaqs: () => apiClient.get("/knowledge/faqs"),
  createFaq: (data: { question: string; answer: string; category?: string }) =>
    apiClient.post("/knowledge/faqs", data),
  updateFaq: (id: string, data: any) => apiClient.put(`/knowledge/faqs/${id}`, data),
  deleteFaq: (id: string) => apiClient.delete(`/knowledge/faqs/${id}`),

  listServices: () => apiClient.get("/knowledge/services"),
  createService: (data: any) => apiClient.post("/knowledge/services", data),
  deleteService: (id: string) => apiClient.delete(`/knowledge/services/${id}`),
};

export const rulesApi = {
  get: () => apiClient.get("/rules"),
  update: (data: any) => apiClient.put("/rules", data),
};

export const knowledgeGapsApi = {
  list: (status: string = "open") => apiClient.get("/knowledge-gaps", { params: { status } }),
  resolve: (id: string, answer: string, category: string = "General") =>
    apiClient.post(`/knowledge-gaps/${id}/resolve`, { answer, category }),
  ignore: (id: string) => apiClient.post(`/knowledge-gaps/${id}/ignore`),
};

export const analyticsApi = {
  getSummary: () => apiClient.get("/analytics/summary"),
};

export const testingApi = {
  chat: (data: { message: string; customer_wa_id?: string; customer_name?: string }) =>
    apiClient.post("/testing-sandbox/chat", data),
  runScenarios: () => apiClient.post("/testing-sandbox/run-scenarios"),
  simulateWebhook: (data: { business_id?: string; from_wa_id: string; from_name?: string; text: string }) =>
    apiClient.post("/webhooks/whatsapp/simulate", data),
};

export const teamApi = {
  list: () => apiClient.get("/team"),
  invite: (data: { email: string; full_name: string; password: string; role?: string }) =>
    apiClient.post("/team", data),
  remove: (id: string) => apiClient.delete(`/team/${id}`),
};
