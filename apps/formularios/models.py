from django.db import models
from django.urls import reverse
from django.contrib.auth import get_user_model


class FormTemplate(models.Model):
	"""Represents a form template. The `schema` field stores a JSON list of
	field definitions created by the visual builder. Each field definition is
	a dict with keys like: name, label, type, required, choices, order.
	"""

	title = models.CharField(max_length=200, verbose_name="Título")
	description = models.TextField(blank=True, verbose_name="Descrição")
	schema = models.JSONField(default=list, blank=True, verbose_name="Schema")
	active = models.BooleanField(default=True, verbose_name="Ativo")
	created_by = models.ForeignKey(get_user_model(), on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Criado por")
	created_at = models.DateTimeField(auto_now_add=True, verbose_name="Criado em")
	updated_at = models.DateTimeField(auto_now=True, verbose_name="Atualizado em")

	class Meta:
		ordering = ["-created_at"]
		verbose_name = "Formulário"
		verbose_name_plural = "Formulários"

	def __str__(self):
		return self.title

	def get_absolute_url(self):
		return reverse("form-detail", kwargs={"pk": self.pk})


class FormSubmission(models.Model):
	"""Stores a single submission for a FormTemplate. submission_data is a
	dict mapping field names to submitted values."""

	form = models.ForeignKey(FormTemplate, on_delete=models.CASCADE, related_name='submissions', verbose_name="Formulário")
	submission_data = models.JSONField(default=dict, verbose_name="Dados")
	created_by = models.ForeignKey(get_user_model(), on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Enviado por")
	created_at = models.DateTimeField(auto_now_add=True, verbose_name="Enviado em")

	class Meta:
		ordering = ["-created_at"]
		verbose_name = "Submissão de Formulário"
		verbose_name_plural = "Submissões de Formulários"

	def __str__(self):
		return f"Submissão {self.pk} para {self.form.title}"
