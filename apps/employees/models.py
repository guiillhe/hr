from django.core.validators import RegexValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone
import hrm_app.settings as sett

from apps.corecode.models import PermitDocCategory, Citizenship


class Employee(models.Model):
    STATUS_CHOICES = [("active", "Ativo"), ("inactive", "Inativo")]

    GENDER_CHOICES = [("male", "Masculino"), ("female", "Feminino")]

    #STAFF_CHOICES = [("WhiteCollar", "Colarinho Branco"), ("BlueCollar", "Colarinho Azul")]

    current_status = models.CharField(
        max_length=10, choices=STATUS_CHOICES, default="active", verbose_name="Status")
    
    personnel_number = models.CharField(max_length=200, unique=True, verbose_name="Número de Registro")
    surname = models.CharField(max_length=200, verbose_name="Sobrenome")
    firstname = models.CharField(max_length=200, verbose_name="Nome")
    other_name = models.CharField(max_length=200, blank=True, verbose_name="Nome do Meio")
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, default="male", verbose_name="Gênero")
    date_of_birth = models.DateField(default=timezone.now, verbose_name="Data de Nascimento")
    position = models.CharField(max_length=200, verbose_name="Cargo")

    """ current_class = models.ForeignKey(
        StudentClass, on_delete=models.SET_NULL, blank=True, null=True
    ) """

    citizenship = models.ForeignKey(
        Citizenship, on_delete=models.SET_NULL, blank=True, null=True, verbose_name="Nacionalidade")

    current_doc_category = models.ForeignKey(
        PermitDocCategory, on_delete=models.SET_NULL, blank=True, null=True, verbose_name="Categoria do Documento")
    
    date_of_employment = models.DateField(default=timezone.now, verbose_name="Data de Admissão")

    date_of_dismissal = models.DateField(blank=True, null=True, verbose_name="Data de Demissão")

    tin_number = models.CharField(max_length=200, blank=True, verbose_name="CPF")

    snils_number = models.CharField(max_length=200, blank=True, verbose_name="RG")

    mobile_num_regex = RegexValidator(
        regex="^[0-9]{10,15}$", message="O número de celular não está em um formato correto!")
    
    mobile_number = models.CharField(
        validators=[mobile_num_regex], max_length=13, blank=True, verbose_name="Número de Celular")

    address = models.TextField(blank=True, verbose_name="Endereço")
    others = models.TextField(blank=True, verbose_name="Outros")
    photo = models.ImageField(blank=True, upload_to="employees/photos/", verbose_name="Foto")

    class Meta:
        ordering = ["personnel_number", "surname", "firstname", "other_name"]

    def __str__(self):
        #return f"{self.surname} {self.firstname} {self.other_name} ({self.registration_number})"
        return "{} {} {} ({})".format(self.surname, self.firstname, self.other_name, self.personnel_number)

    def get_absolute_url(self):
        return reverse("employee-detail", kwargs={"pk": self.pk})


class EmployeeBulkUpload(models.Model):
    date_uploaded = models.DateTimeField(auto_now=True)
    csv_file = models.FileField(upload_to="employees/bulkupload/")
