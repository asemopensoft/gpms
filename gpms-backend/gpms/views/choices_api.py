"""
gpms/views/choices_api.py
نقطة استعلام موحدة للخيارات (Choices) مطابقة تماماً لهيكلية نظام الجامعات (UMS).
تخدم /choices/<str:choices>/ مثل CompanyLevelChoices لشاشة مجموعات المستخدمين وخيارات GPMS.
"""
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from OpenSoftCoreV41.screens.choices import *  # noqa: F401,F403
from OpenSoftCoreV41.utils.helpers.exceptions.response_handler import ResponseHandler
from gpms.choices import *  # noqa: F401,F403


def get_choices_to_list(choices):
    data_list = []
    for choice in choices:
        data_list.append({
            'id': choice,
            'name': choice.label,
            'key': choice.name,
        })
    return data_list


class GetChoicesAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, choices):
        if choices not in globals():
            return ResponseHandler.bad_request(message=f"الخيار {choices} غير موجود")

        choice_cls = globals().get(choices)
        if not getattr(request.user, 'is_superuser', False) and choices == 'CompanyLevelChoices':
            user_org = getattr(getattr(request.user, 'fk_organization', None), 'company_level', None)
            all_list = get_choices_to_list(choice_cls)
            filtered = (
                [c for c in all_list if 'id' in c and c['id'] > user_org]
                if user_org is not None
                else all_list
            )
            return ResponseHandler.success(data=filtered)

        return ResponseHandler.success(data=get_choices_to_list(choice_cls))
