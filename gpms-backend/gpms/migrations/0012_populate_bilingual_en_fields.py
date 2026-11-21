"""
gpms/migrations/0012_populate_bilingual_en_fields.py

إثراء الحقول الإنجليزية الفارغة (*_en) في الجداول ثنائية اللغة
(DifficultyLevel, SelectionCriterion, FAQ) حتى تظهر البيانات مكتملة عند التبديل إلى الإنجليزية.
"""
from django.db import migrations


DIFFICULTY_EN_MAP = {
    'متوسط': 'Intermediate',
    'متقدم': 'Advanced',
    'تحدي عالي / ريادي': 'High Challenge / Entrepreneurial',
}

CRITERION_EN_MAP = {
    'أصالة الفكرة والابتكار التقني': 'Idea Originality & Technical Innovation',
    'وضوح منهجية العمل وخطة التنفيذ': 'Methodology Clarity & Execution Plan',
    'الجدوى الفنية وملاءمة التقنيات': 'Technical Feasibility & Stack Suitability',
    'الأثر والقابلية للتطبيق في سوق العمل': 'Market Impact & Practical Applicability',
}

FAQ_EN_MAP = {
    'ما هو الحد الأدنى والأقصى لأعضاء فريق التخرج؟': (
        'What is the minimum and maximum size of a graduation project team?',
        'Typically the minimum is 3 students and the maximum is 5 students, though capacity may vary depending on each specific project in the projects bank.',
    ),
    'هل يمكن لفريق تقديم فكرة من خارج بنك المشاريع المقترحة؟': (
        'Can a team propose an idea outside the suggested projects bank?',
        'Yes, the system offers the "Student Project Idea" option where the idea is reviewed and approved by the academic department before work begins.',
    ),
    'متى يُعتبر مقترح المشروع (Proposal) معتمداً نهائياً؟': (
        'When is a project proposal considered final approved?',
        'After initial review and approval by the academic supervisor, followed by final approval from the Department Chair.',
    ),
    'ما هي شروط أهلية الطالب للتقديم على مشروع التخرج؟': (
        'What are the student eligibility requirements to apply for a graduation project?',
        'The student must have an active enrollment status, have completed at least 80% of the study plan credit hours, and have no academic holds or suspension warnings.',
    ),
    'هل يجوز للطالب أن يكون عضواً في أكثر من فريق في نفس الوقت؟': (
        'Can a student be a member of more than one team at the same time?',
        'No, system rules strictly prohibit duplicate active team memberships for a student within the same academic semester.',
    ),
    'ما هو الإجراء عند رغبة عضو في الانسحاب من الفريق؟': (
        'What is the procedure when a member wants to withdraw from a team?',
        'The member submits a formal withdrawal request stating the reasons via the Team Requests screen, subject to team representative and coordinator approval.',
    ),
    'هل يمكن تقديم فكرة مشروع من خارج بنك المشاريع المقترحة؟': (
        'Can a project idea be submitted from outside the suggested projects bank?',
        'Yes, the platform provides the Student Project Ideas workspace where the idea is reviewed by the academic department and converted into an official project draft if approved.',
    ),
    'ما الذي يحدث عند طلب المشرف تعديلات على البروبوزل؟': (
        'What happens when the supervisor requests revisions on a proposal?',
        'The team reviews the supervisor notes, updates the document, and uploads a new version (e.g., Version 2) without deleting previous versions to preserve history.',
    ),
    'كيف يتم توزيع درجات التقييم النهائي للمشروع؟': (
        'How are the final project evaluation weights distributed?',
        'Scores follow the officially approved criteria rubric: 25% for Idea Originality, 25% for Methodology, 25% for Technical Feasibility, and 25% for Market Impact & Defense.',
    ),
}


def populate_bilingual_en(apps, schema_editor):
    DifficultyLevel = apps.get_model('gpms', 'DifficultyLevel')
    SelectionCriterion = apps.get_model('gpms', 'SelectionCriterion')
    FAQ = apps.get_model('gpms', 'FAQ')
    Screen = apps.get_model('screens', 'Screen')

    for row in DifficultyLevel.objects.filter(is_deleted=False):
        if not row.name_en and row.name_ar in DIFFICULTY_EN_MAP:
            row.name_en = DIFFICULTY_EN_MAP[row.name_ar]
            row.save(update_fields=['name_en'])

    for row in SelectionCriterion.objects.filter(is_deleted=False):
        if not row.name_en and row.name_ar in CRITERION_EN_MAP:
            row.name_en = CRITERION_EN_MAP[row.name_ar]
            row.save(update_fields=['name_en'])

    for row in FAQ.objects.filter(is_deleted=False):
        en_pair = FAQ_EN_MAP.get(row.question_ar)
        if en_pair:
            changed = []
            if not row.question_en:
                row.question_en = en_pair[0]
                changed.append('question_en')
            if not row.answer_en:
                row.answer_en = en_pair[1]
                changed.append('answer_en')
            if changed:
                row.save(update_fields=changed)

    sc = Screen.objects.filter(route='gpms-system-settings', fk_default_system_id=1).first()
    if sc and (not sc.name_en or sc.name_en == 'GPMS System Settings'):
        sc.name_en = 'GPMS System Settings & Policies'
        sc.save(update_fields=['name_en'])


def reverse_noop(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('gpms', '0011_link_system_settings_view'),
    ]

    operations = [
        migrations.RunPython(populate_bilingual_en, reverse_noop),
    ]
