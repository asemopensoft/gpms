import shared from "external-components";
import setting from "@/../settings";
import { state } from "@/store/state";

export const getProfile = async function () {
  await shared.api(setting.url + "user-manager/profile/").then((e) => {
    const response = e?.data?.data || e.data;

    state.is_super_user = response.ib;
    state.fk_user_type = response.fk_user_type;
    state.user_id = response.id

    let profile = {};
    profile.first_name = response.first_name;
    profile.last_name = response.last_name;
    profile.username = response.username;
    profile.image_user = response.image_user;
    profile.org_logo = response.org_logo;
    profile.fk_user_type = response.fk_user_type;
    profile.zi = response.zi;

    state.profile = profile;

    let data = {};
    if (Array.isArray(response?.permissions))
      response?.permissions?.forEach((element) => {
        if (!data[element.route]) data[element.route] = [];

        data[element.route].push(element.operation_type);
      });

    state.permissions = data;

    // مزامنة صلاحيات Core مع authStore الرسمي في shared-project-v4 لتعمل v-auth وcheckPermission
    try {
      const authStore = shared.useAuthStore?.();
      if (authStore) {
        authStore.setPermissions(data);
        authStore.isSuperUser = !!response.ib;
      }
    } catch (_err) {
      // authStore may not be active outside Pinia context
    }
  });
};

export const fix_image_url = (url) => {
  if (url.includes("http")) {
    url = url.replace(/:\/\/\/+/, "://");
    const [http, rem] = url.split(/:\/\//);
    return `${http}://${rem.replace(/\/+/, "/")}`;
  }
  return url.replace(/\/+/, "/");
};

export const fix_branch_field = (field, data) => {
  return Object?.assign(data, { [field]: data[field] ?? null });
};
export const formatHijriDate = (date) => {
  if(!date) return '';

  try{
    const d = new Date(date);
    if(isNaN (d.getTime())) return date;
    return new Intl.DateTimeFormat('ar-SA-u-ca-islamic-umalqura-nu-latn', {
    year: 'numeric',
    month:'2-digit',
    day:'2-digit',
    }).format(d);

} catch (e) {

return date;
}
};
