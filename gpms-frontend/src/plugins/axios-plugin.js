import Axios from "axios";
import { base_url } from "@/main";
import shared from "external-components";
import { state } from "@/store/state";
const AxiosPlugin = {
  install(app) {
    Axios.defaults.baseURL = base_url;
    // var token = localStorage.getItem("token") != null
    //     ?  localStorage.getItem("token") : "";
    var token = localStorage.getItem("token") || null;
    Axios.defaults.headers.common["Authorization"] = token
      ? `Bearer ${token}`
      : null;
    Axios.defaults.withCredentials = true;
    Axios.defaults.headers.post["Content-Type"] = "application/json";
    Axios.defaults.headers.get["Content-Type"] = "application/json";
    Axios.defaults.headers.get["Content-Language"] = "ar";
    Axios.defaults.headers.get["Accept-Language"] = "ar";
    Axios.defaults.headers.post["Accept-Language"] = "ar";
    Axios.defaults.headers.put["Accept-Language"] = "ar";
    Axios.defaults.headers.patch["Accept-Language"] = "ar";
    Axios.interceptors.request.use(
      (config) => {
        const token = localStorage.getItem("token");

        if(!token && !config.allowGuest) {
          return Promise.reject({
            message:"NO_TOKEN",
            config
          });
        }

        if(token){
          config.headers.Authorization = `Bearer ${token}`;
        }

        const exId = state.organization_ex_id || JSON.parse(localStorage.getItem("current_org") || "{}")?.ex_id;
        if (exId) {
          config.headers["X-Organization-ExId"] = exId;
        }
        return config;
      },  
      (error) => {
        return Promise.reject(error);
      }
    );
    Axios.interceptors.response.use(
      (response) => response,
      (error) => {
        if (error.config.skipInterceptor) return Promise.reject(error);

        shared.HandelError(error);
        return Promise.reject(error);
      }
    );
    app.config.globalProperties.$axios = Axios;
  },
};
export default AxiosPlugin;
