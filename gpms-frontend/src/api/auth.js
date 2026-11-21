import axios from "axios";
import settings from "../../settings";

const API_LOGIN = settings.url + "user-manager/token/";

export function login(username, password) {
  return axios.post(
    API_LOGIN,

    {
      username: username,
      password: password,
    },
    {
      skipInterceptor: true,
      allowGuest: true
    }
  );
}
