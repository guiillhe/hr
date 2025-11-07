from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DetailView, DeleteView
from .models import FormTemplate
from django.contrib import messages
from django.http import JsonResponse
from django.views import View
from django import forms
from django.shortcuts import render, get_object_or_404
from .models import FormSubmission


class FormBuilderView(LoginRequiredMixin, DetailView):
	"""Renders a simple visual builder where the user can add/remove fields.
	The builder saves the form schema as JSON into FormTemplate.schema.
	POST expects a JSON body with the schema list.
	"""

	model = FormTemplate
	template_name = 'formularios/form_builder.html'

	def post(self, request, *args, **kwargs):
		# Accept JSON body containing the schema list or a form post with 'schema' field
		self.object = self.get_object()
		try:
			import json
			if request.content_type == 'application/json':
				payload = json.loads(request.body.decode('utf-8'))
				schema = payload.get('schema', [])
			else:
				schema_raw = request.POST.get('schema', '[]')
				schema = json.loads(schema_raw)
			# Basic validation: ensure each field has a name and type
			for f in schema:
				if 'name' not in f or 'type' not in f:
					return JsonResponse({'error': 'Invalid field definition'}, status=400)
			self.object.schema = schema
			self.object.save()
			return JsonResponse({'ok': True})
		except Exception as e:
			return JsonResponse({'error': str(e)}, status=400)


def build_dynamic_form(schema):
	"""Return a Django Form subclass built from the schema list."""
	class DynamicForm(forms.Form):
		pass

	FIELD_MAP = {
		'text': forms.CharField,
		'textarea': lambda **kwargs: forms.CharField(widget=forms.Textarea, **kwargs),
		'number': forms.DecimalField,
		'integer': forms.IntegerField,
		'date': lambda **kwargs: forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}), **kwargs),
		'select': forms.ChoiceField,
		'radio': forms.ChoiceField,
		'checkbox': forms.BooleanField,
	}

	for f in schema:
		name = f.get('name')
		label = f.get('label') or name
		ftype = f.get('type', 'text')
		required = f.get('required', False)
		choices = f.get('choices', [])
		kwargs = {'label': label, 'required': required}
		if ftype in ('select', 'radio'):
			# choices string like 'a:Option A|b:Option B' or list of {value,label}
			if isinstance(choices, str):
				opts = []
				for part in choices.split('|'):
					if ':' in part:
						v, l = part.split(':', 1)
					else:
						v = l = part
					opts.append((v, l))
			elif isinstance(choices, list):
				opts = [(c.get('value'), c.get('label')) for c in choices]
			else:
				opts = []
			kwargs['choices'] = opts
			if ftype == 'radio':
				kwargs['widget'] = forms.RadioSelect
			field_cls = FIELD_MAP['select']
		else:
			field_cls = FIELD_MAP.get(ftype, forms.CharField)
		# Create field and attach
		try:
			field = field_cls(**kwargs) if callable(field_cls) else field_cls(**kwargs)
		except TypeError:
			# for lambdas returning field instances
			field = field_cls(**kwargs)
		DynamicForm.base_fields[name] = field

	return DynamicForm


class FormFillView(LoginRequiredMixin, View):
	"""Renders the dynamic form and handles submission."""

	def get(self, request, pk):
		formt = FormTemplate.objects.get(pk=pk)
		DynamicForm = build_dynamic_form(formt.schema)
		form = DynamicForm()
		return render(request, 'formularios/form_fill.html', {'form_template': formt, 'form': form})

	def post(self, request, pk):
		formt = FormTemplate.objects.get(pk=pk)
		DynamicForm = build_dynamic_form(formt.schema)
		form = DynamicForm(request.POST)
		if form.is_valid():
			data = form.cleaned_data
			sub = FormSubmission.objects.create(form=formt, submission_data=data, created_by=request.user if request.user.is_authenticated else None)
			messages.success(request, 'Formulário enviado com sucesso.')
			return render(request, 'formularios/form_fill_success.html', {'form_template': formt, 'submission': sub})
		else:
			return render(request, 'formularios/form_fill.html', {'form_template': formt, 'form': form})


class FormSubmissionsListView(LoginRequiredMixin, ListView):
	model = FormSubmission
	template_name = 'formularios/form_submissions.html'
	context_object_name = 'submissions'

	def get_queryset(self):
		pk = self.kwargs.get('pk')
		return FormSubmission.objects.filter(form_id=pk)
	
	def get_context_data(self, **kwargs):
		context = super().get_context_data(**kwargs)
		pk = self.kwargs.get('pk')
		context['form'] = FormTemplate.objects.get(pk=pk)
		return context


class FormListView(LoginRequiredMixin, ListView):
	model = FormTemplate
	template_name = 'formularios/form_list.html'
	context_object_name = 'forms'
	paginate_by = 10


class FormCreateView(LoginRequiredMixin, CreateView):
	model = FormTemplate
	template_name = 'formularios/form_form.html'
	fields = ['title', 'description', 'active']
	success_url = reverse_lazy('form-list')

	def form_valid(self, form):
		form.instance.created_by = self.request.user
		messages.success(self.request, 'Formulário criado com sucesso.')
		return super().form_valid(form)


class FormUpdateView(LoginRequiredMixin, UpdateView):
	model = FormTemplate
	template_name = 'formularios/form_form.html'
	fields = ['title', 'description', 'active']
	success_url = reverse_lazy('form-list')

	def form_valid(self, form):
		messages.success(self.request, 'Formulário atualizado com sucesso.')
		return super().form_valid(form)


class FormDetailView(LoginRequiredMixin, DetailView):
	model = FormTemplate
	template_name = 'formularios/form_detail.html'


class FormDeleteView(LoginRequiredMixin, DeleteView):
	model = FormTemplate
	template_name = 'formularios/form_confirm_delete.html'
	success_url = reverse_lazy('form-list')

	def delete(self, request, *args, **kwargs):
		messages.success(self.request, 'Formulário excluído com sucesso.')
		return super().delete(request, *args, **kwargs)
