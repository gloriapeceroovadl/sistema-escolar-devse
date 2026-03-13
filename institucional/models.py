from django.db import models
from django.contrib.auth.models import User

class Sede(models.Model):
    nombre = models.CharField(max_length=100)
    direccion = models.TextField()
    cuenta_bancaria = models.CharField(max_length=50)

    def __str__(self):
        return self.nombre

class Maestro(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    sede = models.ForeignKey(Sede, on_delete=models.CASCADE)

    def __str__(self):
        return f"Prof. {self.user.last_name}"

class Grupo(models.Model):
    nombre = models.CharField(max_length=10) 
    sede = models.ForeignKey(Sede, on_delete=models.CASCADE)
    maestro_en_cargo = models.ForeignKey(Maestro, on_delete=models.SET_NULL, null=True)

    def __str__(self):
        return f"{self.nombre} - {self.sede.nombre}"

class Alumno(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    grupo = models.ForeignKey(Grupo, on_delete=models.CASCADE)
    adeudo_pendiente = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    # Guardaremos calificaciones como texto simple por la prisa (Ej: "Matemáticas: 10")
    calificaciones = models.TextField(default="Sin calificaciones") 

    def __str__(self):
        return f"{self.user.first_name} {self.user.last_name}"
        from django.utils import timezone

# 1. Muro de Avisos (Para todos o por grupo)
class Aviso(models.Model):
    titulo = models.CharField(max_length=200, verbose_name="Título del Aviso")
    contenido = models.TextField()
    fecha_publicacion = models.DateTimeField(auto_now_add=True)
    # Si está en blanco, es para toda la escuela. Si tiene grupo, es solo para ellos.
    grupo_destino = models.ForeignKey(Grupo, on_delete=models.CASCADE, null=True, blank=True)
    autor = models.ForeignKey(User, on_delete=models.CASCADE)

    def __str__(self):
        return self.titulo

# 2. Tareas asignadas por el maestro
class Tarea(models.Model):
    titulo = models.CharField(max_length=200)
    descripcion = models.TextField()
    fecha_limite = models.DateTimeField()
    grupo = models.ForeignKey(Grupo, on_delete=models.CASCADE)
    maestro = models.ForeignKey(Maestro, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.titulo} - {self.grupo.nombre}"

# 3. El registro de lo que el alumno entrega
class Entrega(models.Model):
    tarea = models.ForeignKey(Tarea, on_delete=models.CASCADE)
    alumno = models.ForeignKey(Alumno, on_delete=models.CASCADE)
    fecha_entrega = models.DateTimeField(auto_now_add=True)
    calificacion_tarea = models.CharField(max_length=10, default="-", help_text="Ej. 10, 8.5, Pendiente")
    
    def estado_entrega(self):
        if self.fecha_entrega > self.tarea.fecha_limite:
            return "Retrasado"
        return "A tiempo"

    def __str__(self):
        return f"Entrega de {self.alumno.user.first_name} - {self.tarea.titulo}"