// ===== GPMS Backend URLs =====
const url = "http://localhost:33370/"; // GPMS backend (default)
// const url = "http://localhost:8000/"; // dev alt

function remove_http(url) {
  return url.replace(/^https?:\/\//, "");
}

const websocket_url = remove_http(url);
var settings = {
  port: 6060,
  url: url,
  url_img: url.slice(0, -1),
  websocket_url: websocket_url,
  url_sidbar: url,
  url_login: url,
  multiple_company: false,

  url_field: "screens/screen/",
  api_key: "qwertyuiop",
  current_year: {},
  drawer: {
    type: "nav-bar",
    width: "300",
    height: "",
  },
  dialog: {
    width: "500",
    height: "500",
  },
};

export default settings;
