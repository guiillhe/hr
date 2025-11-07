from django.contrib import admin
from .models import FormTemplate


@admin.register(FormTemplate)
class FormTemplateAdmin(admin.ModelAdmin):
	list_display = ('title', 'active', 'created_by', 'created_at')
	list_filter = ('active', 'created_at')
	search_fields = ('title', 'description')
	date_hierarchy = 'created_at'


from .models import FormSubmission


@admin.register(FormSubmission)
class FormSubmissionAdmin(admin.ModelAdmin):
	list_display = ('form', 'created_by', 'created_at')
	list_filter = ('form', 'created_at')
	search_fields = ('form__title',)
	readonly_fields = ('submission_data', 'created_at')
