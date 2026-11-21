import Axios from "axios";
import { useAuthStore } from "../src/UserManagement/stores/auth";
import setting from "@/../settings";
import { HandelError } from "../src/utils/HandelError";
import { state as primaryState } from "@/../src/store/state";

const api = Axios.create({
  baseURL: setting.url,
  // timeout: 1000000,
  withCredentials: true, // مهم جداً للـ HttpOnly cookies
});

 

// CSRF Protection (إذا backend يدعمه)
api.defaults.xsrfCookieName = "XSRF-TOKEN";
api.defaults.xsrfHeaderName = "X-XSRF-TOKEN";

// Default headers
api.defaults.headers.common["Accept-Language"] = "ar";

// ================================
// REQUEST INTERCEPTORa
// ================================
api.interceptors.request.use(
  (config) => {
    
    const authStore = useAuthStore();
    
    const token =
      authStore.accessToken ||
      (typeof localStorage !== "undefined" ? localStorage.getItem("token") : null);

    // Sync memory store if restored from localStorage
    if (token && !authStore.accessToken) {
      authStore.accessToken = token;
    }
    
    // Access Token from MEMORY only
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }

    const exId = primaryState?.organization_ex_id || JSON.parse(localStorage.getItem("current_org") || "{}")?.ex_id;
    if (exId) {
      config.headers["X-Organization-ExId"] = exId;
    }

    // Optional: filter transformation logic (kept as-is)
    if (config.params && config?.params?.filters) {
      
      const hasPagination = config.params.hasPagination;
      config.method = "post";
      
      if (
        !config.url.endsWith("/filter/") &&
        !config.url.endsWith("/filter-paginate/")
        ) {
          config.url += hasPagination ? "filter-paginate/" : "filter/";
        
        }

      var filtersPatam = []
      if(config.data && config.data.filters){
        filtersPatam.push(...config?.data?.filters)
      }
      if(config.params&& config.params.filters){
        filtersPatam.push(...config.params.filters )
      }
        
    

      config.data = {
        ...(config.data || {}),
        filters:filtersPatam
      };
      // filters:[...config?.data?.filters, ...config?.params?.filters],

      const { filters, ...rest } = config.params;
      config.params = rest;
    }

    return config;
  },
  (error) => Promise.reject(error)
);

// ================================
// RESPONSE INTERCEPTOR (BFF STYLE)
// ================================
api.interceptors.response.use(
  (response) => response,

  async (error) => {
    
    if (error?.config?.skipInterceptor) return Promise.reject(error);

    const authStore = useAuthStore();
    const originalRequest = error.config;

    const isAuthEndpoint =
      originalRequest?.url?.includes("/auth/") ||
      originalRequest?.url?.includes("/sso/") ||
      originalRequest?.url?.includes("/mfa/") ||
      originalRequest?.url?.includes("/token/");

    // ================================
    // HYBRID BFF RULE:
    // NO REFRESH IN FRONTEND
    // ================================
    if (error.response?.status === 401 && !isAuthEndpoint) {
      try {
        await authStore.logout();
      } catch (e) {}
      authStore.clearAuth();
      if (!window.location.pathname.includes("/login")) {
        window.location.href = "/login";
      }
      return Promise.reject(error);
    }

    // General error handler
    HandelError(error);

    return Promise.reject(error);
  }
);

export default api;
