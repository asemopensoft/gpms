import { reactive } from "vue";
import { state } from "@/store/state";
import shared from "external-components";

const STORAGE_KEY = "current_org";

const states = reactive({
  loaded: false,
  loading: false,
  institutions: [],
  children: [],
  currentInstitution: null,
  currentChild: null,
  userTypeString: null,
});

const mapToIdName = (data) => {
  if (!data) return [];
  const list = Array.isArray(data) ? data : Object.values(data);
  const mappedList = list.map((item) => ({
    ...item,
    id: item.fk_organization || item.id || item.company_id || item.org_id || item.organization_id,
    user_org_id: item.id,
    name: item.fk_organization_name_ar || item.fk_organization__name || item.organization_name_ar || item.organization_name || item.name || item.name_ar || item.name_en || item.company_name || item.title || "",
    name_ar: item.fk_organization_name_ar || item.fk_organization__name_ar || item.organization_name_ar || item.name_ar || item.name || "",
    name_en: item.fk_organization__name_en || item.fk_organization_name_en || item.organization_name_en || item.name_en || "",
    logo: item.fk_organization__logo || item.organization_logo || item.logo || "",
    system_type: item.fk_organization__type_of_main_system || item.system_type || "",
    system_type_display: item.fk_organization__type_of_main_system__display || item.fk_organization__type_of_main_system || item.system_type_display || item.system_type || "",
  }));
  
  return mappedList;
};

/**
 * حفظ المؤسسة الحالية في localStorage
 */
function persistOrg(org) {
  if (org) {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(org));
  } else {
    localStorage.removeItem(STORAGE_KEY);
  }
}

/**
 * استعادة المؤسسة من localStorage
 */
function restoreFromStorage() {
  try {
    const cached = localStorage.getItem(STORAGE_KEY);
    if (cached) {
      return JSON.parse(cached);
    }
  } catch (e) {
    localStorage.removeItem(STORAGE_KEY);
  }
  return null;
}

/**
 * جلب المؤسسات من مسار user-manager/user-organizations/
 */
async function fetchUserOrganizations(axiosOrApi) {
  const res = await axiosOrApi.get("api/v1/portal/organizations/my-organizations/", {
    skipInterceptor: true,
  });
  const data = res?.data?.data || res?.data?.results || res?.data;
  
  if (data?.user_type) {
    states.userTypeString = data.user_type;
    if (data.user_type === 'guardian') {
      states.children = (data.children || []).map(child => ({
        id: child.student_id,
        name: child.student_name_ar || child.student_name_en,
        image: child.student_image,
        organizations: mapToIdName(child.organizations)
      }));
      
      let allOrgs = [];
      states.children.forEach(c => {
         c.organizations.forEach(org => {
            org.child_id = c.id;
            allOrgs.push(org);
         });
      });
      return allOrgs;
    } else if (Array.isArray(data?.organizations)) {
      return mapToIdName(data.organizations);
    }
  }

  return mapToIdName(data);
}

async function load(axios) {
  if (states.loaded || states.loading) return;
  states.loading = true;

  try {
    if (!state.is_super_user) {
      states.institutions = await fetchUserOrganizations(axios);
      if (states.userTypeString === 'guardian' && states.children.length > 0) {
        if (!states.currentChild) {
          states.currentChild = states.children[0];
          state.fk_child_student = states.currentChild.id;
        }
      }
    } else {
      states.institutions = await fetchUserOrganizations(axios);
    }

    // استعادة المؤسسة المحفوظة إذا كانت لا تزال ضمن القائمة
    const cached = restoreFromStorage();
    if (cached && states.institutions.some((org) => org.id === cached.id)) {
      states.currentInstitution = cached;
      state.organization_id = cached.id;
      state.organization_ex_id = cached.ex_id;
      state.organization_system_type = cached.system_type;
    }

    states.loaded = true;
  } catch (error) {
    console.error("Institution load error:", error);
  } finally {
    states.loading = false;
  }
}

function switchInstitution(org) {
  states.currentInstitution = org;
  state.organization_id = org?.id;
  state.organization_ex_id = org?.ex_id;
  if (org?.child_id) {
    state.fk_child_student = org.child_id;
    states.currentChild = states.children.find(c => c.id === org.child_id) || states.currentChild;
  }
  state.organization_system_type = org?.system_type;
  persistOrg(org);
  shared.changeKeyScreen();
}

/**
 * اختيار مؤسسة (بدون تحديث الشاشة — يستخدم في شاشة الاختيار)
 */
function selectInstitution(org) {
  states.currentInstitution = org;
  state.organization_id = org?.id;
  state.organization_ex_id = org?.ex_id;
  if (org?.child_id) {
    state.fk_child_student = org.child_id;
    states.currentChild = states.children.find(c => c.id === org.child_id) || states.currentChild;
  }
  state.organization_system_type = org?.system_type;
  persistOrg(org);
}

async function switchChildren(child) {
  states.loading = true;
  states.currentChild = child;
  state.fk_child_student = child.id;
  // Previously this re-fetched organizations, but now organizations are fetched all at once.
  // We can just filter them or rely on SelectOrganization.vue to display the correct ones.
  states.loading = false;
  shared.changeKeyScreen();
  try {
    states.institutions = await fetchUserOrganizations(shared.api);

    if (states.institutions.length > 0) {
      states.currentInstitution = states.institutions[0];
      state.organization_id = states.currentInstitution.id;
      state.organization_ex_id = states.currentInstitution.ex_id;
      state.organization_system_type = states.currentInstitution.system_type;
      persistOrg(states.currentInstitution);
    } else {
      states.currentInstitution = null;
      state.organization_id = undefined;
      state.organization_ex_id = undefined;
      state.organization_system_type = undefined;
      persistOrg(null);
    }
  } finally {
    states.loading = false;

    shared.changeKeyScreen();
  }
}

/**
 * مسح بيانات المؤسسة (عند تسجيل الخروج)
 */
function clearInstitution() {
  states.currentInstitution = null;
  states.currentChild = null;
  states.institutions = [];
  states.children = [];
  states.loaded = false;
  states.loading = false;
  state.organization_id = undefined;
  state.organization_ex_id = undefined;
  state.organization_system_type = undefined;
  localStorage.removeItem(STORAGE_KEY);
}

export default {
  install(app) {
    app.config.globalProperties.$institution = {
      states,
      load,
      switchInstitution,
      selectInstitution,
      switchChildren,
      clearInstitution,
    };
  },
};
